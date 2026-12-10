# Part outlines for Blender renders: a dark line around every part, along every seam
# where one part meets or overlaps another, and on every real plane break (a sharp
# edge), but not where a flat face turns tangent into a curve (a fillet or blend).
# Tom's standard for assembly and 3D-print renders (2026-12-10): outlines read the
# geometry better than photoreal shading. "It should catch actual plane breaks but
# not tangencies where a plane becomes a curved plane."
#
# How: each part gets its own object index; after the render, the compositor draws a
# line wherever the index changes from one pixel to the next. Touching parts, smooth
# or faceted meshes, and big floors all work, which Blender's Freestyle line renderer
# got wrong (it dropped seams between touching parts and lines on smooth parts).
#
# Use from any render script, after the scene is built and before rendering:
#   import sys; sys.path.append("//wsl.localhost/Ubuntu/home/thoma/cad-in-a-box/tools")
#   import outlines; outlines.apply(bpy.context.scene, ignore=[floor])
#
# Each mesh object is one part, so import each part as its own object (one STL per
# part, or split a STEP by body). Objects in `ignore`, and any named floor/ground/
# backdrop, get no outline of their own; parts still get a line where they meet them.
#
# Options:
#   creases=False  part outlines and seams only, no plane breaks.
#   sharp_deg=25   an edge whose faces turn more than this is a plane break. Export
#                  STLs fine enough that a fillet's facets each turn less than this
#                  (FreeCAD: AngularDeflection about 0.1 rad), or fillets draw lines.
#   thickness=3    line width in pixels; default scales with the image width.
#   enabled=False  render without lines.
import bpy, math

INK = (0.04, 0.04, 0.04, 1.0)
SKIP_NAMES = ("floor", "ground", "backdrop", "plane", "cyc")


def _node(tree, kind, **inputs):
    n = tree.nodes.new(kind)
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def _smooth_by_angle(me, sharp_deg):
    """Weld the loose triangles an STL arrives as, shade smooth, and mark edges
    sharper than sharp_deg as sharp. Coplanar and tangent faces then shade as one
    surface; a plane break keeps a hard normal change."""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(me); bm.free()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(sharp_deg))


def apply(scene, ignore=(), creases=True, thickness=None, color=INK, enabled=True,
          silhouettes=True, depth_jump=0.004, sharp_deg=25, crease_jump=0.8):
    r = scene.render
    if not enabled:
        scene.compositing_node_group = None
        r.use_freestyle = False
        return None
    px = r.resolution_x * r.resolution_percentage / 100
    width = thickness or max(2, round(px / 500))
    ignore = set(ignore)
    # The object-index pass exists only in Cycles (also the one engine that renders
    # with no window on this machine).
    r.engine = "CYCLES"

    # 1. One index per part; ignored objects share index 0 with the empty background.
    i = 0
    for ob in scene.objects:
        if ob.type != "MESH":
            continue
        if ob in ignore or any(s in ob.name.lower() for s in SKIP_NAMES):
            ob.pass_index = 0
        else:
            i += 1
            ob.pass_index = i
            if creases:
                _smooth_by_angle(ob.data, sharp_deg)
    for vl in scene.view_layers:
        vl.use_pass_object_index = True
        vl.use_pass_z = silhouettes
        vl.use_pass_normal = creases

    # 2. Compositor: edges of the index pass, thickened, painted over the render.
    tree = bpy.data.node_groups.new("part_outlines", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = tree
    rl = tree.nodes.new("CompositorNodeRLayers")
    rl.scene = scene
    index = rl.outputs.get("Object Index") or rl.outputs.get("IndexOB")
    if index is None:
        raise RuntimeError("outlines: no Object Index pass on the render layer")
    sobel = _node(tree, "CompositorNodeFilter")
    sobel.inputs["Type"].default_value = "Sobel"
    tree.links.new(index, sobel.inputs["Image"])
    edge = tree.nodes.new("ShaderNodeMath"); edge.operation = "GREATER_THAN"
    edge.inputs[1].default_value = 0.01
    tree.links.new(sobel.outputs["Image"], edge.inputs[0])
    mask = edge.outputs["Value"]
    if silhouettes:
        # Where one piece of a part sits in front of another piece of the same part
        # (an arm over a plate), depth jumps. A plane break bends the surface but
        # depth stays continuous, so a jump test, scaled by distance, skips it.
        depth = rl.outputs.get("Depth") or rl.outputs.get("Z")
        lap = _node(tree, "CompositorNodeFilter")
        lap.inputs["Type"].default_value = "Laplace"
        tree.links.new(depth, lap.inputs["Image"])
        mag = tree.nodes.new("ShaderNodeMath"); mag.operation = "ABSOLUTE"
        tree.links.new(lap.outputs["Image"], mag.inputs[0])
        rel = tree.nodes.new("ShaderNodeMath"); rel.operation = "DIVIDE"
        tree.links.new(mag.outputs["Value"], rel.inputs[0]); tree.links.new(depth, rel.inputs[1])
        jump = tree.nodes.new("ShaderNodeMath"); jump.operation = "GREATER_THAN"
        jump.inputs[1].default_value = depth_jump
        tree.links.new(rel.outputs["Value"], jump.inputs[0])
        both = tree.nodes.new("ShaderNodeMath"); both.operation = "MAXIMUM"
        tree.links.new(mask, both.inputs[0]); tree.links.new(jump.outputs["Value"], both.inputs[1])
        mask = both.outputs["Value"]
    if creases:
        # Plane breaks: each part is shaded smooth except at edges sharper than
        # sharp_deg, so the normal pass jumps at a real plane break and flows
        # continuously where a flat face turns tangent into a curve (a fillet).
        nsob = _node(tree, "CompositorNodeFilter")
        nsob.inputs["Type"].default_value = "Sobel"
        tree.links.new(rl.outputs["Normal"], nsob.inputs["Image"])
        nlen = tree.nodes.new("ShaderNodeVectorMath"); nlen.operation = "LENGTH"
        tree.links.new(nsob.outputs["Image"], nlen.inputs[0])
        crease = tree.nodes.new("ShaderNodeMath"); crease.operation = "GREATER_THAN"
        crease.inputs[1].default_value = crease_jump
        tree.links.new(nlen.outputs["Value"], crease.inputs[0])
        both2 = tree.nodes.new("ShaderNodeMath"); both2.operation = "MAXIMUM"
        tree.links.new(mask, both2.inputs[0]); tree.links.new(crease.outputs["Value"], both2.inputs[1])
        mask = both2.outputs["Value"]
    grow = _node(tree, "CompositorNodeDilateErode")
    grow.inputs["Size"].default_value = max(0, width // 2 - 1)
    tree.links.new(mask, grow.inputs["Mask"])
    mix = tree.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[7].default_value = color
    tree.links.new(grow.outputs["Mask"], mix.inputs[0])
    tree.links.new(rl.outputs["Image"], mix.inputs[6])
    out = tree.nodes.new("NodeGroupOutput")
    tree.links.new(mix.outputs[2], out.inputs[0])

    r.use_freestyle = False
    return width

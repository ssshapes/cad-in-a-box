# Support check: does any part of this print sit on air?
#
# Slices the part every 0.2 mm, the way a printer builds it. For each layer, it finds plastic that has
# nothing directly under it and measures how far that plastic reaches from the layer below. A 45 degree
# slope only reaches about one layer height (0.2 mm), so it passes. A bridge reaches half its span. A ledge
# or a roof sloped over an empty gap reaches much further, so it fails.
#
# Why layer slicing and not face angles: a common check flags faces that point down more steeply than
# 45 degrees. That misses a 45 degree roof that starts above an empty gap. Every face passes, and the first
# layer of the roof still has nothing to sit on. Learned from a real print that sagged.
#
# The part must be laid out the way it will print: build plate at the lowest Z, Z pointing up.
# Reads STEP, BREP or FCStd-exported solids. Pass STEP for exact results.
#
# Run (FreeCAD with no window):
#   CHECK_PATHS="D:/path/part_print.step;D:/path/other_print.step" WSLENV=CHECK_PATHS \
#     freecadcmd -c "exec(open('tools/support_check.py').read())"
# Or from another script: exec this file, then call check(path_or_shape).
#
# Verdict: FAIL when anything reaches more than 5 mm (bridges longer than about 10 mm, ledges, roofs over
# air). UNREAD when a layer couldn't be sliced: treat as not checked. Reach between 1.1 and 5 mm is listed as a warning: short bridges, usually fine in PLA.
# Self-test: tools/support_check_selftest.py. Run it after any change to this file.
import os
import Part
import FreeCAD as App

V = App.Vector


def _layer(shape, z):
    """The cross-section at height z as a face. Returns (face, error); a failure is reported, never skipped."""
    try:
        wires = shape.slice(V(0, 0, 1), z)
    except Exception as e:
        return None, str(e)
    if not wires:
        return None, None
    try:
        return Part.makeFace(wires, "Part::FaceMakerBullseye"), None
    except Exception as e:
        return None, str(e)


def _edge_points(face, step=1.0):
    pts = []  # edge samples only: a ring-shaped patch has its centre in mid-air
    for e in face.Edges:
        pts += e.discretize(max(2, int(e.Length / step) + 1))
    return pts


def check(part, layer=0.2, warn=1.1, fail=5.0, name=None, quiet=False):
    """Return (verdict, worst_reach_mm, flagged). part is a file path or a Part.Shape."""
    if isinstance(part, str):
        name = name or part.replace("\\", "/").split("/")[-1]
        part = Part.read(part)
    name = name or "part"
    bb = part.BoundBox
    z = bb.ZMin + layer / 2
    below = None
    flagged = []
    worst = 0.0
    unread = []
    while z < bb.ZMax:
        here, err = _layer(part, z)
        if err:  # a slice exactly through a corner can fail; retry a hair higher before giving up
            here, err = _layer(part, z + 0.013)
        if err:
            unread.append(round(z, 2))
        if here is not None and below is not None:
            for patch in here.cut(below).Faces:
                if patch.Area < 0.05:
                    continue
                reach = max(below.distToShape(Part.Vertex(p))[0] for p in _edge_points(patch))
                worst = max(worst, reach)
                if reach > warn:
                    b = patch.BoundBox
                    flagged.append(dict(z=round(z, 2), reach=round(reach, 1), area=round(patch.Area, 1),
                                        x=round(b.Center.x, 1), y=round(b.Center.y, 1),
                                        size=(round(b.XLength, 1), round(b.YLength, 1))))
        below = here.translated(V(0, 0, layer)) if here is not None else None
        z += layer
    verdict = "FAIL" if worst > fail else ("WARN" if worst > warn else "PASS")
    if unread and verdict != "FAIL":
        verdict = "UNREAD"  # a layer it couldn't slice could hide a bridge: never call that a pass
    if not quiet:
        print(f"SUPPORT {verdict} {name}: worst reach {worst:.1f} mm, {len(flagged)} patches over {warn} mm")
        if unread:
            print(f"   could not slice {len(unread)} layers, first at {unread[:5]} mm: nudge layer= (e.g. 0.21)")
        for f in sorted(flagged, key=lambda f: -f["reach"])[:12]:
            print(f"   height {f['z']} mm: reaches {f['reach']} mm, {f['area']} mm2, "
                  f"{f['size'][0]} x {f['size'][1]} mm at x {f['x']}, y {f['y']}")
    return verdict, worst, flagged


if os.environ.get("CHECK_PATHS"):
    for p in os.environ["CHECK_PATHS"].split(";"):
        if p.strip():
            check(p.strip())

# CAD in a box: instructions for Claude

You are setting up, and then working in, a small kit for driving FreeCAD (parametric CAD) and Blender (rendering and animation) from Claude Code. The person who cloned this may not be a developer. Explain what you are doing in plain words, one step at a time, and ask before installing anything.

## When the user says "set me up"

Work through these in order. After each step, say what you did and whether it worked.

1. **Find out what machine this is.** Mac, Windows, Linux, or Windows with WSL (Linux inside Windows). On WSL, install and run both apps on the Windows side: that is where the graphics card is, and both apps can be called from WSL as `.exe` files.

2. **Install FreeCAD 1.1 or newer** if it is not already there. Ask first.
   - Mac: `brew install --cask freecad`
   - Windows: `winget install FreeCAD.FreeCAD`
   - Linux: the AppImage or Flatpak from https://www.freecad.org/downloads.php
   Then find the command-line runner, `freecadcmd` (Windows: `freecadcmd.exe` in FreeCAD's `bin` folder; Mac: `FreeCAD.app/Contents/Resources/bin/freecadcmd`). Record its full path below under "Paths on this machine."

3. **Install Blender 5.1 or newer** if it is not already there. Ask first.
   - Mac: `brew install --cask blender`
   - Windows: `winget install BlenderFoundation.Blender`
   - Linux: the download from https://www.blender.org/download/ or Snap/Flatpak
   Find the `blender` executable and record its full path below.

4. **Prove FreeCAD works.** Run the example part, with no window:
   ```
   freecadcmd -c "exec(open('examples/freecad_plate.py').read())"
   ```
   It must print `OK plate:` and leave `plate.FCStd`, `plate.step` and `plate.stl` in `out/`. A volume of about 8568.5 mm3 means the geometry is right.

5. **Prove Blender works.** Render that part:
   ```
   blender --background --factory-startup --python examples/blender_turntable.py -- out/plate.stl
   ```
   It must print `OK still:` and leave `out/plate.png`. Open the image and look at it. A blank or all-white picture is a failure even if the command succeeded. The log says whether it rendered on the GPU or the CPU; both are fine, the GPU is just faster.

6. **Tell the user it worked** and show them the picture. Then offer the optional live connections below. Most people will not need them.

7. **Prove the support check works:**
   ```
   freecadcmd -c "exec(open('tools/support_check_selftest.py').read())"
   ```
   It must print `SELFTEST OK`. If it prints `SELFTEST BROKEN`, the check can't be trusted on this machine; say so.

8. **Fill in "Paths on this machine"** at the bottom of this file so future sessions do not have to search again.

## How to work here

**Default to scripts, not the live connections.** For anything real, write a Python script and run the app with no window (`freecadcmd -c "exec(open('script.py').read())"` or `blender --background --python script.py`). Scripts are faster, they can be rerun after a change, and they keep working when a live connection drops. Save every script you write into `work/` so the user has a record.

**Show the user what you made.** After building or changing a part, render it with `examples/blender_turntable.py` and show the image. Do not ask them to open FreeCAD to check.

**The FreeCAD workflow is parametric.** Use the PartDesign workbench: Body, sketch, Pad or Pocket, then Fillet or Chamfer. Name things. Read back the volume and face count after each step and check them against what the user asked for.

## Traps that each cost a real retry

- **FreeCAD renumbers edges and faces** whenever an earlier feature changes. Never hard-code `Edge7`. Find edges by their geometry, as the fillet step in `examples/freecad_plate.py` does.
- **`freecadcmd path/to/script.py` can silently run nothing** on some builds. Use `-c "exec(open('path').read())"`, which always runs.
- **FreeCAD's STEP import renames duplicate parts** by bumping a trailing number, so a second copy of `PART-1961` can come in as `PART-1992`. That invents part numbers that don't exist. Before importing an assembly, set the preference: `App.ParamGet("User parameter:BaseApp/Preferences/Document").SetBool("DuplicateLabels", True)`.
- **CAD files are in millimetres; Blender works in metres.** Scale imports by 0.001, or the lights and camera will be a thousand times off.
- **Blender with no window can't use its Workbench or EEVEE renderers** on some machines; they crash for lack of a display. Use Cycles, which works anywhere.
- **Blender with no window ignores the GPU you picked in its settings.** The script has to switch the GPU on itself (the example does).
- **Use absolute output paths with forward slashes** on Windows. Relative paths can resolve to the root of C:.
- **A big assembly can take minutes to convert to a mesh.** Set a long timeout, or export only the parts you need.

## Designing parts for 3D printing

Read this before drawing any part that will be printed on a filament (FDM) printer. These rules come from published guides and from real prints that failed. Knowing them did not stop the mistake, so the check at the end is not optional.

**Ask first how it will be made.** Before any geometry, ask what the part is for, the process (filament print, resin, machined, molded), the material, the parts it mates with, and the fits that matter. Then choose **which face sits on the print bed**. That one choice decides most of what follows.

**The one rule under all the others:** every layer is laid on the layer below. Plastic with nothing under it sags (a bridge held at both ends), curls (an overhang held at one side) or falls (held at neither).

- **Overhangs:** design for 45 degrees from vertical. About 60 works in PLA with good cooling; never count on 70.
- **A 45 degree slope must start from something.** A sloped roof that begins at a free edge over an empty gap still has its first layer on air. Every face is 45 degrees and it still fails. This is the trap that got through twice.
- **Bridges:** judge them by reach, not by the size of the opening. A 10 x 40 mm window bridges 10 mm, because it is held on its long sides. A thin slit 160 mm long lying sideways through a wall is held only at its ends: its roof reaches 80 mm and sags. Under 5 mm is clean; around 10 to 25 mm is acceptable on a well-tuned printer; longer, redesign it.
- **Holes and slots run vertical in the print where you can.** A hole pointing straight up needs no support at any size. A long thin slot must never lie horizontal through a wall; no cross-section fixes it. Small sideways holes get a pointed, teardrop-style top.
- **Split into parts that each print flat,** then key, glue or screw them together. Flat panels turn every slot and vent into a straight-down hole, and one panel reprints in minutes.
- **Layers are the weak direction.** Parts crack between layers. Point loads along the layers, and lay snap-fit arms flat on the bed, never growing up off it.
- **Edges on the bed get a chamfer, not a fillet.** A fillet facing the bed is a steep overhang where it starts.
- **Walls are whole numbers of lines:** with a 0.4 mm nozzle, about 0.9, 1.35 or 1.8 mm. Features under about 1 mm are weak or vanish.
- **Fits:** start sliding and hinged parts at 0.3 mm clearance. For anything that matters, print a small stepped fit test first.
- **Screws:** don't print threads below M5. Use a captive nut (pocket about 0.2 mm wider than the nut), a self-tapping screw or a heat-set insert. Keep a wall at least one screw diameter thick around the hole. PLA under a screw head creeps loose over time.

**Then check, every time, before the file goes to the printer:**

1. Export the part **laid out the way it will print**: bed face at the lowest Z, Z up, as STEP.
2. Run the support check on it:
   ```
   CHECK_PATHS="out/part_print.step" freecadcmd -c "exec(open('tools/support_check.py').read())"
   ```
   (On WSL, add `WSLENV=CHECK_PATHS` and give a Windows-style path.) It slices the part like a printer does and measures how far any new plastic reaches past the layer below. `PASS` means nothing sits on air. `FAIL` lists the height and place of each problem: fix the design, not the slicer settings. `UNREAD` means a layer could not be sliced; treat it as not checked.
3. Slice it, then check what the slicer actually made:
   ```
   python3 tools/print_check.py out/part_sliced.3mf
   ```
   Same idea, run on the sliced file, so it also catches a wrong orientation or setting in the slicer. It reads Bambu Studio and Orca Slicer files; PrusaSlicer isn't handled yet. It exits with an error when anything reaches more than 5 mm over air.
4. Look at the slicer's layer preview too, at every slot and vent. A slicer's "seconds of bridging" total says nothing about where or how long a bridge is.

A part only goes to the user as printable once both checks pass. If the check and your eye disagree, say so.

Sources: Prusa, "Modeling with 3D printing in mind"; Protolabs Network (Hubs) guides to FDM design, snap fits and threaded fasteners; Bambu Lab forum guides on bridging and on sagging holes; Stanford lab64 "FDM rules of thumb"; Fictiv snap-fit guide; Kuznetsov et al., Polymers 2018 (layer strength). Numbers vary by printer and material: where a part depends on one, test it.

## Optional: live connections

These let Claude look at what is open on the screen. They're good for asking "what's in this file?" They're not reliable enough to build with: they drop, and they leave stray processes behind.

- **FreeCAD:** https://github.com/neka-nat/freecad-mcp. Copy its `addon/FreeCADMCP` folder into FreeCAD's `Mod` folder, restart FreeCAD, switch to the "MCP Addon" workbench and click Start RPC Server. Then `claude mcp add freecad -- uvx freecad-mcp` (needs `uv`). Check the project's README; its own instructions are written for Claude Desktop.
- **Blender:** the official server from Blender Lab, https://www.blender.org/lab/mcp-server/. Follow that page.
- **Safety:** Blender's own page warns that its connection runs whatever code the model writes, with no guardrails, and recommends a machine with nothing sensitive on it. Take that seriously. The same is true of the FreeCAD one.

## Paths on this machine

(Fill in during setup.)
- freecadcmd:
- blender:

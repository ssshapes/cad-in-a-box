# CAD in a box

FreeCAD and Blender, driven by [Claude Code](https://claude.com/claude-code). You describe a part, Claude builds it in FreeCAD as real parametric CAD, then renders it in Blender so you can see it. No install script: the repo tells Claude how to set itself up on your machine.

> I'm not a developer. Claude wrote the code. I use this for my own product design work.

## Start

1. Install [Claude Code](https://claude.com/claude-code).
2. Clone this repo and open a terminal in it:
   ```
   git clone https://github.com/ssshapes/cad-in-a-box
   cd cad-in-a-box
   claude
   ```
3. Say **"set me up."** Claude checks your machine, asks before installing FreeCAD and Blender, builds a test part, and shows you a render of it.

Then ask for a part: "a 40 mm square mounting bracket, 3 mm thick, with two M4 holes and a 90 degree bend." You'll get the FreeCAD file, a STEP for anyone else's CAD, an STL for printing, and a picture.

## What's in it

| | |
|---|---|
| `CLAUDE.md` | The setup steps and working rules Claude follows. Read this if you want to know what it will do. |
| `design-rules/` | Design for manufacturing, one page per process, and design for assembly. Claude reads the right page before drawing. |
| `examples/freecad_plate.py` | A test part: plate, 96 holes, filleted corners. Builds with no window. |
| `examples/blender_turntable.py` | Renders any STL as a studio still or a turntable. |
| `tools/support_check.py` | Checks a part before you print it: slices it like a printer does and flags any plastic that would be printed on air. |
| `tools/support_check_selftest.py` | Proves the check still catches what it should. |
| `tools/print_check.py` | The same check on the sliced file (Bambu Studio or Orca Slicer), the last gate before printing. Plain Python, nothing to install. |
| `tools/flatten_profiles.py` | Makes Bambu Studio's stock printer, process and filament profiles load fully when slicing from the command line. Plain Python. |

## Parts you can actually make

`design-rules/` holds design for manufacturing (DFM) rules per process and design for assembly (DFA) rules for everything. So far: filament 3D printing, aluminum extrusion, and assembly. Machining, sheet metal, molding and casting are next, each added from sources that were actually read. Each page ends with a check, and a part isn't done until it passes.

The 3D printing page has the first automated check. Claude runs it on every printed part before calling it done. The check slices the part layer by layer and measures how far any new plastic reaches past the layer below.

Many printability checks look at face angles instead: anything steeper than 45 degrees gets flagged. That misses a 45 degree roof that starts above an empty gap. Every face passes, and the first layer still has nothing to sit on. I printed exactly that part, twice, and it sagged both times. The self-test builds that trap and requires the check to fail it.

## Why scripts and not the live connections

Both apps have connectors that let Claude reach into a window you have open. They're fun, and good for asking "what's in this file?" Over a month of real use they also dropped often and left stray processes running. Having Claude write a script and run the app with no window has been faster and much more reliable, and every part comes with a script you can rerun. The connectors are still in `CLAUDE.md` as an option.

**One warning:** Blender's own page says its connector runs whatever code the model writes, with no guardrails. Don't run it on a machine with anything you care about.

## Tested on

Windows 11 (through WSL), FreeCAD 1.1.4, Blender 5.2.2. Mac and Linux setup steps are written but not yet tested. If you try one, tell me what broke.

## License

MIT

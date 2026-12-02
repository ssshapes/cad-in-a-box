# DFM: filament 3D printing (FDM)

For parts printed on a filament printer: PLA, PETG, ABS, ASA, nylon. Resin printing has different rules and no page yet.

**Choose the face that sits on the print bed first.** That choice decides most of what follows. Rules come from published guides and from real prints that failed. Knowing them did not stop the mistake, so the check at the end is not optional.

## The one rule under all the others

Every layer is laid on the layer below. Plastic with nothing under it sags (a bridge held at both ends), curls (an overhang held at one side) or falls (held at neither).

## Rules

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

## Check before it goes to the printer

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

   **Slicing Bambu Studio from the command line:** `--load-settings` and `--load-filaments` ignore a profile's `"inherits"` line, so the stock printer, process and filament profiles load only partly. Symptoms: the default small bed (parts get split onto extra plates, or a full-size plate is refused with "no object fully inside it", exit 206), filament weights of 0 g, and process settings silently missing. Fix: flatten each profile before passing it. Load the parent, overlay the child, repeat up the chain, drop the `"inherits"` key, and pass the flattened JSON. `tools/flatten_profiles.py` does this (`--self-test` checks it). Rebuild the flat files after every Studio update, since the stock profiles change. Slicing in the app is not affected.
4. Look at the slicer's layer preview too, at every slot and vent. A slicer's "seconds of bridging" total says nothing about where or how long a bridge is.

A part only goes to the user as printable once both checks pass. If a check and your eye disagree, say so.

## Gaps

Not yet covered: living hinges, print-in-place parts, warping on large flat parts, infill choice. Press and snug fit values beyond the 0.3 mm starting clearance: print a stepped fit test.

## Sources

Prusa, "Modeling with 3D printing in mind"; Protolabs Network (Hubs) guides to FDM design, snap fits and threaded fasteners; Bambu Lab forum guides on bridging and on sagging holes; Stanford lab64 "FDM rules of thumb"; Fictiv snap-fit guide; Kuznetsov et al., Polymers 2018 (layer strength). Numbers vary by printer and material: where a part depends on one, test it.

# DFM: aluminum extrusion

For custom aluminum profiles: the cross-section you draw becomes a steel die, and the extruder pushes hot aluminum through it. Most of these rules follow from that.

## The one rule under all the others

The profile is also a die. A slot in the part is a steel tongue in the die, held at one end against huge extrusion pressure. Thin tongues, enclosed voids and uneven walls all make the die weaker, more expensive or both.

## Rules

**Cost class**
- **Three classes:** solid (cheapest), semi-hollow, hollow. Any fully enclosed void makes a hollow. Two or more voids is the hardest class. Opening a void into a slot turns a hollow into a semi-hollow and cuts cost measurably.
- **Slot depth:** keep slot area divided by gap squared under about 3, lower when the gap is under 3 mm.
- **Thin and spread-out sections are harder** to run (higher perimeter for the area).

**Walls**
- Keep adjacent walls within **2:1** of each other. Thick next to thin distorts, breaks dies and marks the surface. Core out solid blocks.
- Blend every thickness change with a radius.
- Structural alloys (6061 class) need walls about **1.25 times** thicker than 6063.

**Corners and edges**
- No sharp corners: at least **0.5 mm radius** everywhere. A sharp corner on a drawing means "up to 1 mm radius" to the extruder.
- Knife edges come out wavy. Make edges blunt or rounded.

**Tolerances (the part that surprises)**
- **Metal dimensions hold tighter than gaps.** Put mating fits across solid metal, not across a slot opening.
- Standard hollow width or depth: about ±0.5 mm up to 25 mm, ±0.7 mm for 25 to 50 mm, ±0.8 to 0.9 mm for 50 to 100 mm. Walls of 1.5 to 2.5 mm: ±0.25 mm.
- Flatness of a hollow face: about 0.006 times its width (a 100 mm face can be 0.6 mm out).
- Tighter tolerances cost money; buy them only where needed, and agree them with the extruder for interlocking parts.

**Surface finish**
- Mark the exposed faces on the drawing so the extruder protects them.
- Webs and thickness changes show through as streaks on the opposite face, and anodizing will not hide them. Radius web roots; put webs under decorative grooves.
- Grooves and ridges add decoration nearly free, hide handling marks and mark drill lines.
- Alloy: 6063 for architectural finish, 6463 for bright anodize, 6061 or 6082 for structure.
- Coatings add thickness: anodize about 0.025 mm per face, powder coat 0.05 to 0.1 mm per face.

**Joints the profile can carry built in** (see also the assembly page)
- **Nesting** (lap, tongue and groove): aligns only; needs fasteners or a frame.
- **Interlocking:** rotated into place, locked by an end cap, frame or fastener.
- **Snap fit:** arm length at least **12 times** the wall thickness. Aluminum is a poor spring: past its limit it takes a set and the joint loosens. Get final snap dimensions from an extrusion designer.
- **Dovetail slip fit:** slid in lengthwise; close and rigid.
- **Push fit with a soft plastic gasket:** the standard answer to rattle and tolerance take-up.
- **Key-locked:** parts lock only when a separate key slides in. Fast assembly and disassembly.
- **Hinge:** ball and socket, 60 to 90 degrees of swing; restrain it lengthwise.
- **Screw ports** for self-tapping screws, as open C-slots: #8 3.7 mm bore / 2.3 mm gap, #10 4.3 / 2.8, #12 4.9 / 3.0. A closed round hole adds a mandrel to the die.

## Check before it goes to the extruder

No automated check yet. Before sending a profile, read back from the CAD section:
1. Count enclosed voids (the cost class).
2. Find the thickest and thinnest adjacent walls (the 2:1 rule).
3. Find the smallest corner radius (0.5 mm minimum).
4. Mark which faces show.

Report all four with the drawing.

## Sources

Australian Aluminium Council, Aluminium Extrusion Manual (Dec 2023), design rules chapters: https://aluminium.org.au/wp-content/uploads/2024/01/Aluminium-Extrusion-Manual-Dec23.pdf. Hydro, "Six questions for an effective snap-fit joint": https://www.shapesbyhydro.com/en/design-thinking/six-questions-for-an-effective-snap-fit-joint/

## Gaps

Thermal breaks, bending after extrusion, machining and end-cutting allowances, die cost numbers.

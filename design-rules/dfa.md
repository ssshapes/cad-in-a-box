# DFA: design for assembly

Applies to every process. Manufacturing rules make each part cheap and good; assembly rules decide how many parts there are and how easily they go together. Assembly often costs more than the parts.

## The one rule under all the others

**Every separate part has to earn its place.** A part stays separate only if at least one of these is true:
1. It moves relative to the parts around it.
2. It has to be a different material.
3. It has to come apart from the others, for assembly, service or repair.

A part that fails all three is a candidate to merge into its neighbor or delete. The test finds candidates; it doesn't design the merged part. (Boothroyd and Dewhurst's method. Some teaching versions add looks, ergonomics, and safety or regulatory requirements as further reasons.)

## Rules

- **Fewer parts first.** Count the parts that pass the test above against the total. Above about 80% is good.
- **Fasteners are parts.** Prefer features built into the parts: snaps, tabs, keys, slides. When screws are needed, use one size and one drive throughout.
- **Assemble from one direction,** ideally straight down, onto a base part that sits stable on its own.
- **Self-locating:** chamfers, pins and lead-ins guide each part home, so it doesn't need holding while it's fastened.
- **Symmetry or obvious asymmetry.** A part that fits either way round should look symmetric. A part that fits only one way should make the wrong way impossible: a key, an offset pin, a notch. Never nearly symmetric.
- **Mistake-proof the parts that matter:** shape, keying or color, so a wrong part or wrong orientation won't go in.
- **Standard parts over custom** wherever function allows: screws, inserts, magnets, bearings.
- **Realistic tolerances.** Tight only where function needs it; take up the rest with a compliant feature (gasket, crush rib, slot).
- **Modules for things that get swapped or serviced.** Each module testable on its own.
- **Prove a joint before building around it.** Print or machine the smallest piece that tests the fit (a joint coupon) before the whole part.

## Check before the design is called done

No automated check yet. List every part in the assembly with:
- which of the three tests it passes;
- its fasteners;
- the direction it goes in.

Report the part count, how many parts fail all three tests, and any part that goes in from a different direction.

Then prove the assembly can actually be put together. Models routinely produce assemblies that move correctly in CAD and cannot be built (AdamBench, Adam Research, December 2026: a ring that can't reach its shaft because the shaft and both end plates are one solid; a one-piece pin wider at both ends than its slot; screws no driver can reach). Per-part checks don't catch any of these. In assembly order:

1. **Insertion path.** Move each part along the path it really goes in by, through the parts already in place, and check for collisions along the whole path, not only at the final position. A part captured between two others needs a way in: a split, a removable end, or a different order.
2. **Final overlaps.** Check every pair of parts in the finished assembly for overlapping volume.
3. **Fastener reach.** For each screw, at the moment in assembly order it goes in: a straight, clear path from outside to the screw head, wide enough for the driver (or hex key) and its handle. Hole alignment alone isn't enough.
4. **A control that must fail.** Run the same check on a deliberately broken copy (one part shifted into its neighbor). If the check passes that too, it isn't checking anything.

A design goes to the user as ready only when all four pass.

## Sources

Boothroyd and Dewhurst method as summarized in: "Design for Assembly Principles," Mechanical Design (University of Arkansas, open textbook): https://uark.pressbooks.pub/mechanicaldesign/chapter/design-for-assembly-principles/ ; Boothroyd Dewhurst Inc., DFA overview: https://www.dfma.com/design-for-assembly.asp ; Wikipedia, "Design for assembly". Not yet checked against the book itself (Boothroyd, Dewhurst and Knight, Product Design for Manufacture and Assembly).

## Gaps

Assembly time estimates (the handling and insertion tables), designing for disassembly and recycling, cable and wire routing.

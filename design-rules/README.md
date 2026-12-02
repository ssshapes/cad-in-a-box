# Design rules

How to draw a part so it can actually be made and put together. Two kinds:

- **DFM, design for manufacturing:** one page per process. The process decides walls, corners, holes, tolerances and finish.
- **DFA, design for assembly:** one page for every process. It decides how many parts there are and how they go together.

Materials live inside each process page (PLA and PETG under printing, 6063 and 6061 under extrusion), because the same material follows different rules in different processes.

## Pages

| Process | Page | Automated check |
|---|---|---|
| Filament 3D printing (FDM) | [dfm/fdm-printing.md](dfm/fdm-printing.md) | Yes: `tools/support_check.py` on the CAD part, `tools/print_check.py` on the sliced file |
| Aluminum extrusion | [dfm/aluminum-extrusion.md](dfm/aluminum-extrusion.md) | Not yet: a four-item read-back |
| Assembly, every process | [dfa.md](dfa.md) | Not yet: a part-by-part list |
| CNC machining | not written | |
| Sheet metal | not written | |
| Injection molding | not written | |
| Casting (die, sand, investment) | not written | |
| Resin 3D printing | not written | |

## Writing a new page

Copy [_template.md](_template.md). Every page has the same parts, in this order:

1. **What it covers:** the process and the materials.
2. **The one rule under all the others:** the physics of the process in two or three sentences. Every rule below should follow from it.
3. **Rules:** short, with numbers where a number exists.
4. **Check before it goes out:** a script that can fail, or until one exists, a short read-back from the CAD.
5. **Sources:** published guides, read, with links. A rule learned from a failed part says so.
6. **Gaps:** what isn't covered yet.

Rules come from sources that were read, or from a real part that failed. A number from memory is marked as unchecked. A check earns its place only if it has a known-bad example that it fails (see `tools/support_check_selftest.py`).

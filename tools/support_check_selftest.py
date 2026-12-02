# Self-test for the support check. A check that can't fail isn't a check, so this builds three small
# walls whose answers are known and confirms the check gets each one right.
#
#   flat_slot     a slot through a wall with a flat roof: a 40 mm bridge.        Must FAIL.
#   diamond_trap  the same slot with 45 degree roofs across the wall's thickness.
#                 Every face is 45 degrees, so a face-angle check passes it, but
#                 the roof still starts over a 40 mm gap. The real print sagged.  Must FAIL.
#   diamond_hole  a diamond-shaped hole whose 45 degree roof climbs along the
#                 opening itself, so each layer sits on the one below.           Must PASS.
#
# Run: freecadcmd -c "exec(open('tools/support_check_selftest.py').read())"   (from the repo folder)
# Prints SELFTEST OK, or SELFTEST BROKEN with the case that came out wrong.
import os
import Part
import FreeCAD as App

V = App.Vector
here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "tools"
exec(open(os.path.join(here, "support_check.py")).read())


def wall():
    return Part.makeBox(60, 3, 30)  # 60 wide (X), 3 thick (Y), 30 tall (Z), printed standing up


def prism_x(yz_points, x0, length):
    """A prism along X from a closed outline drawn in the Y-Z plane."""
    pts = [V(x0, y, z) for y, z in yz_points] + [V(x0, *yz_points[0])]
    return Part.Face(Part.makePolygon(pts)).extrude(V(length, 0, 0))


def prism_y(xz_points):
    """A prism straight through the wall (along Y) from an outline drawn in the X-Z plane."""
    pts = [V(x, -1, z) for x, z in xz_points] + [V(xz_points[0][0], -1, xz_points[0][1])]
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, 5, 0))


flat_slot = wall().cut(Part.makeBox(40, 5, 4, V(10, -1, 10)))
diamond_trap = wall().cut(prism_x([(-0.01, 10), (-0.01, 14), (1.5, 15.5), (3.01, 14), (3.01, 10), (1.5, 8.5)], 10, 40))
diamond_hole = wall().cut(prism_y([(30, 8), (36, 14), (30, 20), (24, 14)]))

ok = True
for name, shape, want in (("flat_slot", flat_slot, "FAIL"), ("diamond_trap", diamond_trap, "FAIL"),
                          ("diamond_hole", diamond_hole, "PASS")):
    got, worst, _ = check(shape, name=name, quiet=True)
    right = got == want
    ok = ok and right
    print(f"  {name}: wanted {want}, got {got} (worst reach {worst:.1f} mm) {'ok' if right else 'WRONG'}")
print("SELFTEST OK" if ok else "SELFTEST BROKEN")

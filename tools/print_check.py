#!/usr/bin/env python3
"""print-check: find plastic printed over air in a sliced Bambu file. Read-only.

Built 2026-12-01 after two versions of a housing went to print with long
unsupported spans that the slicer's totals didn't show.

The last gate before printing. tools/support_check.py checks the CAD part before
slicing; this checks what the slicer actually produced (orientation, settings).
Reads Bambu Studio / Orca Slicer output (.3mf with G-code inside, or bare .gcode).
PrusaSlicer's layer and feature markers are not handled yet.

What it does: rebuilds every layer of a sliced file on a 0.2 mm grid, then for
each layer finds plastic with nothing under it in the layer below (allowing the
normal 45-degree step). For each patch of unsupported plastic it measures how far
it reaches from the nearest supported plastic in the same layer. A bridge held
at both ends across 10 mm reaches 5 mm; a 163 mm slit roof held only at its ends
reaches about 80 mm. That reach is what decides whether it sags.

Usage:
  python3 tools/print_check.py FILE.3mf|FILE.gcode           report, exit 1 if anything reaches past the limit
  python3 tools/print_check.py FILE --limit 5                 limit in mm (default 5, i.e. about a 10 mm bridge)
  python3 tools/print_check.py FILE --all                     list every patch over 1 mm, not just failures
  python3 tools/print_check.py FILE --plate "Textured PEI Plate"   also fail if sliced for a different build plate

Pure Python 3, no dependencies. Reads the file; never touches the printer.
"""
import argparse
import math
import re
import sys
import zipfile
from collections import deque

CELL = 0.2          # grid size, mm
STEP_ALLOW = 2      # cells of overhang allowed per layer (0.4 mm at 0.2 mm layers, ~63 deg)
SKIP_FEATURES = {"Custom"}

INTERLEAVE = 0.3   # mm; layers this close below the current one also count as support
SUPPORT_FEATURES = {"Support", "Support interface", "Support transition"}
# Support plastic sits one layer height plus the support top gap below the part it holds
# (0.4 mm at the defaults), so it is looked for further down than part plastic (added 2026-12-13,
# project 113: a supported belly read as 12.8 mm over air). Only support extrusions get the wider
# window, so a real overhang can't lean on part plastic two layers down.
cfg = re.compile(r"^; (layer_height|support_top_z_distance) = ([\d.]+)")


def support_window(lines):
    got = {}
    for line in reversed(lines):          # Bambu writes its settings at the end of the G-code
        m = cfg.match(line)
        if m and m.group(1) not in got:
            got[m.group(1)] = float(m.group(2))
        if len(got) == 2:
            break
    return got.get("layer_height", 0.2) + got.get("support_top_z_distance", 0.2)
num = re.compile(r"([XYZEIJ])(-?\d*\.?\d+)")


def read_gcode(path):
    if path.lower().endswith(".3mf"):
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if n.endswith(".gcode")]
            if not names:
                sys.exit(f"{path}: no sliced plate inside (slice it first, then save/export the sliced file)")
            return [(n, z.read(n).decode(errors="replace").splitlines()) for n in sorted(names)]
    return [(path, open(path, errors="replace").read().splitlines())]


def mark(cells, x0, y0, x1, y1):
    d = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(d / (CELL / 2)))
    for i in range(n + 1):
        t = i / n
        cx = int(round((x0 + (x1 - x0) * t) / CELL))
        cy = int(round((y0 + (y1 - y0) * t) / CELL))
        cells.add((cx, cy))
        cells.add((cx + 1, cy)); cells.add((cx - 1, cy))
        cells.add((cx, cy + 1)); cells.add((cx, cy - 1))


def arc_points(x0, y0, x1, y1, i, j, cw):
    cx, cy = x0 + i, y0 + j
    r = math.hypot(i, j)
    a0 = math.atan2(y0 - cy, x0 - cx)
    a1 = math.atan2(y1 - cy, x1 - cx)
    if cw:
        while a1 >= a0: a1 -= 2 * math.pi
    else:
        while a1 <= a0: a1 += 2 * math.pi
    n = max(2, int(abs(a1 - a0) * r / 0.5))
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def layers_of(lines):
    """Yield (z, {cell: feature}) per layer."""
    x = y = 0.0
    z = None
    feat = ""
    cells = {}
    for line in lines:
        if line.startswith("; Z_HEIGHT:"):
            if z is not None and cells:
                yield z, cells
            z = float(line.split(":")[1]); cells = {}
            continue
        if line.startswith("; FEATURE:"):
            feat = line.split(":", 1)[1].strip(); continue
        if not line.startswith(("G1", "G0", "G2", "G3")):
            continue
        code = line.split(";")[0]
        vals = dict((k, float(v)) for k, v in num.findall(code))
        nx, ny = vals.get("X", x), vals.get("Y", y)
        e = vals.get("E", 0.0)
        if e > 0 and z is not None and feat not in SKIP_FEATURES and (nx != x or ny != y):
            seg = set()
            if code.startswith(("G2", "G3")) and ("I" in vals or "J" in vals):
                pts = arc_points(x, y, nx, ny, vals.get("I", 0), vals.get("J", 0), code.startswith("G2"))
                for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                    mark(seg, ax, ay, bx, by)
            else:
                mark(seg, x, y, nx, ny)
            for c in seg:
                cells.setdefault(c, feat)
        x, y = nx, ny
    if z is not None and cells:
        yield z, cells


def supported_mask(cur, prev):
    sup = set()
    for (cx, cy) in cur:
        hit = False
        for dx in range(-STEP_ALLOW, STEP_ALLOW + 1):
            for dy in range(-STEP_ALLOW, STEP_ALLOW + 1):
                if (cx + dx, cy + dy) in prev:
                    hit = True; break
            if hit: break
        if hit: sup.add((cx, cy))
    return sup


def patches(cur, sup):
    """Unsupported patches, each with its reach (mm) from the nearest supported cell."""
    dist = {}
    q = deque()
    for c in sup:
        dist[c] = 0; q.append(c)
    while q:
        c = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            n = (c[0] + dx, c[1] + dy)
            if n in cur and n not in dist:
                dist[n] = dist[c] + 1; q.append(n)
    unsup = [c for c in cur if c not in sup]
    seen, out = set(), []
    for start in unsup:
        if start in seen: continue
        comp, q = [], deque([start]); seen.add(start)
        while q:
            c = q.popleft(); comp.append(c)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                n = (c[0] + dx, c[1] + dy)
                if n in cur and n not in sup and n not in seen:
                    seen.add(n); q.append(n)
        reach = max(dist.get(c, 10**6) for c in comp) * CELL
        xs = [c[0] for c in comp]; ys = [c[1] for c in comp]
        out.append({"reach": reach, "cells": len(comp),
                    "x": (min(xs) * CELL, max(xs) * CELL), "y": (min(ys) * CELL, max(ys) * CELL),
                    "features": sorted({cur[c] for c in comp})})
    return out


def main():
    ap = argparse.ArgumentParser(description="Find plastic printed over air in a sliced file.")
    ap.add_argument("file"); ap.add_argument("--limit", type=float, default=5.0)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--plate", help='build plate your printer has, as the slicer names it, e.g. "Textured PEI Plate". '
                    "If set, a file sliced for a different plate fails. Command-line slices with no plate "
                    "set default to Cool Plate and the wrong bed temperature.")
    a = ap.parse_args()
    worst_overall, failed = 0.0, 0
    for name, lines in read_gcode(a.file):
        recent, first = [], True   # (z, cells) of layers below, for interleaved heights
        supwin = support_window(lines)
        bed = next((l.split("=", 1)[1].strip() for l in lines if l.startswith("; curr_bed_type =")), None)
        if a.plate and bed and bed != a.plate:
            print(f"{name}: sliced for {bed}, but the printer has the {a.plate}. Re-slice with the plate set.")
            failed += 1
        found = []
        nlayers = 0
        for z, cur in layers_of(lines):
            nlayers += 1
            if first:
                recent, first = [(z, dict(cur))], False; continue
            # Support = the layer just below, plus any layer within one layer height (0.3 mm) below.
            # Tree supports can print at their own layer heights, so the part's previous layer is not
            # always the one directly before it in the file (added 2026-12-03, MakerWorld waste bin).
            prev = set(recent[-1][1])
            for rz, rc in recent[:-1]:
                if z - rz <= INTERLEAVE + 1e-6:
                    prev |= set(rc)
                elif z - rz <= supwin + 1e-6:
                    prev |= {c for c, f in rc.items() if f in SUPPORT_FEATURES}
            sup = supported_mask(cur, prev)
            if len(sup) < len(cur):
                for p in patches(cur, sup):
                    if p["reach"] > (1.0 if a.all else a.limit):
                        p["z"] = z; found.append(p)
            recent = [(rz, rc) for rz, rc in recent if z - rz <= max(INTERLEAVE, supwin) + 1e-6] + [(z, dict(cur))]
        found.sort(key=lambda p: -p["reach"])
        bad = [p for p in found if p["reach"] > a.limit]
        failed += len(bad)
        worst = found[0]["reach"] if found else 0.0
        worst_overall = max(worst_overall, worst)
        print(f"{name}: {nlayers} layers checked. "
              + (f"{len(bad)} patch(es) over air reach past {a.limit:g} mm." if bad else f"Nothing over air past {a.limit:g} mm."))
        shown = found if a.all else bad
        for p in shown[:25]:
            print(f"  z {p['z']:.2f} mm: reaches {p['reach']:.1f} mm from support; "
                  f"spans x {p['x'][0]:.0f}-{p['x'][1]:.0f}, y {p['y'][0]:.0f}-{p['y'][1]:.0f}; "
                  f"{', '.join(p['features'])}")
        if len(shown) > 25:
            print(f"  ... and {len(shown) - 25} more")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

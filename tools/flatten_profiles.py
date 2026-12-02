#!/usr/bin/env python3
"""Flatten Bambu Studio profiles so the command line loads every setting. Stdlib only.

Why: bambu-studio's --load-settings / --load-filaments ignore a profile's "inherits" line,
so a stock BBL profile loads only its own few keys. Symptoms: a small default bed (parts
split onto extra plates; "no object fully inside it", exit 206) and 0 g filament totals.
Fix: resolve the inherits chain (parent first, child keys win), drop "inherits", write JSON.

Usage:
  flatten_profiles.py PROFILES_DIR KIND NAME OUT.json   KIND = machine | process | filament
  flatten_profiles.py --self-test
Example (Windows Studio from WSL):
  flatten_profiles.py ".../resources/profiles/BBL" machine "Bambu Lab P3C 0.4 nozzle" P3C_flat.json
Rebuild the flat files after every Studio update: the stock profiles change.
"""
import json, os, sys, tempfile


def flatten(profiles_dir, kind, name, _seen=None):
    seen = _seen or set()
    if name in seen:
        sys.exit(f"inherits loop at {name!r}")
    seen.add(name)
    path = os.path.join(profiles_dir, kind, name + ".json")
    if not os.path.exists(path):
        sys.exit(f"not found: {path}")
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    parent = d.get("inherits")
    out = flatten(profiles_dir, kind, parent, seen) if parent else {}
    out.update(d)
    out.pop("inherits", None)
    return out


def self_test():
    with tempfile.TemporaryDirectory() as t:
        os.makedirs(os.path.join(t, "machine"))
        def w(n, d):
            with open(os.path.join(t, "machine", n + ".json"), "w") as f:
                json.dump(d, f)
        w("base", {"name": "base", "printable_area": ["0x0", "256x0", "256x256", "0x256"], "a": 1})
        w("mid", {"name": "mid", "inherits": "base", "a": 2, "b": 1})
        w("leaf", {"name": "leaf", "inherits": "mid", "b": 3})
        d = flatten(t, "machine", "leaf")
        assert d["printable_area"][2] == "256x256", d   # grandparent key survives
        assert d["a"] == 2 and d["b"] == 3, d            # nearest definition wins
        assert d["name"] == "leaf" and "inherits" not in d, d
    print("self-test OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif len(sys.argv) == 5:
        d = flatten(sys.argv[1], sys.argv[2], sys.argv[3])
        with open(sys.argv[4], "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1)
        print(f"{sys.argv[4]}: {len(d)} keys")
    else:
        sys.exit(__doc__)

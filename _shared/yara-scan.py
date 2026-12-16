#!/usr/bin/env python3
"""yara-scan.py - run YARA rules over files or a directory tree, JSON output.

Usage:
  yara-scan.py <rules.yar> <path> [path...]

YARA is the standard way to turn "this string/structure appears in the file"
into a named, reusable, shareable detection. Useful beyond malware: matching
framework fingerprints, API keys with a known shape, vendor banners, or a
build artefact that should not appear in a bundle.
"""
import json
import os
import sys

import yara


def main():
    if len(sys.argv) < 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    rules = yara.compile(filepath=sys.argv[1])
    hits = 0
    for target in sys.argv[2:]:
        paths = []
        if os.path.isdir(target):
            for root, _dirs, files in os.walk(target):
                paths.extend(os.path.join(root, f) for f in files)
        else:
            paths = [target]
        for p in paths:
            try:
                matches = rules.match(p, timeout=30)
            except (yara.Error, OSError) as exc:
                print(json.dumps({"path": p, "error": str(exc)}))
                continue
            for m in matches:
                hits += 1
                print(json.dumps({
                    "path": p,
                    "rule": m.rule,
                    "namespace": m.namespace,
                    "tags": m.tags,
                    "strings": [
                        {"identifier": sm.identifier, "offset": inst.offset}
                        for sm in m.strings
                        for inst in getattr(sm, "instances", [])
                    ][:20],
                }))
    print(f"-- {hits} matches", file=sys.stderr)
    return 0 if hits else 1


if __name__ == "__main__":
    sys.exit(main())

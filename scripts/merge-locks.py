#!/usr/bin/env python3
"""Merges the sources locks of several builds (one per platform) into one.
    merge-locks.py <lock to update> <lock>...
Linux x64's sources are the shared "<name>" entries. Another platform's
source that Linux doesn't have, or that differs from Linux's, is kept as
"<name>@<platform>" (check-spc-lock.py looks for that first)."""
import json
import sys

target, others = sys.argv[1], sys.argv[2:]
with open(target, encoding="utf-8") as f:
    doc = json.load(f)
merged = dict(doc.get("sources", {}))
builds = []
for path in others:
    with open(path, encoding="utf-8") as f:
        lock = json.load(f)
    builds.append((lock.get("platform") or "linux-x64", lock["sources"]))
# Linux first: it decides the shared entries.
builds.sort(key=lambda b: (b[0] != "linux-x64", b[0]))
count = 0
for platform, sources in builds:
    for name, entry in sources.items():
        count += 1
        if platform == "linux-x64":
            merged[name] = entry
        elif merged.get(name) == entry:
            merged.pop(f"{name}@{platform}", None)  # the same as Linux's again
        else:
            merged[f"{name}@{platform}"] = entry
doc["sources"] = dict(sorted(merged.items()))
with open(target, "w", encoding="utf-8") as f:
    json.dump(doc, f, indent=2)
    f.write("\n")
print(f"{count} sources from {len(others)} build(s); lock has {len(merged)}")

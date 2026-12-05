#!/usr/bin/env python3
"""Move Oculus-built components to the Oculus Desktop version scheme.

usage: bump-specs.py [--version 27.0] [--rev 1] [--dry-run]

For every component of components.tsv whose fork tag is an `<upstream>-oculus.N` tag (granite*, pantheon-wayland and
components without a fork tag are left alone: library ABI series / unmodified upstream):
  * the fork tag becomes `<version>.<rev>` (27.0.1) in components.tsv and upstream-bases.tsv,
  * the spec gets `Version: 27.0`, `Release: 1`, `%global upstream_version <old>`, the new tag in Source0 and %autosetup,
    and a %changelog entry. The upstream base stays recorded in upstream-bases.tsv and `upstream_version`.
The tags themselves are created in the forks (bump-version.py) and pushed by hand. Idempotent.
"""
import argparse
import os
import re
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {"granite", "granite6", "granite9", "pantheon-wayland"}
TAG_RE = re.compile(r"^(.+)-oculus\.(\d+)$")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="27.0")
    ap.add_argument("--rev", default="1")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    new_tag = f"{a.version}.{a.rev}"
    today = datetime.date.today().strftime("%a %b %d %Y")
    mapping = {}
    rows = open(os.path.join(ROOT, "components.tsv"), encoding="utf-8").read().splitlines()
    out = []
    for row in rows:
        f = row.split("\t")
        if len(f) >= 3 and f[0] not in SKIP and TAG_RE.match(f[2]):
            mapping[f[0]] = (f[1], f[2])
            f[2] = new_tag
        out.append("\t".join(f))
    for name, (upv, old_tag) in mapping.items():
        path = os.path.join(ROOT, "specs", f"oculus-{name}", f"oculus-{name}.spec")
        if not os.path.exists(path):
            print(f"no spec for {name}")
            continue
        t = open(path, encoding="utf-8").read()
        m = re.search(r"/archive/refs/tags/(\S+?)\.tar\.gz", t)
        if not m or not TAG_RE.match(m.group(1)):
            print(f"{name}: no -oculus.N tag in the spec (already bumped or custom), skipped")
            continue
        old_tag = m.group(1)  # the spec is authoritative; components.tsv can lag behind
        t = t.replace(old_tag, new_tag)
        t = re.sub(r"^Version:(\s+)\S+", lambda m: f"Version:{m.group(1)}{a.version}", t, count=1, flags=re.M)
        t = re.sub(r"^Release:(\s+)\d+", lambda m: f"Release:{m.group(1)}1", t, count=1, flags=re.M)
        if "%global upstream_version" not in t:
            t = re.sub(r"^(%global upstream_name .*)$", lambda m: f"{m.group(1)}\n%global upstream_version {upv}", t, count=1, flags=re.M)
        entry = (f"* {today} Oculus Desktop <noreply@oculus-desktop.invalid> - {a.version}-1\n"
                 f"- Oculus Desktop {a.version}: version and fork tag {new_tag} (upstream base {upv}); app IDs are com.oculusdesktop.*\n\n")
        t = t.replace("%changelog\n", "%changelog\n" + entry, 1)
        if not a.dry_run:
            open(path, "w", encoding="utf-8").write(t)
    # upstream-bases.tsv is keyed by fork tag
    bp = os.path.join(ROOT, "upstream-bases.tsv")
    names = set(mapping)
    bl = open(bp, encoding="utf-8").read().splitlines()
    bo = []
    for row in bl:
        f = row.split("\t")
        if len(f) > 1 and f[0] in names and TAG_RE.match(f[1]):
            f[1] = new_tag
        bo.append("\t".join(f))
    if not a.dry_run:
        open(os.path.join(ROOT, "components.tsv"), "w", encoding="utf-8").write("\n".join(out) + "\n")
        open(bp, "w", encoding="utf-8").write("\n".join(bo) + "\n")
    print(f"{len(mapping)} components -> {new_tag}")


main()

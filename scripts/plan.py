#!/usr/bin/env python3
"""What the last build already did, answered from hashes alone, so the plan can skip a package without starting a container.

  plan.py hash <package>            the package's input hash (its spec directory, its components.tsv row and, through
                                    lanes.deps, the hashes of the packages it builds against)
  plan.py skip [--marks DIR] [--clean "lanes"]
                                    JSON array of the packages whose hash equals the one the previous build recorded in
                                    DIR/<lane>/<package>; lanes named by --clean (or "all") skip nothing

The inputs mirror what scripts/local-build.sh hashes for its own skip test, which stays the authority for every step that runs.
A step is only skipped here when the lane also finds its own saved result for the package (lane.sh verify), so a wrong or
stale answer costs a build, never a missing package."""
import glob, hashlib, json, os, sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: open(p, "rb").read()
sha = lambda b: hashlib.sha256(b).hexdigest()

order = [l.strip() for l in open(os.path.join(root, "build-order.txt")) if l.strip() and not l.startswith("#")]
pos = {n: i for i, n in enumerate(order)}
rows = {}
for l in open(os.path.join(root, "components.tsv"), "rb").read().decode().splitlines():
    if l.strip() and not l.startswith("#"): rows[l.split("\t")[0]] = l
deps = {}
for l in open(os.path.join(root, "lanes.deps")):
    if l.strip() and not l.startswith("#") and ":" in l:
        k, v = l.split(":", 1); deps[k.strip()] = v.split()
lane_of, lane_pkgs = {}, {}
for l in open(os.path.join(root, "lanes.tsv")):
    if l.strip() and not l.startswith("#"):
        f = l.rstrip("\n").split("\t"); lane_pkgs[f[0]] = f[2].split()
        for p in f[2].split(): lane_of[p] = f[0]

SKIP_EXTRAS = {"UPSTREAM", "REBUILD", "FETCH", "RAWHIDE", "FEDORA", "BUILDREPO", "FEDORA-GAP", "LOCAL", "HASHEXTRAS",
               "FEDORA-FILES", "spec-overlay.diff"}

def spec_hash(n):
    d = os.path.join(root, "specs", "oculus-" + n)
    if os.path.exists(d + "/LOCAL") or os.path.exists(d + "/NEGATIVO17"):   # sources are vendored in the directory: all of it counts
        files = sorted(os.path.join(a, f) for a, _, fs in os.walk(d) for f in fs)
        return sha(b"".join(rd(f) for f in files))
    parts = [rd(os.path.join(d, "oculus-%s.spec" % n))] if os.path.exists(os.path.join(d, "oculus-%s.spec" % n)) else []
    parts += [rd(p) for p in sorted(glob.glob(d + "/*.patch"))]
    parts.append(rows.get(n, "").encode())
    if os.path.exists(d + "/HASHEXTRAS"):   # unit files and helper scripts next to the spec count too
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            if os.path.isfile(p) and not f.endswith((".spec", ".patch")) and f not in SKIP_EXTRAS and ".tar." not in f and not f.endswith(".crate"):
                parts.append(rd(p))
    return sha(b"\n".join(parts))

hashes = {}
for n in order:   # a package depends only on earlier ones, as in local-build.sh, so this order is enough
    h = [spec_hash(n)] + ["%s %s" % (d, hashes[d]) for d in sorted(deps.get(n, [])) if d in hashes and pos[d] < pos[n]]
    hashes[n] = sha("\n".join(h).encode())

def main(a):
    if a and a[0] == "hash":
        print(hashes[a[1]]); return 0
    if a and a[0] == "skip":
        marks, clean = "marks", ""
        i = 1
        while i < len(a):
            if a[i] == "--marks": marks = a[i + 1]; i += 2
            elif a[i] == "--clean": clean = a[i + 1]; i += 2
            else: i += 1
        cl = set(clean.split())
        out = []
        for n in order:
            lane = lane_of.get(n)
            if lane is None or "all" in cl or lane in cl: continue
            f = os.path.join(marks, lane, n)
            if os.path.isfile(f) and open(f).read().strip() == hashes[n]: out.append(n)
        print(json.dumps(out)); return 0
    print(__doc__); return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

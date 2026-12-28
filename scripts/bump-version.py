#!/usr/bin/env python3
"""Give an Oculus component repository the Oculus Desktop version.

usage: bump-version.py [--version 27.0] [--date YYYY-MM-DD] REPO_DIR...

* the top-level meson.build project() version becomes the Oculus Desktop version (27.0),
* every AppStream metainfo gets that release as its newest <release> (the elementary base stays in packages/upstream-bases.tsv),
* libraries whose file version comes from meson.project_version() keep their old version (a changed version changes the
  soname and every dependant), see PINNED below.
Idempotent. Version 27.0 is the first Oculus Desktop release; later releases pass --version 27.1 and so on.
"""
import os
import re
import sys

# (repo dir name, file, previous project version is pinned in place of meson.project_version() on library() version: lines)
PINNED = {
    "oculus-wingpanel": ["lib/meson.build"],
    "oculus-files": ["libcore/meson.build"],
}
PROJECT_RE = re.compile(r"(project\s*\((?:[^()]|\([^()]*\))*?(?<![\w])version\s*:\s*')([^']+)(')", re.S)


def bump_meson(repo, version):
    path = os.path.join(repo, "meson.build")
    text = open(path, encoding="utf-8").read()
    m = PROJECT_RE.search(text)
    if not m:
        return None, False
    old = m.group(2)
    if old == version:
        return old, False
    new = text[:m.start(2)] + version + text[m.end(2):]
    open(path, "w", encoding="utf-8").write(new)
    return old, True


def pin_libraries(repo, old):
    name = os.path.basename(os.path.abspath(repo))
    n = 0
    for rel in PINNED.get(name, []):
        path = os.path.join(repo, rel)
        text = open(path, encoding="utf-8").read()
        # only the library's own file version (a "version:" inside library()/shared_library()), not pkg.generate
        new, pos = [], 0
        for m in re.finditer(r"(?<![\w.])(?:shared_)?library\s*\(", text):
            if m.start() < pos:
                continue
            depth, i = 1, m.end()
            while i < len(text) and depth:
                depth += (text[i] == "(") - (text[i] == ")")
                i += 1
            block = re.sub(r"version\s*:\s*meson\.project_version\(\)", f"version: '{old}'", text[m.start():i])
            new.append(text[pos:m.start()] + block)
            pos = i
        new = "".join(new) + text[pos:]
        if new != text:
            open(path, "w", encoding="utf-8").write(new)
            n += 1
    return n


def add_release(path, version, date):
    text = open(path, encoding="utf-8").read()
    if f'version="{version}"' in text or "<releases>" not in text:
        return False
    m = re.search(r"(\n([ \t]*)<release\b)", text)
    ind = m.group(2) if m else "    "
    entry = (f'\n{ind}<release version="{version}" date="{date}" urgency="medium">\n{ind}  <description>\n'
             f'{ind}    <p>Part of Oculus Desktop {version}.</p>\n{ind}  </description>\n{ind}</release>')
    text = text.replace("<releases>", "<releases>" + entry, 1)
    open(path, "w", encoding="utf-8").write(text)
    return True


def main(argv):
    version, date = "27.0", "2026-12-05"
    args = argv[1:]
    while args and args[0].startswith("--"):
        flag = args.pop(0)
        if flag == "--version":
            version = args.pop(0)
        elif flag == "--date":
            date = args.pop(0)
    if not args:
        print(__doc__, file=sys.stderr)
        return 2
    for repo in args:
        old, changed = bump_meson(repo, version)
        pins = pin_libraries(repo, old) if changed and old else 0
        rel = 0
        for dirpath, dirs, files in os.walk(repo):
            dirs[:] = [d for d in dirs if d not in (".git", "po", "subprojects", "build")]
            for f in files:
                if re.search(r"\.(metainfo|appdata)\.xml(\.in)*$", f):
                    rel += add_release(os.path.join(dirpath, f), version, date)
        print(f"{os.path.basename(os.path.abspath(repo))}: project {old} -> {version if changed else '(unchanged)'}, "
              f"{pins} pinned library file(s), {rel} metainfo release(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

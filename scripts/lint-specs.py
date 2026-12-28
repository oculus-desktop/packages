#!/usr/bin/env python3
"""Lint the specs that live in component repositories (scripts/fetch-specs.sh puts them in one place).

  scripts/lint-specs.py <spec>...      Exits 1 with the problems listed."""
import re, sys

problems = []
for path in sys.argv[1:]:
    t = open(path).read()
    body = t.split("\n%changelog")[0]
    def bad(what):
        problems.append(f"{path.rsplit('/', 1)[-1]}: {what}")
    if re.search(r"^Patch\d*:", body, re.M):
        bad("Patch: in our own code; change the source")
    if re.search(r"^\s*(sed|patch)\b|-exec sed\b", body, re.M):
        bad("edits files during the build; change the source")
    if not re.search(r"^Release:\s*%autorelease -b \d+$", body, re.M):
        bad("Release must be %autorelease -b <N>")
    if "%autochangelog" not in t:
        bad("%changelog must be %autochangelog")
    if re.search(r"^find %\{buildroot\}", body, re.M):
        bad("generated file list; list %files")
    if re.search(r"^%global upstream_name|^# Skeleton generated", body, re.M):
        bad("generator leftovers")
    for s in re.findall(r"^Summary:\s*(.*)$", body, re.M):
        if re.fullmatch(r"Oculus Desktop [\w.+-]+", s) or s.endswith(".") or len(s) > 80:
            bad(f"poor Summary: {s}")
    for blk in re.findall(r"^%description[^\n]*\n(.*?)(?=^%|\Z)", body, re.M | re.S):
        if any(len(l) > 80 for l in blk.split("\n")):
            bad("%description line over 80 columns")
    if "%check" not in body and not re.search(r"^# No %%?check:", body, re.M):
        bad("no %check, and no '# No %%check: <why>' comment")
    names = lambda k: {re.sub(r"\s-f\s+\S+", "", " " + m).strip() for m in re.findall(rf"^%{k}((?:[ \t][^\n]*)?)$", body, re.M)}
    for sub in sorted(names("package") - names("files")):
        bad(f"subpackage {sub} has no %files")
    if "%license" not in body:
        bad("no %license")
    if re.search(r"gettext", body) and re.search(r"^meson|^%meson", body, re.M) and ".mo" in body and "%find_lang" not in body:
        bad("translations listed without %find_lang")
    if re.search(r"^%(files[^\n]*\n(?:[^%\n]*\n)*?)%\{_(libdir|bindir|datadir|includedir)\}/\*$", body, re.M):
        bad("globs a shared directory")
if problems:
    print("\n".join(problems))
    sys.exit(1)
print(f"specs ok: {len(sys.argv) - 1}")

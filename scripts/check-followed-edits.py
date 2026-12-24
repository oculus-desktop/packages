#!/usr/bin/python3 -I
"""Finds specs that we take from upstream (a FEDORA, RAWHIDE or NEGATIVO17 marker) and that someone edited by hand since
the last time the bot followed upstream, without putting the edit in the package's spec-overlay.diff. The next follow would
replace the spec and lose that edit without a sound.

Prints one line per package: <name> TAB <commit> TAB <subject>. Exits 0 either way (the workflow opens an issue per line, so a
wrong guess cannot stop the follow). Needs the full git history.

usage: check-followed-edits.py [repo-dir]   env: FOLLOW_BOT (author name of the bot, default oculus-desktop-dispatch[bot])
"""
import os, re, subprocess, sys

BOT = os.environ.get("FOLLOW_BOT", "oculus-desktop-dispatch[bot]")
MARKERS = ("FEDORA", "RAWHIDE", "NEGATIVO17")
repo = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")


def git(*args):
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, text=True).stdout


def trivial(line):
    # What a release changes in every spec: the release number, the changelog, blank lines and comments
    s = line[1:].strip()
    return s == "" or s.startswith("#") or s.startswith("Release:") or s.startswith("* ") or s.startswith("- ")


def edits_beyond_release(commit, spec):
    """True when the commit changes lines of the spec other than release number and changelog entries."""
    # The commit that adds the spec is the import of upstream's, not an edit of it
    if git("show", "--format=", "--name-status", commit, "--", spec).startswith("A"):
        return False
    diff = git("show", "--format=", "-U0", commit, "--", spec)
    in_changelog = False
    for line in diff.splitlines():
        if line.startswith(("+++", "---", "@@", "diff ", "index ")):
            continue
        if line[1:].startswith("%changelog"):
            in_changelog = True
        if line[:1] in "+-" and not in_changelog and not trivial(line):
            return True
    return False


def main():
    found = 0
    specs = sorted(os.listdir(os.path.join(repo, "specs")))
    for d in specs:
        base = os.path.join("specs", d)
        if not any(os.path.exists(os.path.join(repo, base, m)) for m in MARKERS):
            continue
        spec = os.path.join(base, d + ".spec")
        if not os.path.exists(os.path.join(repo, spec)):
            continue
        overlay = os.path.join(base, "spec-overlay.diff")
        # Newest first; stop at the bot's last follow
        for line in git("log", "--format=%H%x09%an%x09%s", "--", spec).splitlines():
            sha, author, subject = line.split("\t", 2)
            if author == BOT:
                break
            if not edits_beyond_release(sha, spec):
                continue
            # An edit that came with, or is covered by, a later change to the overlay is kept by the follow
            touched = git("log", "--format=%H", f"{sha}^..HEAD", "--", overlay).split() if os.path.exists(os.path.join(repo, overlay)) else []
            if touched:
                break
            print(f"{d.removeprefix('oculus-')}\t{sha[:9]}\t{subject}")
            found += 1
            break
    return 0


sys.exit(main())

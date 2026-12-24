#!/usr/bin/env python3
"""Publish the symbols of every repo image published before the debug packages left pantheon-repo.

usage: backfill-symbols.py --tool <oculus-debuginfod checkout> --shard N [--image <registry/name>] [--repo <registry/name>]
       backfill-symbols.py --tool <oculus-debuginfod checkout> --finish     once every shard has succeeded

All of it takes longer than one CI job may run, so the tags are split: shard N takes the Nth run of --chunk tags,
oldest first (new tags land at the end, so shards don't shift under each other), and the last shard takes the rest.
Goes through its tags newest first. A layer or debug package already handled is skipped, told by its content
and not its name (packages were rebuilt without a new release) or its bytes (each publish signs them again), and the publisher leaves build-ids that have a tag
alone, so running it again after a failure carries on. SIGNING_KEY, SIGNING_PASSPHRASE, GHCR_USER and GHCR_TOKEN:
as for publish/publish-debuginfo.py. Needs skopeo, rpm, rpm2cpio, cpio, gpg and zstd.
"""
import argparse
import importlib.util
import json
import pathlib
import shutil
import subprocess
import sys
import tarfile
import tempfile

DONE = "backfill-history-done"


def load_publisher(tool):
    path = pathlib.Path(tool) / "publish" / "publish-debuginfo.py"
    spec = importlib.util.spec_from_file_location("publisher", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def is_debug(name):
    return "-debuginfo-" in name or "-debugsource-" in name


def query(rpm, tag):
    return subprocess.run(["rpm", "-qp", "--nosignature", "--qf", "%{" + tag + "}", str(rpm)],
                          check=True, capture_output=True, text=True).stdout


def unpack(layout, layers, target):
    """The RPMs in the image's layers."""
    target.mkdir()
    for layer in layers:
        with tarfile.open(layout / layer.split(":")[1]) as tar:
            for member in tar:
                name = pathlib.PurePosixPath(member.name).name
                if member.isfile() and name.endswith(".rpm"):
                    with tar.extractfile(member) as source, open(target / name, "wb") as out:
                        shutil.copyfileobj(source, out)


def select(rpms, seen):
    """The debug packages not handled yet, with every package built from the same sources."""
    new = {}
    for rpm in sorted(rpms.glob("*.rpm")):
        if is_debug(rpm.name):
            # The main header's digest covers the files' digests and, unlike the file's own, survives re-signing
            digest = query(rpm, "SHA256HEADER")
            if digest not in seen:
                new[rpm] = digest
    wanted = {query(rpm, "SOURCERPM") for rpm in new}
    chosen = [rpm for rpm in sorted(rpms.glob("*.rpm")) if query(rpm, "SOURCERPM") in wanted]
    return chosen, set(new.values())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tool", required=True)
    parser.add_argument("--image", default="ghcr.io/oculus-desktop/pantheon-repo")
    parser.add_argument("--repo", default="ghcr.io/oculus-desktop/debuginfo/rpm")
    parser.add_argument("--insecure", action="store_true", help="plain HTTP destination, for tests")
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("--shard", type=int, help="0 to --shards - 1")
    what.add_argument("--finish", action="store_true", help="record that the history is published")
    parser.add_argument("--shards", type=int, default=7)
    parser.add_argument("--chunk", type=int, default=40)
    args = parser.parse_args(argv)

    publisher = load_publisher(args.tool)
    registry = publisher.Registry(args.repo, args.insecure)
    if DONE in registry.tags():
        print("the history is published already, nothing to do")
        return 0
    if args.finish:
        with tempfile.TemporaryDirectory() as scratch:
            layout = publisher.Layout(pathlib.Path(scratch) / "oci")
            layout.finish([])
            registry.push(layout.directory, DONE)
        return 0

    listed = subprocess.run(["skopeo", "list-tags", f"docker://{args.image}"], check=True, capture_output=True)
    # GHCR lists tags oldest first
    tags = [tag for tag in json.loads(listed.stdout)["Tags"] if tag != "latest"]
    end = None if args.shard == args.shards - 1 else (args.shard + 1) * args.chunk
    tags = tags[args.shard * args.chunk:end][::-1]
    seen_layers, seen_debug, failed = set(), set(), []
    for number, tag in enumerate(tags, 1):
        print(f"### {number}/{len(tags)} {tag}", flush=True)
        try:
            with tempfile.TemporaryDirectory() as scratch:
                scratch = pathlib.Path(scratch)
                source = f"docker://{args.image}:{tag}"
                raw = subprocess.run(["skopeo", "inspect", "--raw", source], check=True, capture_output=True).stdout
                layers = [layer["digest"] for layer in json.loads(raw)["layers"]]
                if seen_layers.issuperset(layers):
                    continue
                subprocess.run(["skopeo", "copy", "--quiet", source, f"dir:{scratch / 'image'}"], check=True)
                # skopeo's dir: format names each blob by its digest alone
                unpack(scratch / "image", layers, scratch / "all")
                shutil.rmtree(scratch / "image")
                chosen, digests = select(scratch / "all", seen_debug)
                if chosen:
                    (scratch / "new").mkdir()
                    for rpm in chosen:
                        rpm.rename(scratch / "new" / rpm.name)
                    shutil.rmtree(scratch / "all")
                    command = [sys.executable, publisher.__file__, "--repo", args.repo]
                    command += ["--insecure"] if args.insecure else []
                    subprocess.run(command + ["rpms", str(scratch / "new")], check=True)
                seen_layers.update(layers)
                seen_debug.update(digests)
        except (subprocess.CalledProcessError, tarfile.TarError, OSError) as error:
            # The other images are still worth publishing; the run fails at the end
            print(f"::error::{tag}: {error}", flush=True)
            failed.append(tag)

    if failed:
        print(f"{len(failed)} images failed: {' '.join(failed)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

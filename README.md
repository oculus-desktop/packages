# packages

Custom RPM spec files, patches, branding assets and GHCR publishing for components that are not in Fedora or need patches.

## Why this repo exists
It keeps the [`os-image`](https://github.com/oculus-desktop/os-image) `Containerfile` clean and declarative. Branding (`oculus-release`, `oculus-backgrounds`, `oculus-logos`), dconf schemas and upstream patches (e.g. Epiphany PWA/codec tweaks, Pantheon integration fixes) are built as real RPMs in CI and published to GHCR instead of being compiled ad hoc during the image build.

## Layout
```text
specs/<package>/<package>.spec   spec file, patches and sources next to it
Containerfile.repo              wraps the built dnf repo as an OCI image
```

## Workflow
1. Add or edit `specs/<name>/<name>.spec` (and patches).
2. Test locally with `rpmbuild -ba` or `mock`.
3. Push. CI rebuilds the RPMs and publishes the repo image to GHCR.
4. `os-image` installs the package from that repo image.


## Upstream policy
- **Fedora packages: upstream first.** For components Fedora ships, fix bugs in the Fedora package and carry a patch here only until it lands.
- **elementary components: downstream only.** elementary does not accept AI-assisted contributions, so we never submit our patches to them. Patches live in our forks and are removed only when upstream makes them unnecessary.
- Every downstream patch gets a header explaining why, a link to the upstream issue/PR, and a removal condition.
- Branding and Oculus-specific policy (presets, dconf) are the only things that stay permanently downstream.

## Pantheon forks
Fedora 45 does not ship Pantheon, so we fork the needed elementary repos as `oculus-desktop/oculus-<name>` and package them here. See [COMPONENTS.md](COMPONENTS.md).

- `scripts/record-upstream-bases.sh` writes `upstream-bases.tsv`: the upstream commit each fork tag is based on, for auditing what upstream state ships.
- `scripts/gen-specs.py` generates skeleton specs for components that have none yet (it skips existing specs, which carry hand edits; `--force` regenerates all) from `components.tsv` and `meson-cache/deps.json`. Hand-written fixes belong in its `EXTRA`, `MESON_OPTS` and `NODEBUG` tables.
- `scripts/local-build.sh [outdir]` builds every spec in `build-order.txt` inside a Fedora 45 container, chaining a local repo. Logs land in `outdir/logs`.
- Fork policy: tag forks at upstream releases (`<version>`), or `<version>-oculus.N` when we build from upstream `main` or carry a patch. Downstream patches live on `oculus/*` branches and are never sent to elementary (see above); they are dropped once upstream no longer needs them.

## Publishing (GitHub Packages / GHCR)
GitHub Packages has no RPM registry, so CI publishes the built dnf repository as an OCI image: `ghcr.io/oculus-desktop/pantheon-repo` (`/repo` inside the image). `.github/workflows/build-rpms.yml` builds every spec in `build-order.txt` with `scripts/local-build.sh`, runs `createrepo_c`, and pushes `Containerfile.repo`.

`os-image` consumes it at build time (`RUN --mount=type=bind,from=...`), so the final OS image carries no extra repo. After the first push, set the `pantheon-repo` package visibility to **public** so other builds can pull it.

Local run: `scripts/local-build.sh ./rpmout`, then `cp -r rpmout/repo repo && podman build -f Containerfile.repo -t localhost/pantheon-repo .`.

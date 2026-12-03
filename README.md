# packages

Custom RPM spec files, patches, branding assets and COPR automation for components that are not in Fedora or need patches.

## Why this repo exists
It keeps the [`os-image`](https://github.com/oculus-desktop/os-image) `Containerfile` clean and declarative. Branding (`oculus-release`, `oculus-backgrounds`, `oculus-logos`), dconf schemas and upstream patches (e.g. Epiphany PWA/codec tweaks, Pantheon integration fixes) are built as real RPMs in Fedora COPR instead of being compiled ad hoc during the image build.

## Layout
```text
specs/<package>/<package>.spec   spec file, patches and sources next to it
.copr/Makefile                   COPR SRPM entrypoint
```

## Workflow
1. Add or edit `specs/<name>/<name>.spec` (and patches).
2. Test locally with `rpmbuild -ba` or `mock`.
3. Push. COPR (configured with the "make srpm" source type pointing at this repo) runs `.copr/Makefile` and rebuilds.
4. `os-image` enables the COPR repo and installs the package.

Build one SRPM manually:
```bash
make -f .copr/Makefile srpm spec=specs/oculus-release/oculus-release.spec outdir=/tmp/out
```

## Upstream policy
- **Upstream first.** Fix bugs in the Fedora package or upstream project and carry a patch here only until it lands.
- Every downstream patch gets a header explaining why, a link to the upstream issue/PR, and a removal condition.
- Branding and Oculus-specific policy (presets, dconf) are the only things that stay permanently downstream.

## Pantheon forks
Fedora 45 does not ship Pantheon, so we fork the needed elementary repos as `oculus-desktop/oculus-<name>` and package them here. See [COMPONENTS.md](COMPONENTS.md).

- `scripts/gen-specs.py` regenerates all skeleton specs from `components.tsv` and `meson-cache/deps.json`. Hand-written fixes belong in its `EXTRA`, `MESON_OPTS` and `NODEBUG` tables.
- `scripts/local-build.sh [outdir]` builds every spec in `build-order.txt` inside a Fedora 45 container, chaining a local repo. Logs land in `outdir/logs`.
- Fork policy: tag forks at upstream releases (`<version>`), or `<version>-oculus.N` when we build from upstream `main` or carry a patch. Downstream patches live on `oculus/*` branches and are removed when upstream catches up.

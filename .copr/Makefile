# COPR "make srpm" entrypoint.
# COPR invokes: make -f .copr/Makefile srpm outdir=<dir> spec=<path>
outdir ?= $(CURDIR)
spec   ?= $(firstword $(wildcard specs/*/*.spec))

.PHONY: srpm
srpm:
	dnf -y install rpm-build rpmdevtools || true
	mkdir -p $(outdir)/sources
	spectool -g -C $(outdir)/sources $(spec)
	rpmbuild -bs $(spec) \
	  --define "_sourcedir $(outdir)/sources" \
	  --define "_srcrpmdir $(outdir)" \
	  --define "_builddir $(outdir)/build"

#!/bin/bash
# Fail when an elementary app id (io.elementary.<app>) is left in a component. GSettings schema ids, io.elementary.desktop.*,
# io.elementary.stylesheet*, Wayland protocol names and org.pantheon.* are allowed (see scripts/rename-ids.py).
# usage: scripts/check-ids.sh REPO_DIR...
exec python3 "$(dirname "$0")/rename-ids.py" --check "$@"

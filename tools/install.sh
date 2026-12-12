#!/bin/sh
# Make the working copy's mod visible to the installed 0 A.D.: a symbolic link
# from the user mod folder to mod/, so edits apply at the next game start.
set -eu
repo=$(cd "$(dirname "$0")/.." && pwd)
mods="${XDG_DATA_HOME:-$HOME/.local/share}/0ad/mods"
mkdir -p "$mods"
if [ -e "$mods/woikos" ] && [ ! -L "$mods/woikos" ]; then
	echo "install: $mods/woikos exists and is not a link; remove it first" >&2
	exit 1
fi
ln -sfn "$repo/mod" "$mods/woikos"
echo "install: $mods/woikos -> $repo/mod"

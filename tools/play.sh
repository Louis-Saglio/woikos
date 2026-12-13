#!/bin/sh
# Play Woikos: links the working copy's mod into 0 A.D.'s user mod folder
# (tools/install.sh) and starts the game with it, leaving the saved mod
# selection of 0 A.D. untouched.
#
#   tools/play.sh            # main menu: Single player > Matches, map "Loess valley"
#   tools/play.sh --quick    # straight into a game on the Loess valley
#   tools/play.sh --quick --seed 7 --size 512
set -eu
repo=$(cd "$(dirname "$0")/.." && pwd)
"$repo/tools/install.sh" >/dev/null

quick=false
seed=1
size=384
while [ $# -gt 0 ]; do
	case "$1" in
		--quick) quick=true ;;
		--seed) seed=$2; shift ;;
		--size) size=$2; shift ;;
		*) echo "play: unknown option $1" >&2; exit 2 ;;
	esac
	shift
done

if $quick; then
	exec pyrogenesis -mod=public -mod=woikos \
		-autostart=random/woikos_loess_valley -autostart-seed="$seed" -autostart-size="$size" \
		-autostart-players=1 -autostart-civ=1:lbk -autostart-player=1 \
		-autostart-biome=generic/temperate -autostart-victory=woikos_population
fi
exec pyrogenesis -mod=public -mod=woikos

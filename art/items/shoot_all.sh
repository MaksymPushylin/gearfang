#!/bin/sh
# Shoots the icons in short batches, one Blender at a time:  sh art/items/shoot_all.sh [all]
# Icons newer than the scripts are skipped, so after a power cut it goes on from where it stopped;
# "all" shoots everything again.
cd "$(dirname "$0")/../.." || exit 1
export MSYS_NO_PATHCONV=1
newest=$(ls -t art/items/*.py | head -1)
for b in "nuts volts octane badge" "blueprint rating scrap carbon" "titan key_rust key_port key_named" \
         "donor_common donor_rare donor_epic donor_legendary" "crate1 crate2 crate3 gift" "nos plate ammo grip" \
         "magnet insure engine turbo" "tires armor launcher chip" "w_rocket w_mine w_repair w_shield" \
         "w_nitro w_emp w_gun w_oil" "chest_1 chest_2 chest_3 chest_4 chest_5"; do
	todo=""
	for n in $b; do
		if [ "$1" = all ] || [ ! "assets/items/icons/$n.png" -nt "$newest" ]; then todo="$todo $n"; fi
	done
	[ -n "$todo" ] || continue
	docker compose run --rm -T blender -t 4 --python art/items/build.py -- icons $todo </dev/null 2>&1 | grep "ICON\|Error\|error\|line "
	echo "BATCH$todo: $(ls assets/items/icons/*.png | wc -l) icons on disk, $(date +%H:%M:%S)"
done
docker compose run --rm -T blender -t 4 --python art/items/build.py -- sheet </dev/null 2>&1 | grep "Error\|error\|line "
echo "FINISHED $(ls assets/items/icons/*.png | wc -l) icons"

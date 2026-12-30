#!/bin/sh
# Rebuilds the logo and the app icon: SVG sources, then the PNGs in assets/icon.
# sh art/icon/render.sh   (from anywhere; needs the python and playwright images)
cd "$(dirname "$0")/../.." || exit 1
sh art/ui/py.sh art/icon/build.py || exit 1
mkdir -p assets/icon
WIN=$(pwd -W 2>/dev/null || pwd)
MSYS_NO_PATHCONV=1 docker run --rm --pull=never --network none -v "$WIN:/p" -w /p mcr.microsoft.com/playwright:v1.49.1-noble sh -c '
set -e
CH=$(ls -d /ms-playwright/chromium_headless_shell-*/chrome-linux/headless_shell | head -n 1)
for q in icon:512 adaptive_background:432 adaptive_foreground:432 adaptive_monochrome:432; do
	n=${q%%:*}; s=${q##*:}
	printf "<!doctype html><body style=\"margin:0\"><img src=\"file:///p/art/icon/%s.svg\" width=%s height=%s style=\"display:block\">" "$n" "$s" "$s" > /tmp/i.html
	"$CH" --no-sandbox --disable-gpu --hide-scrollbars --allow-file-access-from-files --force-device-scale-factor=1 --window-size=$s,$s \
		--default-background-color=00000000 --screenshot=/p/assets/icon/$n.png file:///tmp/i.html 2>&1 | grep -i "written" || exit 1
done' </dev/null

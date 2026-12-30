#!/bin/sh
# Pictures of pages: Chromium from the local playwright image, no network.
#   sh art/ui/shot.sh page.html out.png 1200 800 [more groups of "page out w h"]
# Paths are relative to the project folder.
# DPR=2 doubles the pixels, FLAGS="--default-background-color=00000000" keeps transparency.
cd "$(dirname "$0")/../.." || exit 1
ROOT=$(pwd -W 2>/dev/null || pwd)
CMD=""
while [ $# -ge 4 ]; do
  CMD="$CMD /ms-playwright/chromium_headless_shell-1148/chrome-linux/headless_shell --no-sandbox --disable-gpu --hide-scrollbars --allow-file-access-from-files --enable-logging=stderr --force-device-scale-factor=${DPR:-1} $FLAGS --screenshot=/p/$2 --window-size=$3,$4 file:///p/$1 2>&1 | grep -iE 'OTS|decode|font|written|console' ;"
  shift 4
done
MSYS_NO_PATHCONV=1 docker run --pull=never --rm --network none -v "$ROOT:/p" -w /p mcr.microsoft.com/playwright:v1.49.1-noble bash -c "$CMD" </dev/null

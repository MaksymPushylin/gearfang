#!/bin/sh
# Runs a Python script in Docker from the project folder: sh art/ui/py.sh art/font/build.py [arguments]
cd "$(dirname "$0")/../.." || exit 1
ROOT=$(pwd -W 2>/dev/null || pwd)
MSYS_NO_PATHCONV=1 docker run --pull=never --rm --network none -v "$ROOT:/p" -w /p python:3.12-slim python -B "$@" </dev/null

#!/bin/sh
# The game server: Godot without a window. Scripts are mounted read-only,
# so the project is copied to a private folder where Godot may keep its cache.
set -e
rm -rf /run/gf && mkdir -p /run/gf
cp /srv/project.godot /run/gf/
cp -r /srv/scripts /run/gf/scripts
cd /run/gf
exec godot --headless --path /run/gf -s res://scripts/server/server.gd

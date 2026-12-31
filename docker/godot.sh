#!/bin/sh
# Entry point of the tools container: import | test [name] | run <script> [args] | play [--train=port --auto=1] | web [debug] | demo [debug] | shell
set -e
cd /project
import() { godot --headless --path /project --import >/tmp/import.log 2>&1 || { cat /tmp/import.log; exit 1; }
	grep -E "SCRIPT ERROR|Parse Error|Failed to load script" /tmp/import.log && { cat /tmp/import.log | head -60; exit 1; } || true; }
# page <export preset> <folder in build> <more facts for build_info.json> [debug]
page() {
	trap 'rm -f build_info.json' EXIT
	V=$(sed -n 's,^version/name="\(.*\)",\1,p' export_presets.cfg | head -1)
	printf '{"stamp": %s, "version": "%s"%s}\n' "$(date +%s)" "$V" "$3" > build_info.json
	import
	mkdir -p "build/$2"
	godot --headless --path /project --export-"$([ "$4" = debug ] && echo debug || echo release)" "$1" "build/$2/index.html" >/tmp/export.log 2>&1 || { cat /tmp/export.log; exit 1; }
	grep -E "ERROR" /tmp/export.log | head -20 || true
}
case "$1" in
  import) import; echo "imported" ;;
  test)
    # Every tests/*_test.gd, or only those whose name contains $2.
    [ -d .godot/imported ] || import        # a fresh copy of the project has no imported models yet
    rc=0
    for t in tests/*_test.gd; do
      case "$t" in *"$2"*) ;; *) continue ;; esac
      godot --headless --path /project -s "res://$t" >/tmp/test.log 2>&1 || rc=1
      grep -vE "^Godot Engine|^$|^OpenGL|^WARNING: ObjectDB|at: cleanup|^ERROR: [0-9]+ resources still" /tmp/test.log || true
      # A script error does not change Godot's exit code: fail on it explicitly.
      if grep -qE "SCRIPT ERROR|Parse Error" /tmp/test.log; then echo "!! script errors in $t"; rc=1; fi
      grep -q " 0 failed" /tmp/test.log || rc=1
    done
    [ $rc -eq 0 ] && echo "ALL OK" || echo "SOME TESTS FAILED"
    exit $rc ;;
  run) s="$2"; shift 2; exec godot --headless --path /project -s "res://$s" -- "$@" ;;
  web) page Web web "" "$2"; ls -la build/web ;;
  demo)
    # The demo for GitHub Pages: races against bots without a server.
    page Demo demo ', "demo": true' "$2"
    cp assets/ui/logo.svg build/demo/logo.svg
    cp docs/screens/race-city.jpg build/demo/preview.jpg
    : > build/demo/.nojekyll
    ls -la build/demo ;;
  play) shift; exec godot --headless --path /project --quit-after "${FRAMES:-900}" res://scenes/main.tscn -- "$@" ;;
  shell) exec sh ;;
  *) echo "usage: import | test [name] | run <script> [args] | play [--key=value] | web [debug] | demo [debug] | shell" ;;
esac

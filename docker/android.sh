#!/bin/sh
# Builds build/android/gearfang.apk. The signing key lives in keys/ (outside the
# image and git), so every build updates over the previous one on the phone.
#   GEARFANG_SERVER=ws://192.168.0.10:8095/ws  puts a default server address into the APK
set -e
cd /project
K=/project/keys
if [ ! -f "$K/debug.keystore" ]; then
	keytool -genkeypair -keystore "$K/debug.keystore" -storetype PKCS12 -storepass android -alias gearfang \
		-keyalg RSA -keysize 2048 -validity 10950 -dname "CN=Gearfang Debug" 2>/dev/null
	echo "made keys/debug.keystore"
fi
export GODOT_ANDROID_KEYSTORE_DEBUG_PATH="$K/debug.keystore"
export GODOT_ANDROID_KEYSTORE_DEBUG_USER=gearfang
export GODOT_ANDROID_KEYSTORE_DEBUG_PASSWORD=android

trap 'rm -f build_info.json' EXIT
V=$(sed -n 's,^version/name="\(.*\)",\1,p' export_presets.cfg | head -1)
printf '{"stamp": %s, "version": "%s", "server": "%s"}\n' "$(date +%s)" "$V" "${GEARFANG_SERVER}" > build_info.json
godot --headless --path /project --import >/tmp/import.log 2>&1 || { cat /tmp/import.log; exit 1; }
mkdir -p build/android
godot --headless --path /project --export-debug "Android" build/android/gearfang.apk >/tmp/export.log 2>&1 || { cat /tmp/export.log; exit 1; }
grep -E "ERROR" /tmp/export.log | head -20 || true
rm -f build/android/gearfang.apk.idsig
"$ANDROID_HOME"/build-tools/*/apksigner verify --print-certs build/android/gearfang.apk | head -3
"$ANDROID_HOME"/build-tools/*/aapt2 dump badging build/android/gearfang.apk | grep -E "^package|sdkVersion|targetSdk|native-code|application-label:"
ls -la build/android

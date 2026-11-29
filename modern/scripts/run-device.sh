#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export DEVICE_UDID="${DEVICE_UDID:-$(adb devices | awk '$2 == "device" {print $1; exit}')}";
: "${DEVICE_UDID:?A device UDID is required}"
export APPIUM_URL=http://127.0.0.1:4723
appium --address 127.0.0.1 --port 4723 > appium-ci.log 2>&1 &
server_pid=$!
record_pid=""
mkdir -p target/device-evidence
cleanup() {
  kill "$server_pid" 2>/dev/null || true
  timeout 15s adb -s "$DEVICE_UDID" logcat -d -v threadtime > target/device-evidence/logcat.txt 2>&1 || true
  timeout 10s adb devices -l > target/device-evidence/adb-devices.txt 2>&1 || true
  if [ -n "$record_pid" ]; then
    adb -s "$DEVICE_UDID" shell pkill -INT screenrecord >/dev/null 2>&1 || true
    wait "$record_pid" 2>/dev/null || true
    adb -s "$DEVICE_UDID" pull /sdcard/mobile-quality.mp4 target/device-evidence/session.mp4 >/dev/null 2>&1 || true
    adb -s "$DEVICE_UDID" shell rm -f /sdcard/mobile-quality.mp4 >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT
if [ "${CI:-}" = "true" ] && [ "${RECORD_DEVICE_VIDEO:-}" = "true" ] && [ "${COMMERCE_FIXTURE:-}" = "true" ]; then
  adb -s "$DEVICE_UDID" shell screenrecord --time-limit 180 /sdcard/mobile-quality.mp4 > target/device-evidence/recording.log 2>&1 &
  record_pid=$!
fi
for attempt in $(seq 1 60); do
  if curl --fail --silent "$APPIUM_URL/status" >/dev/null; then
    ready=false
    for check in $(seq 1 30); do
      if [ "$(timeout 5s adb -s "$DEVICE_UDID" get-state 2>/dev/null || true)" = device ] &&
         [ "$(timeout 5s adb -s "$DEVICE_UDID" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r' || true)" = 1 ]; then
        ready=true
        break
      fi
      sleep 2
    done
    [ "$ready" = true ] || { echo "Emulator readiness gate failed" >&2; exit 1; }
    mvn -B -Pdevice verify
    exit
  fi
  kill -0 "$server_pid" || { echo "Appium stopped"; exit 1; }
  sleep 1
done
echo "Appium did not become ready" >&2
exit 1

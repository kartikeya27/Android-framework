#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export DEVICE_UDID="${DEVICE_UDID:-$(adb devices | awk '$2 == "device" {print $1; exit}')}";
: "${DEVICE_UDID:?A device UDID is required}"
export APPIUM_URL=http://127.0.0.1:4723
appium --address 127.0.0.1 --port 4723 > appium-ci.log 2>&1 &
server_pid=$!
trap 'kill "$server_pid" 2>/dev/null || true' EXIT
for attempt in $(seq 1 60); do
  if curl --fail --silent "$APPIUM_URL/status" >/dev/null; then
    mvn -B -Pdevice verify
    exit
  fi
  kill -0 "$server_pid" || { echo "Appium stopped"; exit 1; }
  sleep 1
done
echo "Appium did not become ready" >&2
exit 1

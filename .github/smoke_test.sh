#!/bin/bash
# ビルドしたアプリをMac上で実際に起動し、常駐まわりの動作を確認する（CI専用）
set -eu
APP="/Applications/LAN Monitor.app"
SERVICE="gui/$(id -u)/com.onoayami.lanmonitor"
ditto "dist/LAN Monitor.app" "$APP"

pid() { launchctl print "$SERVICE" 2>/dev/null | awk '$1=="pid" {print $3; exit}'; }
fail() { echo "NG: $1"; launchctl print "$SERVICE" || true; ps ax | grep "LAN Monitor" || true; exit 1; }
wait_pid() { # $1 と異なるPIDで起動するまで待つ
  for _ in $(seq 40); do
    p=$(pid || true)
    if [ -n "$p" ] && [ "$p" != "$1" ]; then echo "$p"; return; fi
    sleep 1
  done
}
count() { pgrep -f "$APP/Contents/MacOS/" | wc -l | tr -d ' '; }

open "$APP" || true
P1=$(wait_pid none); [ -n "$P1" ] || fail "launchd から起動しない"
sleep 8
[ "$(pid)" = "$P1" ] || fail "起動後に落ちた"
[ "$(count)" = 1 ] || fail "二重に起動している"
echo "OK: launchd から1つだけ起動"

lsappinfo info -only ApplicationType "$(lsappinfo find pid="$P1")" | tee /dev/stderr | grep -q UIElement || fail "Dockに表示される種類になっている"
echo "OK: Dockに表示されない"

kill -9 "$P1"
P2=$(wait_pid "$P1"); [ -n "$P2" ] || fail "異常終了後に再起動しない"
echo "OK: 異常終了後に自動で再起動"

sleep 12
osascript -e 'tell application id "com.onoayami.lanmonitor" to quit'
sleep 15
[ "$(count)" = 0 ] || fail "終了したのに動いている"
echo "OK: 通常の終了では再起動しない"

open "$APP" || true
P3=$(wait_pid none); [ -n "$P3" ] || fail "終了後に開き直せない"
echo "OK: 終了後に開き直せる"

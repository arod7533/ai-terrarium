#!/bin/sh
# Optional one-time setup. Run as root on ZimaOS, passing the published source commit.
set -eu
revision=${1:?Pass the exact published 40-character source commit}
case "$revision" in *[!0-9a-f]*|'') echo 'Invalid source revision' >&2; exit 1;; esac
[ "${#revision}" -eq 40 ] || exit 1
[ "$(id -u)" -eq 0 ] || { echo 'Run as root on ZimaOS' >&2; exit 1; }
command -v python3 >/dev/null || { echo 'Host Python 3 is required; automatic updates are not installed' >&2; exit 1; }
command -v docker >/dev/null
command -v systemctl >/dev/null
command -v curl >/dev/null
docker compose version >/dev/null
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT HUP INT TERM
base="https://raw.githubusercontent.com/arod7533/ai-terrarium/$revision"
curl --fail --silent --show-error "$base/scripts/update_zimaos.py" -o "$stage/update_zimaos.py"
curl --fail --silent --show-error "$base/deploy/zimaos/terrarium-update.service" -o "$stage/terrarium-update.service"
curl --fail --silent --show-error "$base/deploy/zimaos/terrarium-update.timer" -o "$stage/terrarium-update.timer"
install -d -m 700 /DATA/.config/terrarium
install -m 700 "$stage/update_zimaos.py" /DATA/.config/terrarium/update_zimaos.py
install -m 644 "$stage/terrarium-update.service" /etc/systemd/system/terrarium-update.service
install -m 644 "$stage/terrarium-update.timer" /etc/systemd/system/terrarium-update.timer
systemctl daemon-reload
# Keep app idle and do not click Start during this one-time older-image transition.
python3 /DATA/.config/terrarium/update_zimaos.py --bootstrap
systemctl enable --now terrarium-update.timer
systemctl list-timers terrarium-update.timer --no-pager

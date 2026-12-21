#!/bin/bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
(( EUID != 0 )) || { echo 'Use a normal desktop account' >&2; exit 1; }
python3 -I -B verify_kit.py
umask 077
session=$(mktemp -d /tmp/bowl-kali.XXXXXXXX)
trap 'rm -rf -- "$session"' EXIT
export XDG_CONFIG_HOME="$session/config" XDG_CACHE_HOME="$session/cache" XDG_DATA_HOME="$session/data"
mkdir -p "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME" "$XDG_DATA_HOME"
image="$PWD/Bowl-0.1.0-alpha.1-linux-x64.AppImage"
chmod u+x "$image"
cd "$session"
case ${1:-} in
  --extract) "$image" --appimage-extract >/dev/null; image="$session/squashfs-root/AppRun"; shift ;;
esac
case ${1:-auto} in
  x11|wayland) options=("--ozone-platform=$1") ;;
  auto) options=() ;;
  *) echo "Usage: bash start.sh [--extract] [x11|wayland]" >&2; exit 2 ;;
esac
"$image" "--user-data-dir=$session/profile" "${options[@]}"

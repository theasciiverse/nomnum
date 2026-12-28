#!/bin/sh
# Records the 100x30 catalog preview, asciiverse/nomnum.cast
# (hub/RECORDING.md): the game's own --autoplay in Mixed from level 5, silent.
# The seed makes every recording the same. castthin.py keeps the file small;
# the program is stopped in play, so the recording ends on the game. Needs
# asciinema 3.
#   asciiverse/record-preview.sh target/release/nomnum [out.cast] [seconds] [seed] [level] [mode]
set -eu
binary=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
here=$(cd "$(dirname "$0")" && pwd)
out=${2:-$here/nomnum.cast}
seconds=${3:-48}
seed=${4:-4}
level=${5:-5}
mode=${6:-mixed}
home=$(mktemp -d)
trap 'rm -rf "$home"' EXIT
mkdir "$home/bin" && cp "$binary" "$home/bin/nomnum"
cd "$home"  # nothing in the recording names a local path
export HOME="$home" XDG_STATE_HOME="$home/state" PATH="$home/bin:$PATH" \
  USER=player LOGNAME=player TERM=xterm-256color COLORTERM=truecolor \
  LANG=C.UTF-8 ALSA_CONFIG_PATH=/dev/null PULSE_SERVER=none
unset XDG_CONFIG_HOME XDG_DATA_HOME
asciinema rec --headless --overwrite -q --window-size 100x30 --idle-time-limit 2 \
  --capture-env "TERM,COLORTERM,LANG" --title "nomnum" \
  --command "timeout --foreground $seconds nomnum --mute --autoplay --mode $mode --level $level --seed $seed" \
  "$home/raw.cast" || true
python3 -I "$here/castthin.py" "$home/raw.cast" "$out"

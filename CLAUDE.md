# nomnum (Asciiverse packaging)

Aaron Bockelie's math arcade game (Rust, Ratatui, cpal, MIT), packaged for the
Asciiverse catalog (id `nomnum`, kind `game`, genre `arcade`). Children learn
from it. Not our code: keep our changes small and separate, and list every one
in PATCHES.md.

- `upstream` is github.com/aaronsb/nomnum (branch `main`, tags `v0.x.y`, which
  we never push); ours is branch `asciiverse`, `origin`
  github.com/theasciiverse/nomnum.
- Build: `cargo build --release --locked` (needs `libasound2-dev`); test:
  `cargo test --release --locked --workspace`.
- After every upstream merge check the arithmetic: `cargo test --release
  --locked math_dump -- --ignored --nocapture | asciiverse/check-math.py`. New
  sentences must be taught to the script; read all new texts too.
- Release: tag `v<version>-av.<n>`, push it. Linux is glibc on Ubuntu 22.04,
  linked to `libasound.so.2`: ALSA loads its PipeWire and PulseAudio plugins at
  run time, which a static binary can't.
- State is in `$XDG_STATE_HOME/nomnum`. Scripted runs set a scratch `HOME` and
  `XDG_STATE_HOME`, plus `ALSA_CONFIG_PATH=/dev/null PULSE_SERVER=none` and
  `--mute`, all in the same command, so that nothing is heard.
- An eaten number stays on the board as a faint ghost: a script that reads the
  screen must not take it for a number.
- Preview: `asciiverse/record-preview.sh target/release/nomnum` (the seed makes
  it repeat).
- Catalog drafts: `asciiverse/nomnum.toml` and `.md`, copied to hub.

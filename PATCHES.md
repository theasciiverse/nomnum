# Changes from upstream

This is the Asciiverse packaging of [nomnum](https://github.com/aaronsb/nomnum)
by Aaron Bockelie, a math arcade game in Rust with Ratatui (MIT, `LICENSE`).
Upstream is the `upstream` remote; this build is `main` at 58d70e8 (December 9,
2026), version 0.6.0. The `asciiverse` branch carries the changes below, one
commit each. The game, its rules, questions, texts and sounds are upstream's.

## Code

- **State folder** (`src/store.rs`): settings and high scores are in
  `$XDG_STATE_HOME/nomnum` (default `~/.local/state/nomnum`; Windows
  `%LOCALAPPDATA%\nomnum`) instead of the config and data folders. Files in
  the old places are copied over once.
- **Session log** (`src/log.rs`, new; `src/app.rs`, `src/main.rs`):
  `LOG_LEVEL=info nomnum 2>nomnum.log` has the start, games, eats, catches and
  gates; `debug` adds every key and a snapshot a second.
- **Silent tests** (`src/audio/`): no sound device opens in tests. The one test
  that played a sound (ignored by default) now checks this instead.
- **Arithmetic check** (`src/game/tests/math_dump.rs`,
  `asciiverse/check-math.py`, new): the test prints boards of every mode and
  gate problems with their explanations, and the script, which shares no code
  with the game, works them all out again. It runs in the release workflow.

## Packaging

- `.github/workflows/asciiverse-release.yml` (new): av archives for Linux
  (glibc 2.35 or newer, needs `libasound2`), macOS and Windows, on x86-64 and
  ARM64, plus SHA256SUMS, on a `*-av.*` tag.
- `.github/workflows/asciiverse-smoke.yml`, `asciiverse/smoke-local.py` (new):
  hub's smoke test against this repo's own release, for the time before the
  title is in the public catalog.
- `asciiverse/record-preview.sh`, `asciiverse/castthin.py` (new): the catalog
  preview.
- `asciiverse/nomnum.toml`, `.md`, `.cast` (new): the catalog manifest, store
  page and preview.
- `README.md`: this edition, the state folder, the session log.
- `CLAUDE.md`, `PATCHES.md`, `UPSTREAM.md` (new): notes.

# MELE Mod Lab

Version-controlled workspace for Mass Effect Legendary Edition mod debugging, notes, and future mod-development experiments.

This repo is intentionally separate from both the Steam game install and ME3Tweaks Mod Manager's managed data. Treat game files, ME3Tweaks folders, and downloaded mod archives as source evidence unless a task explicitly calls for edits.

## Known Local Paths

- Game install: `D:\games\steamapps\common\Mass Effect Legendary Edition`
- ME3Tweaks data/setup: `D:\Modding\mele-modding\me3-tweaks-mod-manager`
- Modding downloads: `D:\Modding\mele-modding`
- Current issue mod archive: `D:\Modding\mele-modding\LE1 Power and Talent Overhaul-2467-1-5-1748294823.7z`

## Working Rules

- Keep investigations reproducible with committed notes and scripts.
- Prefer read-only inventory before changing game or mod files.
- Do not commit large archives, extracted game assets, generated backups, or private logs unless they have been deliberately sanitized.
- Record commands and findings when they matter for later debugging.

## Suggested Structure

- `handoff.md`: current context and next-agent starting point.
- `notes/`: investigation notes, findings, and timelines.
- `scripts/`: helper scripts for read-only inventory or controlled experiments.
- `evidence/`: small text exports only; avoid large binary assets.

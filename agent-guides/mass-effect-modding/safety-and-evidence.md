# Safety And Evidence

This repo is an investigation workspace. Treat game files, ME3Tweaks-managed folders, downloaded archives, and profile/save/config state as evidence unless the user explicitly approves a specific mutation after the current conversation boundary.

## Evidence Priority

For active bugs, prefer evidence in this order:

1. Active game install.
2. ME3Tweaks installed metadata and managed source folders.
3. Runtime logs and service-cache/provenance data.
4. Repo notes and handoff.
5. Downloaded mod archives.

A downloaded archive can explain what a mod might install, but it is not proof of the active installed state.

## Before Mutating Anything

Record the proposed action before asking or acting:

- action
- why it may help
- affected files/state
- whether it touches the user's play install, a lab target, ME3Tweaks metadata, ASIs, saves, profile/config, or logs
- rollback plan

Use `templates/mutation-record.md` for this.

## Common Mutating Actions

Treat these as mutations:

- reinstalling, disabling, or changing a mod
- Mod Manager repair, validation with repair, backup, restore, or target changes
- Steam/EApp verification
- editing packages, config, coalesced files, 2DA packages, moddesc, merge mods, or DLC folders
- installing or removing ASIs
- running the game for a repro when it writes logs, autosaves, profile timestamps, or config
- generating large package dumps or function logs

## Evidence Hygiene

- Keep committed evidence small and sanitized.
- Do not commit archives, extracted game assets, raw private logs, generated backups, package dumps, or texture/audio payloads.
- Prefer short text summaries, command notes, hashes, filenames, and narrowed excerpts.
- If a large artifact is required, record where it exists locally and why it was generated rather than committing it.

## Source Anchors

- Repo rules: `AGENTS.md`, `README.md`, `handoff.md`, `notes/`.
- Debugging/logging cautions: [Debugging the Mass Effect Trilogy](../../docs/legendaryexplorer-wiki/Debugging-the-Mass-Effect-Trilogy.md)
- Package dump size caution: [Package Dumper](../../docs/legendaryexplorer-wiki/Find-very-specific-usages-of-things-with-Package-Dumper.md)


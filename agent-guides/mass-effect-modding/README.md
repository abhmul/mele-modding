# Mass Effect Modding Agent Guide

This folder is a compact operating guide for agents working in this repo. It is not the source of truth. The source of truth is the local `docs/` tree, especially `docs/legendaryexplorer-wiki/`.

Use this guide to build the right mental model before loading large docs into context. When a claim matters, follow the links in `source-map.md` and verify against the source doc.

## Read Order

1. Repo context: `README.md`, `handoff.md`, and the latest note in `notes/`.
2. This file.
3. `mental-model.md`.
4. `debugging-playbook.md`.
5. Topic file as needed:
   - `safety-and-evidence.md`
   - `local-state-map.md`
   - `me3tweaks-workflows.md`
   - `le1-power-and-combat-debugging.md`
   - `tool-selection.md`
   - `source-map.md`
6. Templates when recording a mutating action or gameplay repro:
   - `templates/mutation-record.md`
   - `templates/repro-run.md`

## Core Stance

- Treat the active installed game state as evidence. A downloaded mod archive is only source material.
- Prefer read-only inventory before any game, ME3Tweaks, or mod-source mutation.
- In Mass Effect modding, many bugs are not visible from ordinary logs. Build a narrow repro, then inspect the actual package/table/script path.
- Compare a failing path against a working control path. Example: enemy-killed Combat Drone fails, timeout despawn works.
- Do not assume "the file exists" means "the game used that object." Mount order, import resolution, object names, merge state, and runtime loading all matter.
- Keep evidence small and sanitized. Do not commit archives, extracted assets, raw private logs, backups, or generated dumps.

## Experienced Modder Heuristics

- First prove what is installed, mounted, merged, and loaded.
- Then identify the smallest behavior split: works vs fails.
- Then map gameplay behavior to tables, package objects, scripts, and native-code boundaries.
- Only after narrowing should you add diagnostic ASIs, function logs, package dumps, or mutable experiments.
- If two mods touch the same package, table, config section, or mount path, assume compatibility needs proof.

## Fast Routing

- Need repo safety rules: `safety-and-evidence.md`.
- Need local path/state distinctions: `local-state-map.md`.
- Need Mod Manager install/merge/isolation workflow: `me3tweaks-workflows.md`.
- Need Legendary Explorer/package search workflow: `tool-selection.md`.
- Need LE1 power/combat reasoning: `le1-power-and-combat-debugging.md`.
- Need source docs: `source-map.md`.

## Context Discipline

The local docs are large. Do not bulk-read them. Use this guide and `source-map.md` to choose one or two source docs, then use `rg` for exact terms such as a class name, 2DA name, package file, property, or function.

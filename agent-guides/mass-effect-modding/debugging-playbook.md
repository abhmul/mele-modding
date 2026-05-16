# Debugging Playbook

Use this for Mass Effect mod bugs before proposing fixes. The goal is to narrow behavior with evidence, not to churn the user's active install.

## 1. Establish Active State

- Identify the game target being tested.
- Identify installed DLC/mod folders, not just downloaded archives.
- Check ME3Tweaks-managed source only as source evidence; compare it to installed state when relevant.
- Check runtime logs only for load/mount evidence and obvious errors. Absence of errors is common.
- Record mod versions, install options, required DLC, mount numbers, merge files, and active ASIs.

## 2. Build A Minimal Behavior Split

Capture the smallest pair of outcomes:

- failing condition vs working condition
- modded vs vanilla/minimal
- current stack vs isolated lab
- enemy kill vs timeout
- one class/rank/location vs another

For combat/power bugs, record save, map, class, level, squad, enemy type, power rank, target, and exact failure mode.

## 3. Prefer A Lab Target

Use a separate clean or copied install target where possible. Install only:

1. baseline game and required ASIs
2. required framework mods
3. suspect mod
4. interacting mods only as needed

Do not use backup folders as live targets unless the tool explicitly supports it. Do not mutate the user's personal install until the action, reason, and affected files/state are recorded.

## 4. Map Behavior To Data

Use the docs and tools to map symptom to the relevant layer:

- package file and object/class
- 2DA table and row
- script function
- config handler
- mount priority conflict
- import/object reference
- native-code boundary

For a power bug, start with the power table row and follow it to script class, game properties/effects, spawned objects/templates, and cleanup paths.

## 5. Inspect Before Instrumenting

Use read-only inspection first:

- Package Editor for packages, exports, imports, properties, metadata, scripts, Bio2DAs.
- Asset Database for finding classes/assets/usages by name/category.
- Package Dumper for text-searching package contents when normal search is not enough.
- Mod Manager deployment/diagnostic checks where safe and understood.

Add runtime diagnostics only after narrowing:

- Script Debugger when variable inspection is needed.
- Function Logger for short repro traces only; it can generate large logs.
- Kismet Logger, Linker Printer, Console Extension, ProcMon only when the narrowed question calls for them.

## 6. Compare Paths

For every suspected object/function/table row, ask:

- Is it used in the working path?
- Is it used only in the failing path?
- Does the failing path touch damage, death, destruction, controller, owner, faction, timer, or cleanup code?
- Does a runtime object resolve to the expected package export?
- Did another mod mount higher and override the same file?

## 7. Propose Mutations Last

Before any destructive or game-mutating action, record:

- action
- why it may help
- exact files/state affected
- rollback path or why no rollback exists

Examples of mutating actions: reinstalling a mod, restoring vanilla, rebuilding config merges, installing diagnostic ASIs, editing packages, changing mount metadata, generating large dumps, or running tools that repair TOCs/config.

## Source Docs

- [Debugging the Mass Effect Trilogy](../../docs/legendaryexplorer-wiki/Debugging-the-Mass-Effect-Trilogy.md)
- [Package Editor Basics](../../docs/legendaryexplorer-wiki/Package-Editor-Basics.md)
- [Asset Database](<../../docs/legendaryexplorer-wiki/Finding-in-game-assets-quickly-(Asset-Database).md>)
- [Package Dumper](../../docs/legendaryexplorer-wiki/Find-very-specific-usages-of-things-with-Package-Dumper.md)
- [Mounts, Patching and Moddesc](../../docs/legendaryexplorer-wiki/Mounts,-Patching-and-Moddesc-oh-my.md)

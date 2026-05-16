# Handoff

## Context

The user is debugging Mass Effect Legendary Edition LE1 with ME3Tweaks Mod Manager. The immediate mod is Nexus 2467, "LE1 Power and Talent Overhaul" (PTO).

Current symptom: PTO-added Combat Drone freezes/crashes the game when enemies kill the drone in combat. Drone timeout does not crash.

Use the installed ME3Tweaks/game state as active evidence. The downloaded PTO archive is source evidence only, not the installed instance:

- Archive: `D:\Modding\mele-modding\LE1 Power and Talent Overhaul-2467-1-5-1748294823.7z`
- Workspace: `D:\Modding\mele-modding\mele-mod-debug`

Communication requirement: the user is not a Mass Effect modder. Explain modding terms before relying on them. In particular, define `.pcc` package, 2DA table, merge mod, custom DLC, mount priority, ASI, startup package, and ConfigDelta in plain language when discussing next steps.

## Verified So Far

- Game install: `D:\games\steamapps\common\Mass Effect Legendary Edition`
- ME3Tweaks data/setup: `D:\Modding\mele-modding\me3-tweaks-mod-manager`
- Mod Manager executable: `C:\Users\abhmu\Documents\ME3TweaksModManager\ME3TweaksModManager.exe`
- Active PTO DLC: `Game\ME1\BioGame\DLC\DLC_MOD_PowerAndTalentOverhaul`
- PTO active files matched ME3Tweaks-managed source in the prior investigation.
- Runtime logs show PTO mounted and `Startup_MOD_PowerAndTalentOverhaul` loaded.
- No PTO-specific runtime errors or crash dumps were found in the reviewed logs.
- Current modded game install is about 185.8 GiB, but that includes all three LE games and current mods. Local breakdown: ME1 about 43.8 GiB, ME2 about 55.6 GiB, ME3 about 85.8 GiB, Launcher about 0.5 GiB. LE1 installed DLC mods total about 19.1 GiB.
- Steam clean install reference is about 110.22 GiB on disk / 97.10 GiB download for Windows English. Steam does not expose ME1 as a separate normal install; the app has one large trilogy content depot.
- The normal Steam client should not be treated as maintaining two active installs of app `1328670`. To get a fresh second copy, preserve/move the current modded install outside Steam's active install, then let Steam create a new managed clean install. ME3Tweaks can switch between physical copies once they exist.
- Observed free space is too low for any meaningful lab target: C: about 6.5 GiB, D: about 9.7 GiB.
- No supported Mod Manager virtual-overlay/profile system was found for content/basegame mods. Use a clean physical target plus Mod Manager backup/restore/target management.
- Backup/restore can return a physical target to vanilla, but it is not a separate live profile and is a poor fit for swapping the user's personal texture-modded install.
- Focused note: `notes/combat-drone-isolation-2026-05-15.md`
- Latest static package note: `notes/combat-drone-static-package-findings-2026-05-16.md`

## Latest Static Package Findings

- Added read-only helper script: `scripts/pcc_readonly_inspect.py`.
- PTO's custom `SFXGameContent_Powers.BioAI_CombatDrone.OnDeath` in `Startup_MOD_PowerAndTalentOverhaul.pcc` has only 14 bytes of script body and references only `SFXGame.BioAiController.OnDeath` plus the `oKiller` parameter. It appears to hand enemy-killed drone death directly to normal LE1 AI-controller death handling.
- PTO's safe timeout cleanup path, `SFXGameContent_Powers.SFXPawn_CombatDrone.OnDurationEnded`, is much larger and drone-specific. Embedded script comments and references show it destroys the drone life VFX, guards against double cleanup, removes the drone from the squad, checks drone talent rank, optionally triggers explosion behavior, and chooses death/explosion/despawn VFX and sounds.
- `BioCombatDroneScript.SpawnDrone` explicitly adds the spawned drone to the squad. The spawned `Combat_Drone` template uses `AIController = SFXGameContent_Powers.BioAI_CombatDrone`, `m_eDefaultClassification = BPC_Party`, and `m_bCombatTargetable = True`.
- Basegame `SFXGame.pcc` death functions (`BioAiController.OnDeath`, `BioPawn.Died`, `BioPawn.Destroyed`, and `BioPawnBehavior.ReactToDeath`) touch controller pawn, pawn behavior, squad references, death reaction, destroyed cleanup, equipment cleanup, timers, and superclass death/destruction calls.
- Current strongest hypothesis: enemy damage kills the drone while it is still registered as a squad/party-style BioPawn. PTO's tiny `BioAI_CombatDrone.OnDeath` immediately enters normal LE1 AI/pawn/squad death handling, while the safe timeout path first removes the drone from squad handling and performs drone-specific cleanup.
- Not proven yet: exact readable UnrealScript has not been decompiled in the Legendary Explorer GUI; runtime call order has not been confirmed with Function Logger or Script Debugger; the Bio2DA binary body was partially inspected but not fully decoded into table rows.
- Likely fix direction, once tested in a lab/dev copy: make enemy death run the same early cleanup as timeout, or keep the drone out of full party/squad death handling. Do not attempt this directly against the active play install.

## Verified Local Tooling

- Legendary Explorer: `C:\Users\abhmu\Documents\ME3TweaksModManager\data\ExternalTools\Legendary Explorer\LegendaryExplorer.exe`
- 7-Zip: `C:\Program Files\7-Zip\7z.exe`
- ME3Tweaks ASI manifest/cache: `C:\Users\abhmu\AppData\Local\ME3Tweaks\CachedASIs\manifest.xml`
- Note: Legendary Explorer and 7-Zip are installed but were not found via `Get-Command`, so future agents should call them by full path unless PATH changes.
- The ME3Tweaks ASI manifest includes LE1 Script Debugger entries, but they are marked `hidden` and `devsonly`; they may not appear in the normal ASI Manager list. Do not treat absence from the visible list as proof the ASI does not exist.
- Cached visible LE1 diagnostic ASIs include Debug Logger and Function Logger. Use Debug Logger before Function Logger if runtime instrumentation is needed; Function Logger can create large logs and should be reserved for a short repro window.

## Docs-Based Debugging Frame

Use the local docs under `docs/legendaryexplorer-wiki` as the primary conceptual guide. Relevant pages reviewed:

- `Legendary-Edition-Modding-Getting-Started.md`: terminology for ME3Tweaks Mod Manager, Legendary Explorer, merge mods, packages, TLK, and LE/OT naming.
- `Package-Editor-Basics.md` and `Package-Editor.md`: `.pcc` packages contain Names, Imports, and Exports; Package Editor Tree View is the main place to inspect properties, metadata, scripts, and object references.
- `Finding-in-game-assets-quickly-(Asset-Database).md`: Asset Database is for locating classes/assets/usages across the game and opening them in Package Editor.
- `Find-very-specific-usages-of-things-with-Package-Dumper.md`: Package Dumper can create searchable text dumps when names/properties/usages are hard to find directly.
- `Modifying-2DA-tables-via-a-DLC-mod-(ME1-LE1).md`: LE1 gameplay data often lives in Engine 2DA tables; for Legendary Edition, Bio2DA Merge is preferred over relying on LE1's incomplete DLC 2DA loading behavior.
- `LE1-Power-and-Talent-Documentation.md`: LE1 powers are controlled by a network of 2DAs, UnrealScript classes, startup/content packages, and some native engine functions. Native functions often cannot be inspected directly, so debugging usually works around them by comparing data/script paths.
- `Debugging-the-Mass-Effect-Trilogy.md`: useful tools include game logs, ProcMon for file-load questions, Package Editor debugging checks, and diagnostic ASIs where available. Use heavy loggers sparingly.
- `Mounts,-Patching-and-Moddesc-oh-my.md`: mount priority acts like load priority for DLC mods; higher-mounted mods can override same-named files from lower-mounted mods.

For this bug, frame the problem as a split between two behavior paths:

- Known-safe path: Combat Drone is spawned and later removed by its normal timeout.
- Unsafe path: Combat Drone is spawned, takes enemy damage, enters pawn death/destruction cleanup, then the game freezes/crashes.

The first suspect is therefore not the general ability assignment or cast path. It is the enemy-kill damage/death/destruction path for the spawned drone pawn/template/class, or a native function reached only by that path.

## Next Recommended Steps

The user currently cannot create a lab install but has a save that can quickly test the bug. Start with read-only static inspection, then use the active install only for narrowly scoped repro evidence.

1. Use Legendary Explorer on the active installed packages and ME3Tweaks-managed PTO source to decompile the narrowed functions into readable script: `BioAI_CombatDrone.OnDeath`, `SFXPawn_CombatDrone.OnDurationEnded`, `SFXPawn_CombatDrone.Tick`, `BioAiController.OnDeath`, `BioPawn.Died`, and `BioPawn.Destroyed`.
2. Confirm whether the enemy-killed path ever reaches `OnDurationEnded(true)` before normal LE1 AI/pawn/squad death handling. If it does not, focus on why death cleanup is bypassing the safe timeout cleanup.
3. Use Asset Database or Package Dumper if Package Editor search does not expose the Combat Drone symbols directly.
4. If static inspection is inconclusive, ask the user to run two active-stack repros from the prepared save: enemy-killed drone and timeout control. Record save, location, Shepard class, squad, enemy type, drone rank, kill-vs-timeout result, and whether the process hangs or exits.
5. Add diagnostic ASIs to the active install only with explicit user approval and a written affected-state note. Prefer Debug Logger first. Reserve Function Logger for a short repro because it creates large logs. Use Script Debugger only if live variable inspection is specifically needed and account for it being hidden/dev-only in the ASI manifest.
6. Keep the lab-creation paths below as the later isolation plan when storage/time allows. Do not mutate the active game install for lab setup until the chosen path and affected state are written down.

## Lab Creation Options

### Option A: Fresh Steam Install

- Goal: keep current modded install as a preserved physical copy, hide/remove it from Steam's active app path, then let Steam download a clean LE install.
- Pros: cleanest baseline; Steam can verify/redownload the active clean install.
- Cons: slow download; needs about 110 GiB for the clean install plus room for the preserved current install.
- Next research/action: determine the least-risk way to make Steam stop treating `D:\games\steamapps\common\Mass Effect Legendary Edition` as the active install without deleting the files. Likely candidates are renaming/moving the game folder and/or handling `D:\games\steamapps\appmanifest_1328670.acf`, but this needs a deliberate plan before touching files.

### Option B: Restore LE1, Copy LE1 Lab, Rebuild Current LE1

- Goal: use ME3Tweaks restore to return only LE1 to a clean state, copy the smaller clean LE1/launcher state to a lab location, then restore/reinstall the user's current LE1 mod stack.
- Pros: avoids a full Steam download; likely much faster and lower storage than duplicating the whole trilogy.
- Cons: mutates the current play install; requires confidence that LE1 can be restored/rebuilt exactly, including mod order/options. If any true texture/MEM changes touched LE1 base files, restoration/rebuild risk is higher.
- Known local context: current `Game\ME1` is about 43.8 GiB; LE1 installed DLC mods total about 19.1 GiB. Active LE1 includes `DLC_MOD_ALOT` and `DLC_MOD_ISL`, so do not assume there are no LE1 visual/texture-related mods without checking Mod Manager's installed state.
- Open validation question: can ME3Tweaks launch/mod an ME1-only copied target, or does it require the full Legendary Edition root with Launcher plus ME1/ME2/ME3 structure? ME3Tweaks supports switching physical installation targets, but a minimized LE1-only target is not yet proven.
- Before attempting: export/record the current LE1 installed mod list, install order, and selected options; confirm source mod folders/archives exist for every installed LE1 mod; confirm Mod Manager has a valid vanilla backup/restore path for LE1.

## Safety Notes

- Treat game install, ME3Tweaks-managed folders, and archives as read-only unless the user approves a specific mutation.
- Before destructive or game-mutating actions, record why they may help and what state they affect.
- Keep committed evidence small and sanitized: no archives, extracted assets, raw private logs, or generated backups.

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
- Latest static package note: `notes/combat-drone-static-followup-2026-05-16.md`
- Latest runtime repro note: `notes/combat-drone-runtime-repro-analysis-2026-05-16.md`

## Latest Static Package Findings

- Added read-only helper script: `scripts/pcc_readonly_inspect.py`.
- PTO's custom `SFXGameContent_Powers.BioAI_CombatDrone.OnDeath` in `Startup_MOD_PowerAndTalentOverhaul.pcc` has only 14 bytes of script body and references only `SFXGame.BioAiController.OnDeath` plus the `oKiller` parameter. It appears to hand enemy-killed drone death directly to normal LE1 AI-controller death handling.
- PTO's safe timeout cleanup path, `SFXGameContent_Powers.SFXPawn_CombatDrone.OnDurationEnded`, is much larger and drone-specific. Embedded script comments and references show it destroys the drone life VFX, guards against double cleanup, removes the drone from the squad, checks drone talent rank, optionally triggers explosion behavior, and chooses death/explosion/despawn VFX and sounds.
- `BioCombatDroneScript.SpawnDrone` explicitly adds the spawned drone to the squad. The spawned `Combat_Drone` template uses `AIController = SFXGameContent_Powers.BioAI_CombatDrone`, `m_eDefaultClassification = BPC_Party`, and `m_bCombatTargetable = True`.
- Basegame `SFXGame.pcc` death functions (`BioAiController.OnDeath`, `BioPawn.Died`, `BioPawn.Destroyed`, and `BioPawnBehavior.ReactToDeath`) touch controller pawn, pawn behavior, squad references, death reaction, destroyed cleanup, equipment cleanup, timers, and superclass death/destruction calls.
- Current strongest hypothesis: enemy damage kills the drone while it is still registered as a squad/party-style BioPawn. PTO's tiny `BioAI_CombatDrone.OnDeath` immediately enters normal LE1 AI/pawn/squad death handling, while the safe timeout path first removes the drone from squad handling and performs drone-specific cleanup.
- Not proven yet: exact readable UnrealScript has not been decompiled in the Legendary Explorer GUI; runtime call order has not been confirmed with Function Logger or Script Debugger; the Bio2DA binary body was partially inspected but not fully decoded into table rows.
- Likely fix direction, once tested in a lab/dev copy: make enemy death run the same early cleanup as timeout, or keep the drone out of full party/squad death handling. Do not attempt this directly against the active play install.

## Additional Review Findings - 2026-05-16

This pass was read-only. No game install, ME3Tweaks-managed source, archive, ASI, save, log, or package state was changed.

- Re-ran targeted static checks against the active installed PTO startup package and active `SFXGame.pcc`.
- Installed `Startup_MOD_PowerAndTalentOverhaul.pcc` and `PowerAndTalentOverhaul_2DAMerge.pcc` still hash-match the ME3Tweaks-managed PTO source copies.
- `SFXPawn_CombatDrone.OnDurationEnded` references `Engine.Actor.bDeleteMe` and `Engine.Actor.LifeSpan` in addition to squad removal and VFX/audio work. Treat it as the actual staged cleanup/despawn path, not just cosmetic effects.
- `SFXPawn_CombatDrone.Tick` contains comments for killing the drone if the caster dies and despawning it if game mode changes. It references `DroneDead`, squad members, and player squad state.
- PTO's startup package exposes `SFXPawn_CombatDrone.OnDurationEnded`, `Tick`, `OnSpawn`, and `SetDroneColor`, but no custom `SFXPawn_CombatDrone.Died` or `SFXPawn_CombatDrone.Destroyed` export was found. Enemy damage probably falls through to base `BioPawn.Died` / `BioPawn.Destroyed` unless another runtime path intervenes.
- Because `BioAI_CombatDrone.OnDeath` runs on the controller and `BioPawn.Died` may already have started by then, an AI-level `OnDeath` patch may be too late to prevent bad pawn/squad death state. A pawn-level death hook is worth testing first if Legendary Explorer allows adding/overriding it cleanly.
- Lower-confidence comparison idea: PTO backports Combat Drone from later games, so LE2/LE3 drone death cleanup may be a useful design reference. Do not let that distract from the LE1 evidence path; package formats and native behavior differ.

## Static Follow-up Findings - 2026-05-16

This pass was read-only. No active game, ME3Tweaks-managed source, archive, ASI, save, log, or package state was changed. Details are in `notes/combat-drone-static-followup-2026-05-16.md`.

- Extended `scripts/pcc_readonly_inspect.py` with targeted read-only commands for package-wide function scans, active `Engine.pcc` 2DA row decoding, and arbitrary export reference/name scans.
- Package-wide function scanning found no real caller of `SFXGameContent_Powers.SFXPawn_CombatDrone.OnDurationEnded` in PTO bytecode. Hits were the function's own local references and unrelated local-name false positives.
- `SFXPawn_CombatDrone` still exposes `Tick`, `OnSpawn`, `OnDurationEnded`, and `SetDroneColor`, but no custom `Died` or `Destroyed` override.
- `BioAI_CombatDrone.OnDeath` remains a 14-byte superclass call to `SFXGame.BioAiController.OnDeath` with `oKiller`.
- `OnDurationEnded` checks `Engine.Actor.bDeleteMe` before cleanup, then removes the drone from squad handling before the optional explosion branch. Its explosion branch references `SetCurrentPower` / `AcquireActive`.
- `BioCombatDroneScript.SpawnDrone` has embedded comments for pre-despawning an existing drone, tagging the drone to the caster, and adding it to the squad. It references player squad state, `SFXPawn_CombatDrone`, `BioAiController`, `m_oSquadInterface`, and `GetSquad`.
- The active `BIOG_Combat_Drone_C.Combat_Drone` template contains `m_eDefaultClassification = BPC_Party`, `AIController = SFXGameContent_Powers.BioAI_CombatDrone`, `m_bCombatTargetable = True`, and references to `SFXPawn_CombatDrone`.
- `Default__BioCombatDroneScript` has rank-based drone health values from 275 at rank 1 to 440 at rank 12.
- Active `Powers_Powers` rows confirm `Combat_Drone` uses `BioCombatDroneScript`; attack/rocket/explosion are separate powers; `Combat_Drone_Explode` uses `BioTeslaBurstSuicideScript` with `m_SuicideThreshold`.
- Active `Talent_TalentEffectLevels` rows confirm `Combat_Drone` duration scales from 18 to 30 seconds, and `Combat_Drone_Explode` has configured damage/EMP/radius plus `m_SuicideThreshold = 1.01` at all ranks.
- Stronger static answer: enemy-killed drone death appears to bypass `OnDurationEnded(true)` before base LE1 death/squad handling. If `OnDurationEnded` runs later, the `bDeleteMe` guard may skip the squad-removal cleanup that makes timeout safe.

## Runtime Repro Follow-up - 2026-05-16

This pass was read-only. No game install, ME3Tweaks-managed source, archive, ASI, save, log, package, or mod state was changed by the pass. Details are in `notes/combat-drone-runtime-repro-analysis-2026-05-16.md`.

- User repro result from `tests/combat-drone-repro`: timeout control was stable; enemy-kill repro was also stable; recast-existing-drone was impossible because timeout is shorter than cooldown.
- Test setup: `Save 18 - Therum Ruins`, Therum, Vanguard, Tali/Wrex, Rocket Drone, Geth, Insanity.
- Major runtime difference from the original crash reports: diagnostic ASIs were active, including `LE1DebugLogger-v8.asi` and `LE1FunctionLogger-v4.asi`.
- Uploaded and local ASI logs showed PTO installed/mounted normally: PTO mount `10501`, `Startup_MOD_PowerAndTalentOverhaul` mounted, and PTO 1.5 installed.
- Function Logger produced direct call-order evidence. One timeout drone ran `SFXPawn_CombatDrone.OnDurationEnded` without `ReactToDeath`/`BioAI_CombatDrone.OnDeath`, then destroyed cleanly.
- Five enemy-killed drones took normal pawn damage, then hit `BioPawnBehavior.ReactToDeath` and `BioAI_CombatDrone.OnDeath`, then reached `SFXPawn_CombatDrone.OnDurationEnded` about 0.024s to 0.034s later, usually on the next `SFXPawn_CombatDrone.Tick`, and destroyed cleanly 1.47s to 2.655s later.
- This falsifies the absolute version of "enemy death never reaches `OnDurationEnded`" for the instrumented stable run.
- It supports a refined ordering hypothesis: enemy-kill cleanup is late, not absent. Base pawn/behavior/player-squad death notifications run while the drone is still a squad-associated pawn; only after that does tick-driven `OnDurationEnded` remove it.
- The `bDeleteMe` guard did not block cleanup in this run. Lower confidence on that sub-hypothesis unless a crashing run shows destruction advancing before the tick cleanup.
- No Function Logger evidence for `SetCurrentPower`, `AcquireActive`, `BioTeslaBurstSuicide`, or `Combat_Drone_Explode` during the drone deaths. Explosion branch is lower priority for this specific run.
- Debug Logger showed nine `SFXPawn_CombatDrone_0.SpawnModules` out-of-bounds errors during the stable timeout cleanup. Treat as real PTO script noise, not current enemy-kill proof.
- Debug Logger also showed very large HUD/PTO handler noise: about 131k `ModHandler_HUD_Enhanced.GetPawnAndPowerInt` array bounds errors. This is worth noting but was not tightly tied to drone death.
- Event Viewer in the diagnostic showed a `05/16/2026 00:53:06` `APPCRASH` with fault module `LE1FunctionLogger-v4.asi`, apparently on exit/detach after gameplay. Function Logger is therefore invasive enough to be a plausible timing-mask for the no-crash result.

Current best runtime explanation: enemy-killed Combat Drone can survive if a post-death tick quickly runs `OnDurationEnded` before full destruction. The original freeze/crash may require the narrow window where base death/squad handling sees the still-squad-associated temporary pawn, or where tick cleanup does not happen soon enough. Diagnostic ASIs, especially Function Logger, may change that timing.

## Suggested Tests And Experiments

Use the active install only for read-only package inspection and narrowly scoped repro evidence unless the user explicitly approves a mutation. Use a lab/dev copy for package edits or fix attempts.

### Read-Only Static Tests

1. Open the active installed packages in Legendary Explorer Package Editor and decompile these functions to readable script:
   - `Startup_MOD_PowerAndTalentOverhaul.pcc`: `SFXGameContent_Powers.BioAI_CombatDrone.OnDeath`
   - `Startup_MOD_PowerAndTalentOverhaul.pcc`: `SFXGameContent_Powers.SFXPawn_CombatDrone.OnDurationEnded`
   - `Startup_MOD_PowerAndTalentOverhaul.pcc`: `SFXGameContent_Powers.SFXPawn_CombatDrone.Tick`
   - `Startup_MOD_PowerAndTalentOverhaul.pcc`: `SFXGameContent_Powers.SFXPawn_CombatDrone.OnSpawn`
   - `SFXGame.pcc`: `BioAiController.OnDeath`
   - `SFXGame.pcc`: `BioPawn.Died`
   - `SFXGame.pcc`: `BioPawn.Destroyed`
   - `SFXGame.pcc`: `BioPawnBehavior.ReactToDeath`
2. Answer these static questions before instrumenting:
   - Does enemy-killed drone death call `OnDurationEnded(true)` at all?
   - If it does, does that happen before or after `BioPawn.Died`, `BioAiController.OnDeath`, and `BioPawn.Destroyed`?
   - Is the drone already `bDeleteMe` or otherwise awaiting cleanup before `OnDurationEnded(true)` can remove it from squad handling?
   - Does `OnDurationEnded(true)` always remove the drone from the squad before the optional explosion branch?
   - Does the explosion branch call another power through `SetCurrentPower` / `AcquireActive`, and can that re-enter death/destruction state?
3. Inspect active merged `Engine.pcc` 2DA rows for Combat Drone if decompilation leaves uncertainty:
   - `Powers_Powers`
   - `GameProperty_GameProperties`
   - `GameProperty_GameEffects`
   - `Talent_TalentEffectLevels`
   - `Template_Template`
   Confirm the spawned pawn/template, script class, effect behavior, rank-dependent explosion behavior, and health values.

### Narrow Repro Matrix

If static inspection is inconclusive, ask the user for explicit approval to run the active-stack save only long enough to collect repro evidence. Record save, map/location, Shepard class, squad, enemy type, drone rank, exact power rank/evolution if visible, and whether the process hangs or exits.

Run these in order:

1. Timeout control: summon drone, keep enemies from killing it, wait for normal expiration.
2. Enemy-kill repro: summon drone and let enemies kill it.
3. Recast-over-existing control: summon drone, recast while the old drone is alive, and observe whether PTO's pre-despawn path is stable.
4. Rank variation if feasible: test a low/non-exploding rank versus a higher/exploding rank. If only higher ranks fail, prioritize the `OnDurationEnded(true)` explosion branch. If all ranks fail, prioritize squad/pawn death handling.

### Runtime Instrumentation

Install diagnostic ASIs only with explicit user approval and a written affected-state note. Prefer a lab target. If no lab exists and the user approves active-stack instrumentation, keep the repro window short and remove/disable diagnostics after evidence capture if requested.

1. Use Debug Logger first only if ordinary logs may capture handled errors.
2. Use Function Logger for one short timeout run and one short enemy-kill run. Filter/inspect for:
   - `SFXPawn_CombatDrone.OnDurationEnded`
   - `SFXPawn_CombatDrone.Tick`
   - `BioAI_CombatDrone.OnDeath`
   - `BioPawn.Died`
   - `BioPawn.Destroyed`
   - `BioPawnBehavior.ReactToDeath`
   - `BioBaseSquad.RemoveMember`
   - `Engine.Actor.Destroy`
   - `Engine.Actor.ClearTimer`
3. Use Script Debugger only if live state is specifically needed. High-value variables on the spawned drone are `DroneDead`, `bDeleteMe`, `LifeSpan`, `Controller`, `m_oBehavior`, `m_oBehavior.Squad`, squad interface, caster reference/tag, current power, and whether the pawn is considered in the player party.

### Lab-Only Fix Experiments

Do not try these directly on the user's active play install. Use a lab/dev copy of PTO and the game target.

1. First fix candidate: add or patch `SFXPawn_CombatDrone.Died` so it runs drone cleanup before base pawn death handling.
   - Intended behavior: if the drone has not already cleaned up, call `OnDurationEnded(true)` before `Super.Died(...)`.
   - What it tests: whether removing the drone from squad handling before normal `BioPawn.Died` avoids the freeze.
   - Main risks: double cleanup, death VFX/explosion re-entry, incorrect return value if `Died` expects base behavior to decide success.
2. Second fix candidate: patch `BioAI_CombatDrone.OnDeath`.
   - Variant A: call `SFXPawn_CombatDrone(Pawn).OnDurationEnded(true)` before `Super.OnDeath(oKiller)`.
   - Variant B: call cleanup and skip `Super.OnDeath(oKiller)`.
   - What it tests: whether the base AI-controller death path itself is toxic for this temporary pawn.
   - Main risk: controller/pawn references may already be partially invalid or `BioPawn.Died` may already have reached the bad path.
3. Third fix candidate: avoid full squad/party death handling through data/script changes.
   - Options include changing classification, not adding the drone to the player squad, or using a lighter squad association.
   - Treat this as lower priority because spawn, caster lookup, HUD behavior, targeting, and cleanup currently appear to assume squad membership.
4. Rank/explosion isolation candidate:
   - Temporarily disable the killed-drone explosion branch or force the drone into a non-exploding rank in a lab copy.
   - What it tests: whether the crash is specifically caused by explosion power re-entry rather than ordinary death cleanup.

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

The user currently cannot create a lab install but has a save that can quickly test the bug. Static inspection is now strong enough to prioritize the first lab-only fix path. Use the active install only for narrowly scoped repro evidence, and only with explicit approval for any mutation.

1. Do not mutate the active play install for package edits or fix attempts.
2. Because the stable repro had diagnostic ASIs active, the next active-stack runtime test should isolate the ASI difference if the user approves: temporarily disable diagnostic ASIs, especially `LE1FunctionLogger-v4.asi` and optionally `LE1DebugLogger-v8.asi`, while keeping required LE1 DLC/autoload support intact.
3. Before disabling ASIs, record the action, why it may help, affected ASI/log paths, and rollback path. Disabling ASIs is an active game-stack mutation.
4. Re-run the same save/location enemy-kill test without Function Logger. If stable, repeat several enemy-killed drone deaths before broadening to other locations/ranks. If the crash returns, re-enable Debug Logger only before considering Function Logger again.
5. When a lab/dev target exists, first test a pawn-level hook: add or patch `SFXPawn_CombatDrone.Died` so it calls `OnDurationEnded(true)` before `Super.Died(...)` if cleanup has not already run. Runtime evidence now says this is about moving cleanup before base death/squad notifications, not about adding a cleanup path that never runs.
6. Re-test timeout, enemy-kill, and recast-over-existing paths in the lab. If enemy-kill still fails, isolate rank/evolution and explosion behavior next.
7. Keep the lab-creation paths below as the later isolation plan when storage/time allows. Do not mutate the active game install for lab setup or package fixes until the chosen path and affected state are written down.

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

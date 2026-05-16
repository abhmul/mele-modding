# Combat Drone Runtime Repro Analysis - 2026-05-16

Read-only analysis pass. No game install, ME3Tweaks-managed source, archive, ASI, save, log, package, or mod state was changed by this pass.

Raw downloaded diagnostics and full local ASI logs were inspected from temporary/local game-log locations only and were not copied into the repo.

## Inputs

- Local repro result: `tests/combat-drone-repro/combat-drone-repro-result.md`
- ME3Tweaks diagnostic URL: `https://me3tweaks.com/modmanager/logservice/logviewer?logid=848d68f601efac97d0a19b4383904525`
- Local full ASI logs inspected read-only:
  - `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\Logs\AutoloadEnabler.log`
  - `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\Logs\bink2w64_proxy.log`
  - `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\Logs\DebugLogger.log`
  - `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\Logs\FunctionLogger.log`
  - `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\Logs\TextureOverride.log`

## Plain Terms

- ASI: a native plugin loaded by the game. Debug Logger and Function Logger are diagnostic ASIs. They change the active runtime stack.
- Function Logger: an ASI that hooks UnrealScript function execution and records call order. It is useful, but invasive and very high-volume.
- Timeout path: the drone disappearing because its duration ended.
- Enemy-kill path: the drone being damaged until normal pawn death handling begins.
- Pawn: the in-game actor/character object for the drone.
- Squad membership: the game treating the drone as a member of the player-side squad systems.

## Repro Result

Recorded setup:

- Save: `Save 18 - Therum Ruins`
- Location: Therum
- Shepard class: Vanguard
- Squadmates: Tali, Wrex
- Drone rank: Rocket Drone
- Enemies: Geth
- Difficulty: Insanity

Observed result:

- Timeout control: stable.
- Enemy-kill run: stable; the drone died normally and the game did not freeze or close.
- Recast-existing-drone control: not possible because drone timeout is shorter than the cooldown.

Major difference from the original crash reports: diagnostic ASIs were installed and active for this run.

## Active ASIs In This Run

The uploaded diagnostic and `bink2w64_proxy.log` agree that these ASIs loaded:

- `AutoTOCLE-v2.asi`
- `LE1AutoloadEnabler-v12.asi`
- `LE1ConsoleExtension-v3.asi`
- `LE1DebugLogger-v8.asi`
- `LE1FunctionLogger-v4.asi`
- `LE1TextureOverride-v3.asi`

`bink2w64_proxy.log` shows Function Logger installed hooks for:

- `UObject::ProcessEvent`
- `UObject::ProcessInternal`

Event Viewer in the uploaded diagnostic also shows a `05/16/2026 00:53:06` `APPCRASH` with fault module `LE1FunctionLogger-v4.asi`. This appears to be an exit/detach crash after gameplay, not the originally reported drone-death freeze, but it proves Function Logger was actively affecting the process.

## Load State

Autoload evidence:

- PTO `AutoLoad.ini` found with mount `10501`.
- PTO sound ISB registered: `DLC_MOD_PowerAndTalentOverhaul\Content\snd_talentoverhaul.isb`.
- PTO mounted at `00:37:07.130`.
- `Startup_MOD_PowerAndTalentOverhaul` mounted at `00:37:09.946`.

Installed DLC evidence:

- `DLC_MOD_PowerAndTalentOverhaul`
- Human-readable name: `LE1 Power and Talent Overhaul`
- Version: `1.5`
- Installed at `05/12/2026 19:34:21`
- Installed by Mod Manager Build 136

Basegame merge evidence:

- `Engine.pcc` includes PTO merge artifacts:
  - `PTOFramework.m3m`
  - `DLC_MOD_PowerAndTalentOverhaul-2DAMerge.m3da`

## Runtime Call-Order Summary

Function Logger confirms six combat drone instances in this run.

### Drone 0 - Timeout Control

This appears to be the timeout-control drone:

| Event | FunctionLogger time |
| --- | ---: |
| Pawn begins play | `0314.200` |
| Added/joined squad | `0314.201` to `0314.202` |
| `SFXPawn_CombatDrone.OnSpawn` | `0314.850` |
| `SFXPawn_CombatDrone.OnDurationEnded` | `0358.443` |
| `BioPawn.Destroyed` | `0359.124` |

No `ReactToDeath` or `BioAI_CombatDrone.OnDeath` was logged for Drone 0. That matches a timeout/despawn path rather than enemy death.

`OnDurationEnded -> Destroyed` took about `0.681s`.

### Enemy-Killed Drones

All five later drones took damage and then died through the pawn death path:

| Drone | Pawn begins play | OnSpawn | First damage | Final damage | ReactToDeath / OnDeath | OnDurationEnded | Destroyed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `0559.235` | `0559.919` | `0561.487` | `0566.825` | `0566.826` | `0566.860` | `0568.346` |
| 2 | `0631.878` | `0632.577` | `0632.344` | `0638.279` | `0638.280` | `0638.307`, `0639.490` | `0640.962` |
| 3 | `0693.617` | `0694.297` | `0695.509` | `0700.869` | `0700.870` | `0700.899` | `0702.369` |
| 4 | `0770.755` | `0771.448` | `0772.358` | `0783.813` | `0783.813` to `0783.814` | `0783.837` | `0785.311` |
| 5 | `0829.097` | `0829.785` | `0832.745` | `0837.272` | `0837.272` to `0837.273` | `0837.298` | `0838.783` |

Key ordering:

- Each enemy-killed drone was added to the squad before combat.
- Enemy damage entered normal `Engine.Pawn.TakeDamage` / `BioActorBehavior.TakeDamage`.
- The killing hit then entered `BioPawnBehavior.ReactToDeath`.
- `BioAI_CombatDrone.OnDeath` immediately delegated to `SFXGame.BioAiController.OnDeath`.
- Only after this death handling did `SFXPawn_CombatDrone.OnDurationEnded` run, usually about `0.024s` to `0.034s` later.
- The full pawn/controller destroy path happened later, about `1.47s` to `2.655s` after the first post-death `OnDurationEnded`.

For Drone 1, the exact local sequence around the death was:

1. `Engine.Pawn.TakeDamage`
2. `BioPawn.GenerateTakeDamageEvent`
3. `BioPawnBehavior.ReactToDeath`
4. `BioBaseSquad.GenerateDeathEvent`
5. `BioAI_CombatDrone.OnDeath`
6. `BioAiController.OnDeath`
7. `BioSquadPlayer.OnDeath`
8. Later `SFXPawn_CombatDrone.Tick`
9. `SFXPawn_CombatDrone.OnDurationEnded`
10. `BioPlayerSquad.MemberRemoved`
11. Later `BioPawn.Destroyed`
12. `BioPawnSquadInterface.PawnDestroyed`
13. `Engine.Controller.PawnDied`

This directly confirms the important ordering: enemy-killed cleanup is tick-driven and late relative to the first death/squad notifications.

## Debug Logger Findings

No PTO package-load failure, import failure, or drone-specific fatal error was found.

`SFXPawn_CombatDrone.SetDroneColor` produced nine array bounds errors during the timeout drone cleanup:

```text
SFXPawn_CombatDrone_0.SpawnModules out of bounds (10/6)
```

These only appeared for Drone 0 in this run, and the timeout path remained stable. Treat this as a real PTO script bug/noise source, but not as the current enemy-kill crash explanation.

Debug Logger also recorded very large numbers of HUD/PTO handler array bounds errors:

```text
ModHandler_HUD_Enhanced.GetPawnAndPowerInt
ModHandler_HUD_Enhanced_PTO_*.m_lstMappablePowersPawn0 out of bounds
```

Grouped count from this run:

- Total bounds errors of this class: `131158`
- Main repeated index: `-2147483648`
- Main windows:
  - `00:41:41` to `00:42:45`
  - `00:45:21` to `00:47:39`
  - `00:47:58` to `00:50:58`

These are not tied tightly to a drone death timestamp; they look like persistent HUD/hotkey handler noise. They may matter for broader PTO/HUD stability, but they should not replace the drone death-path hypothesis without more evidence.

## Explosion Branch Check

Function Logger searches did not find `SetCurrentPower`, `AcquireActive`, `BioTeslaBurstSuicide`, or `Combat_Drone_Explode` during the inspected drone deaths.

There were normal drone attack/rocket-related script calls such as `BioCombatDroneAttackScript` and `BioSiegePulseScript`, but the death-cleanup explosion branch is not supported by this run's runtime evidence.

Current priority: death/squad cleanup ordering remains higher than explosion re-entry.

## Hypothesis Update

### 1. "Enemy death never reaches `OnDurationEnded`"

Falsified for this instrumented run.

Enemy-killed drones did reach `SFXPawn_CombatDrone.OnDurationEnded`.

### 2. "Enemy death reaches `OnDurationEnded` too late"

Supported and refined.

`OnDurationEnded` ran after `ReactToDeath`, after `BioAI_CombatDrone.OnDeath`, and after player squad death notifications. It did not run before normal pawn/squad death handling began.

The stable run shows this late cleanup can survive. The prior crash reports still fit if the bad state is intermittent, timing-sensitive, or dependent on a specific actor/location/rank condition.

### 3. "`bDeleteMe` guard skips cleanup"

Not observed in this run.

Cleanup ran after death started and before `BioPawn.Destroyed`, so the `bDeleteMe` guard did not block the cleanup path here. This drops in confidence, but remains possible in a crash case if destruction advances before the tick cleanup runs.

### 4. "Explosion branch causes the crash"

Not supported by this run.

No runtime evidence showed the death explosion branch being invoked.

### 5. "Diagnostic ASIs changed the result"

Plausible.

Function Logger hooks the exact UnrealScript execution machinery involved in this bug and recorded an Event Viewer crash in `LE1FunctionLogger-v4.asi` at process exit. It may change timing enough to mask a race/order problem.

This is not proven, but it is now the most important difference between the old crashing runs and this stable run.

## Current Best Explanation

Enemy-killed Combat Drone does not use the same early cleanup ordering as timeout.

In this successful run, the sequence was:

1. Drone is a squad-associated pawn.
2. Enemy damage kills it.
3. Base pawn/behavior/squad death handling starts while it is still squad-associated.
4. The drone's later tick sees death state and calls `OnDurationEnded`.
5. `OnDurationEnded` removes the drone from player squad handling.
6. The normal destroyed path finishes safely.

The failure likely lives in the narrow window between steps 3 and 5, or in cases where step 4 does not happen soon enough.

## Fix Direction Impact

The lab-only pawn-level hook remains the best first fix candidate, but the reason is now sharper:

- Not because `OnDurationEnded` never runs.
- Because it runs after base death/squad notifications.

First fix candidate remains:

```text
SFXPawn_CombatDrone.Died calls OnDurationEnded(true) before Super.Died(...)
```

or the closest Legendary Explorer-supported equivalent that performs the drone cleanup before ordinary base pawn death/squad handling.

The expected benefit is to remove the temporary squad drone before `BioSquadPlayer.OnDeath` and related death notifications see it as an ordinary party pawn.

## Recommended Next Test

Do not make package edits in the active play install.

The next narrow runtime test should isolate the ASI difference, but disabling ASIs is an active game-stack mutation and should be done only with explicit user approval.

Suggested affected-state record if approved:

- Action: temporarily disable or remove diagnostic ASIs for LE1, especially `LE1FunctionLogger-v4.asi` and optionally `LE1DebugLogger-v8.asi`.
- Why: Function Logger hooks UnrealScript execution and may be masking a timing/order-sensitive drone death crash.
- Affected state: files in `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\ASI` and generated logs in `...\Binaries\Win64\Logs`.
- Do not disable required runtime/support ASIs unless we verify they are safe to remove. In particular, keep LE1 Autoload support for DLC mods.

After disabling only the diagnostic ASIs, rerun:

1. Same save/location enemy-kill test.
2. Repeat enemy-kill for several drone deaths if the first one is stable.
3. If the crash returns, re-enable Debug Logger only for one short run before using Function Logger again.

If the no-diagnostic run is also stable, the crash is likely conditional rather than purely ASI-masked; broaden the matrix by enemy group/location and rank/evolution before changing packages.

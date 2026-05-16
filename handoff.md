# Handoff

This is an evidence-indexed brief for the LE1 Power and Talent Overhaul (PTO)
Combat Drone investigation. Treat any uncited statement as suspect. If a future
agent adds a claim, attach a source artifact or label it as an inference or
hypothesis.

Repo rule from `AGENTS.md`: treat the game install, ME3Tweaks-managed folders,
downloaded mods, and logs as read-only evidence unless the user explicitly
approves a specific mutation.

## Evidence Key

- **E1**: `tests/combat-drone-repro/combat-drone-repro-result.md`
  - User-recorded repro setup and stable timeout/enemy-kill result.
- **E2**: `notes/combat-drone-runtime-repro-analysis-2026-05-16.md`
  - Read-only analysis of the ME3Tweaks diagnostic URL and expanded local ASI
    logs, including Function Logger call order.
- **E3**: `notes/combat-drone-static-followup-2026-05-16.md`
  - Read-only package and active `Engine.pcc` 2DA inspection with commands and
    findings.
- **E4**: `notes/investigation-2026-05-15.md`
  - Installed PTO state, ME3Tweaks provenance, mount evidence, and basegame merge
    evidence.
- **E5**: `notes/combat-drone-isolation-2026-05-15.md`
  - Original symptom summary, pre-diagnostic active ASIs, lab constraints, and
    isolation plan.
- **E6**: `notes/combat-drone-static-package-findings-2026-05-16.md`
  - Earlier read-only package pass that identified the first death/cleanup
    ordering hypothesis.
- **E7**: `tests/combat-drone-asi-isolation/combat-drone-asi-isolation-result.md`
  - User-recorded ASI isolation result: Debug-only stable; no Debug/Function
    hung on the second enemy-killed drone, with `MassEffect1.exe` still present
    in Task Manager. The same test folder now contains
    `post-hang-investigation-guide.md` as the practical follow-up runbook.
- **E8**: `notes/combat-drone-asi-isolation-log-check-2026-05-16.md`
  - Read-only inspection of the new ME3Tweaks diagnostic, local ASI logs, Event
    Viewer, WER, and local crash dump locations after the ASI-isolation hang.
- **E9**: `notes/combat-drone-platform-hang-evidence-2026-05-16.md`
  - Read-only inspection of Steam overlay/process logs, EA App / EASteamProxy
    logs, temp files, and Windows process evidence channels after the
    ASI-isolation hang.
- **E10**: `notes/combat-drone-function-logger-save20-2026-05-16.md`
  - Read-only inspection of the user's Save 20 Function-Logger-only run around
    `14:32` local: multiple enemy-death drone cleanup paths completed without
    the earlier no-frame hang, while Windows recorded an exit-time
    `LE1FunctionLogger-v4.asi` APPCRASH.

## Problem

Fact: the reported symptom is that PTO's LE1 Combat Drone can freeze or crash
the game when enemies kill the drone in combat, while timeout despawn is the
negative control. Evidence: E5 "Symptom".

Fact: the earlier instrumented runtime test did **not** crash. Timeout was
stable, an enemy-kill run was stable, and recast-before-timeout was impossible
because cooldown exceeded drone duration. Evidence: E1 "Run 1", "Run 2", "Run
3"; E2 "Repro Result".

Fact: that stable run differed from the original crash reports because
diagnostic ASIs were active, including Debug Logger and Function Logger.
Evidence: E1 note after Run 2; E2 "Active ASIs In This Run".

Fact: the newer ASI-isolation test hung when both Function Logger and Debug
Logger were disabled. Function-disabled/Debug-enabled runs were stable; with
both Function Logger and Debug Logger disabled, timeout and the first enemy kill
were stable, then the second enemy-killed drone hung the game. `MassEffect1.exe`
remained visible in Task Manager after the hang. Evidence: E7.

Fact: the post-hang diagnostic and local ASI folder showed only AutoTOC,
Autoload Enabler, Console Extension, and Texture Override active. Debug Logger
and Function Logger were absent for the hung run. Evidence: E8.

Fact: no post-`00:53:06` `MassEffect1.exe` WER crash event or local crash dump
was found for the reported `~01:30` to `~01:35` hang window. Local ASI logs for
the no-Debug/no-Function run stop at startup/mount/texture activity around
`01:28`, and no hidden Combat Drone script log was found. Evidence: E8.

Fact: Steam and EA platform logs did preserve hang-window evidence that
ME3Tweaks did not collect. Steam overlay connected to `MassEffect1.exe` PID
`16576` for the `01:27:41` run, then started warning at `01:30:55` local that
the game had not rendered a frame from the overlay in over 10 seconds. That
implies a render/present stall no later than about `01:30:45`. Steam/EA detached
or stopped tracking the run at `01:33:42` to `01:33:45`. Evidence: E9.

Fact: the newer Save 20 Function-Logger-only run did not reproduce the no-frame
hang. `LE1FunctionLogger-v4.asi` was active, `LE1DebugLogger-v8.asi` was absent,
Function Logger recorded at least five full enemy-death drone paths reaching
`OnDurationEnded` and later `Destroyed`, and Steam overlay did not record the
repeated no-frame warnings seen in the no-Debug/no-Function hang. Evidence: E10.

Fact: that same Save 20 run still produced a Windows `APPCRASH` at process exit
with fault module `LE1FunctionLogger-v4.asi`, exception `0xc0000005`, and local
dump `C:\Users\abhmu\AppData\Local\CrashDumps\MassEffect1.exe.5200.dmp`.
Evidence: E10.

Inference: the best current problem statement is no longer "enemy-killed drones
never reach cleanup." It is "enemy-killed cleanup may run too late relative to
base pawn/squad death handling, or diagnostic ASIs may have changed timing."
Evidence for the correction: E2 "Enemy-Killed Drones" and "Hypothesis Update";
E3 "Static Answers"; E7/E8; E10. This is still an inference because the hung run
has no script-level trace.

## Plain Terms For User-Facing Explanations

These definitions come from E2/E3/E6.

- `.pcc package`: a game data/script package.
- `2DA`: a spreadsheet-like gameplay tuning table.
- `ASI`: a native plugin loaded into the game process.
- `custom DLC`: a mod folder mounted by the game as downloadable content.
- `startup package`: a script package loaded during startup.
- `merge mod` / `ConfigDelta`: ME3Tweaks mechanisms that patch or merge data
  into the active game install.

## What We Know

### Installed And Runtime State

| Fact | Evidence |
| --- | --- |
| Repo-local game install reference is `D:\games\steamapps\common\Mass Effect Legendary Edition`. | `README.md`; E4 "Installed PTO State"; E5 "Local Evidence". |
| Active PTO DLC folder is under `Game\ME1\BioGame\DLC\DLC_MOD_PowerAndTalentOverhaul`. | E4 "Installed PTO State"; E5 "Local Evidence". |
| Installed PTO metadata identifies `LE1 Power and Talent Overhaul`, version `1.5`, requiring `DLC_MOD_HUDEnhance`. | E4 "Installed PTO State"; E2 "Load State". |
| Installed PTO DLC payload matched the ME3Tweaks-managed source payload when inspected. | E4 "Installed PTO State". |
| `AutoLoad.ini` mount is `10501`, and runtime logs show PTO mounted and `Startup_MOD_PowerAndTalentOverhaul` loaded. | E2 "Load State"; E4 "Runtime Loader Evidence". |
| Active `Engine.pcc` includes PTO merge artifacts such as `PTOFramework.m3m` and `DLC_MOD_PowerAndTalentOverhaul-2DAMerge.m3da`. | E2 "Load State"; E4 "Basegame Merge Evidence". |
| Before diagnostic ASIs, active LE1 ASIs were `AutoTOCLE-v2.asi`, `LE1AutoloadEnabler-v12.asi`, and `LE1TextureOverride-v3.asi`. | E5 "Local Evidence". |
| In the latest stable repro, active ASIs were `AutoTOCLE-v2.asi`, `LE1AutoloadEnabler-v12.asi`, `LE1ConsoleExtension-v3.asi`, `LE1DebugLogger-v8.asi`, `LE1FunctionLogger-v4.asi`, and `LE1TextureOverride-v3.asi`. | E2 "Active ASIs In This Run". |
| In the newer hanging no-diagnostic run, active ASIs were only `AutoTOCLE-v2.asi`, `LE1AutoloadEnabler-v12.asi`, `LE1ConsoleExtension-v3.asi`, and `LE1TextureOverride-v3.asi`. | E8 "Uploaded Diagnostic Findings". |
| The no-diagnostic hang did not produce a newer `MassEffect1.exe` Application Error/WER event or local dump in the checked locations; the process remained in Task Manager. | E7; E8 "Local Log And Crash Artifact Check". |
| Steam overlay logs captured the no-diagnostic hang as a no-frame condition starting by about `01:30:45` local, followed by overlay/process detachment around `01:33:42` to `01:33:45`. | E9 "Key Finding"; E9 "Process And Launcher Timeline". |
| The no-diagnostic run's process identity was `MassEffect1.exe` PID `16576`, launched from the ME launcher at `01:27:41`. | E9 "Process And Launcher Timeline". |
| The Save 20 Function-Logger-only run loaded `AutoTOCLE-v2.asi`, `LE1AutoloadEnabler-v12.asi`, `LE1ConsoleExtension-v3.asi`, `LE1FunctionLogger-v4.asi`, and `LE1TextureOverride-v3.asi`; Debug Logger was absent. | E10 "ASI And Process Timeline". |
| Steam overlay for the Save 20 Function-Logger-only run did not record the repeated no-frame warnings seen in the no-Debug/no-Function hang. | E10 "ASI And Process Timeline". |
| A clean lab install is not currently ready because prior notes observed only about 6.5 GiB free on C: and 9.7 GiB free on D:, while a clean LE install needs roughly 110 GiB plus working room. | E5 "Lab Setup Readiness". |

### Static Package Facts

| Fact | Evidence |
| --- | --- |
| PTO customizes `SFXPawn_CombatDrone.Tick`, `OnSpawn`, `OnDurationEnded`, and `SetDroneColor`. | E3 "Findings". |
| No custom `SFXPawn_CombatDrone.Died` or `SFXPawn_CombatDrone.Destroyed` export was found in the inspected PTO startup package. | E3 "Findings". |
| `BioAI_CombatDrone.OnDeath` is a 14-byte superclass-call-style function referencing `SFXGame.BioAiController.OnDeath` and `oKiller`. | E3 "Findings"; E6 "Findings". |
| `BioCombatDroneScript.SpawnDrone` references player squad state, `SFXPawn_CombatDrone`, `BioAiController`, `m_oSquadInterface`, and `GetSquad`; embedded comments indicate it adds the drone to the squad. | E3 "Findings". |
| The active `BIOG_Combat_Drone_C.Combat_Drone` template contains `m_eDefaultClassification = BPC_Party`, `AIController = SFXGameContent_Powers.BioAI_CombatDrone`, `m_bCombatTargetable = True`, and references `SFXPawn_CombatDrone`. | E3 "Findings"; E6 "Findings". |
| `OnDurationEnded` checks `Engine.Actor.bDeleteMe` before squad removal, references `BioBaseSquad.RemoveMember` before the explosion branch, and references `SetCurrentPower` / `AcquireActive` only in the explosion branch. | E3 "Findings". |
| Active 2DA rows confirm `Combat_Drone` uses `BioCombatDroneScript`; attack, rocket, and explosion are separate entries; duration scales from 18 to 30 seconds; the explosion setup has configured damage/EMP/radius and `m_SuicideThreshold = 1.01`. | E3 "Findings". |
| The exact readable UnrealScript has not yet been decompiled in Legendary Explorer GUI. | E6 "Not Proven Yet". |

### Latest Runtime Facts

| Fact | Evidence |
| --- | --- |
| Instrumented stable setup: `Save 18 - Therum Ruins`, Therum, Vanguard, Tali/Wrex, Rocket Drone, Geth, Insanity. | E1 "Before you Start"; E2 "Repro Result". |
| Function Logger confirms six combat drone instances in the stable run. | E2 "Runtime Call-Order Summary". |
| Timeout drone path: added/joined squad, `OnSpawn`, later `SFXPawn_CombatDrone.OnDurationEnded`, then `BioPawn.Destroyed`; no `ReactToDeath` or `BioAI_CombatDrone.OnDeath` logged for Drone 0. | E2 "Drone 0 - Timeout Control". |
| Enemy-killed drones took damage, entered `BioPawnBehavior.ReactToDeath`, entered `BioAI_CombatDrone.OnDeath`, and only afterward reached `SFXPawn_CombatDrone.OnDurationEnded`, usually about 0.024-0.034 seconds later. | E2 "Enemy-Killed Drones". |
| Drone 1 local sequence was `TakeDamage` -> `GenerateTakeDamageEvent` -> `ReactToDeath` -> `BioBaseSquad.GenerateDeathEvent` -> `BioAI_CombatDrone.OnDeath` -> `BioAiController.OnDeath` -> `BioSquadPlayer.OnDeath` -> later `Tick` -> `OnDurationEnded` -> `BioPlayerSquad.MemberRemoved` -> later destroyed/pawn-died cleanup. | E2 "Enemy-Killed Drones". |
| In this stable run, enemy-killed cleanup was tick-driven and late relative to first death/squad notifications. | E2 "Enemy-Killed Drones"; this is the note's own conclusion from the listed call order. |
| Function Logger installed hooks for `UObject::ProcessEvent` and `UObject::ProcessInternal`. | E2 "Active ASIs In This Run". |
| Event Viewer in the uploaded diagnostic recorded a `2026-05-16 00:53:06` `APPCRASH` with fault module `LE1FunctionLogger-v4.asi`; E2 interprets it as likely exit/detach rather than the original drone-death freeze. | E2 "Active ASIs In This Run". |
| The later ASI-isolation hang left no corresponding Function Logger or Debug Logger trace because neither ASI was active. Remaining logs only covered startup/mount/texture activity. | E7; E8 "Interpretation". |
| For the no-Debug/no-Function hang, Steam's previous overlay log is a useful control: the preceding `01:22` run ended with `Game Exit Event signaled` and no repeated no-frame warnings. | E9 "Key Finding". |
| Steam/EA exit code `0` should not be treated as proof of a clean game shutdown, because the earlier Function Logger WER crash also appeared as exit code `0` in Steam's process log. | E9 "Process And Launcher Timeline". |
| The Save 20 Function-Logger-only run recorded at least five complete enemy-death Combat Drone cleanup paths: each entered `ReactToDeath` / `BioAI_CombatDrone.OnDeath`, then reached `SFXPawn_CombatDrone.OnDurationEnded` about `0.015` to `0.018` seconds later, then reached `BioPawn.Destroyed`. | E10 "Function Logger Summary". |
| The Save 20 Function-Logger-only run also recorded two damaged drones that timed out/cleaned up without `ReactToDeath`, and one late spawned drone that had not cleaned up before exit. | E10 "Function Logger Summary". |
| No `SetCurrentPower`, `AcquireActive`, `BioTeslaBurstSuicide`, or `Combat_Drone_Explode` calls were found in the Save 20 Function Logger search. | E10 "Function Logger Summary". |
| Windows recorded a `14:33:53` `APPCRASH` with fault module `LE1FunctionLogger-v4.asi` after the Save 20 run, plus a local dump at `C:\Users\abhmu\AppData\Local\CrashDumps\MassEffect1.exe.5200.dmp`. This looks like another Function Logger exit/detach fault, not a gameplay drone-death crash. | E10 "Exit-Time Function Logger Crash". |

### Noise And Non-Primary Findings

| Finding | Evidence | Current weight |
| --- | --- | --- |
| No PTO package-load failure, import failure, or drone-specific fatal error was found in Debug Logger. | E2 "Debug Logger Findings". | Useful negative evidence, not proof of no bug. |
| Nine `SFXPawn_CombatDrone_0.SpawnModules out of bounds (10/6)` errors occurred during timeout cleanup. | E2 "Debug Logger Findings". | Real PTO script noise, but timeout remained stable and errors appeared only for Drone 0 in that run. |
| About 131,158 HUD/PTO `ModHandler_HUD_Enhanced.GetPawnAndPowerInt` bounds errors were recorded. | E2 "Debug Logger Findings". | Persistent HUD/hotkey noise; not tightly tied to drone death timestamps in E2. |
| Searches did not find `SetCurrentPower`, `AcquireActive`, `BioTeslaBurstSuicide`, or `Combat_Drone_Explode` during inspected drone deaths. | E2 "Explosion Branch Check". | Lowers priority of the explosion-branch hypothesis for this run. |

## Current Hypotheses

| Hypothesis | Evidence for | Evidence against or missing | Next discriminator |
| --- | --- | --- | --- |
| **Late cleanup / squad death ordering race.** Enemy-killed drones begin base pawn/squad death handling while still squad-associated, and PTO cleanup runs shortly afterward. | E2 call order shows death/squad notifications before `OnDurationEnded`; E3 shows no custom early `Died`/`Destroyed` cleanup and shows squad removal inside `OnDurationEnded`; E7 shows the no-diagnostic path can hang on repeated enemy kills. | The instrumented run was stable, so the sequence can survive. No hang dump currently captures the failing moment. | Reproduce without invasive diagnostics; if a lab exists, test cleanup before `Super.Died(...)`. |
| **Diagnostic ASIs masked or changed the bug.** Debug Logger and/or Function Logger may have altered timing enough to hide a race. | E1 records diagnostic ASIs as the major difference; E2 and E10 show Function Logger active, hooking `ProcessEvent`/`ProcessInternal`; E7 shows Debug-only stable but no Debug/Function hung on the second enemy kill; E10 shows Function-only stable through multiple enemy-death cleanup paths. | Still no direct proof that Debug Logger or Function Logger caused stability rather than the hang being intermittent. The `00:53:06` and `14:33:53` Function Logger APPCRASH events look like exit/detach behavior rather than the original drone-death hang. | Repeat Debug-only, Function-only, and no-Debug/no-Function runs with exact wall-clock times and kill counts; if a no-diagnostic hang occurs, capture a live dump before killing `MassEffect1.exe`. |
| **Conditional trigger not covered by the Therum run.** The crash may require a different enemy, map, drone rank/evolution, squad state, repeated death pattern, or recast timing. | E5 records the original symptom; E1/E2 record one stable setup. One stable setup does not cover the full matrix. | No specific alternate condition has been isolated. | If no-diagnostic Therum remains stable, vary one factor at a time and record outcomes. |
| **`bDeleteMe` or destruction-state race.** Cleanup could be skipped if destruction advances before the tick-driven `OnDurationEnded` path. | E3 shows `OnDurationEnded` checks `bDeleteMe` before squad removal. | E2 shows cleanup did run before `BioPawn.Destroyed` in the stable run, so this was not observed. | Only pursue if a failing trace shows `OnDurationEnded` missing or skipped after death starts. |
| **Explosion branch crash.** Cleanup may crash when the optional explosion power path runs. | E3 shows the branch exists and references `SetCurrentPower` / `AcquireActive`. | E2 found no runtime evidence of `SetCurrentPower`, `AcquireActive`, `BioTeslaBurstSuicide`, or `Combat_Drone_Explode` during inspected deaths. | Keep low priority unless a repro enters the explosion path or a rank/evolution test implicates it. |
| **HUD or `SetDroneColor` bounds errors cause this crash.** | E2 records large HUD bounds noise and nine `SpawnModules` errors. | E2 says these were not tightly tied to enemy-kill death, and timeout remained stable despite `SpawnModules` errors. | Do not lead with this unless timestamps line up with a crash in a new run. |

Stale claim to avoid: "enemy-killed drones never reach `OnDurationEnded`." E2
falsifies that for the latest instrumented stable run. The evidence-backed
version is: in that run, enemy-killed drones reached `OnDurationEnded` only
after base death/squad handling had already started.

## Next Experiments

### Current User Plan

As of 2026-05-16, the user plans to keep `LE1FunctionLogger-v4.asi` enabled
and continue normal play rather than running more controlled isolation tests
immediately.

Interpretation rules for this path:

- If a combat-drone crash or hang occurs while Function Logger is active, inspect
  the current ASI logs first, especially `FunctionLogger.log`, before relaunching
  or overwriting logs.
- If the game hangs while `MassEffect1.exe` remains alive, a live dump before
  killing the process is still the highest-value artifact.
- If normal play remains stable with Function Logger active, treat that as a
  practical workaround and stronger evidence for diagnostic timing masking, not
  as proof that PTO's package/script behavior is fixed.
- Treat exit-time `LE1FunctionLogger-v4.asi` `APPCRASH` events as known logger
  detach noise unless they occur during active gameplay or line up with a new
  player-visible failure.
- Watch log size: E10's `FunctionLogger.log` reached about `4.3 GB` in one
  short session. Do not commit raw Function Logger output or dumps.
- User asked whether periodic clearing plus relevant-information extraction is
  possible. No watcher/extractor has been implemented yet. If this becomes
  useful, prefer a read-only offset-tracking extractor that copies filtered
  Combat Drone/death-path lines into a small sanitized summary while leaving
  `FunctionLogger.log` intact during gameplay.
- Do not truncate or rotate `FunctionLogger.log` while the game is running
  unless the user explicitly accepts the evidence-loss risk. Clear or rotate the
  raw log only after the game exits cleanly and any crash/hang tail has been
  inspected or preserved.

### Active Game Stack

The first ASI isolation pass has been performed. Further ASI changes or dump
capture setup still mutate the active game stack, so get explicit approval and
record affected files/state first. This safety requirement comes from
`AGENTS.md`; the ASI-isolation evidence comes from E7/E8.

1. Repeat the no-Debug/no-Function setup from E7 and, if it hangs, capture a
   live dump before killing `MassEffect1.exe`.
   - Evidence basis: E7 says the process remains alive; E8 found no WER dump;
     E9 narrows the hang onset and process end but still lacks a stack.
   - Candidate action: Task Manager `Create dump file` on `MassEffect1.exe`, or
     an approved dump tool.
   - Affected state: generated `.dmp` file, likely large/private. Do not commit
     generated dumps or raw logs.
   - Keep LE1 Autoload support enabled; E2/E4 show Autoload is involved in
     mounting PTO.
   - Use `tests/combat-drone-asi-isolation/post-hang-investigation-guide.md`
     for the detailed repeat-run and evidence-capture procedure.
2. Repeat Debug-Logger-only for a larger number of drone deaths.
   - Evidence basis: E7 says Function-disabled/Debug-enabled did not crash,
     while no-Debug/no-Function hung on the second kill.
   - Affected state: files under
     `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\ASI`
     and generated logs under `...\Binaries\Win64\Logs`.
3. Preserve Steam overlay/process snippets after the next run.
   - Evidence basis: E9 shows Steam overlay can identify the render-stall onset
     even when ME3Tweaks and WER do not collect a crash.
   - Affected state: read-only collection of small sanitized log snippets.
4. If no-Debug/no-Function remains reproducible and Debug-only remains stable,
   move the fix test to a lab target rather than patching the active play
   install.

### Lab-Only Fix Candidates

These are hypotheses, not validated fixes. Do not apply them directly to the
active play install.

1. First candidate: add or patch `SFXPawn_CombatDrone.Died` so drone cleanup
   runs before `Super.Died(...)`.
   - Evidence basis: E2 shows enemy-kill cleanup currently happens after
     death/squad notifications; E3 shows no custom `Died` export and shows
     `OnDurationEnded` removes the drone from the squad before optional
     explosion work.
   - Intended test: determine whether early cleanup removes the failure window.
2. If that fails, test an AI-controller-level `BioAI_CombatDrone.OnDeath`
   variant.
   - Evidence basis: E3/E6 show current `BioAI_CombatDrone.OnDeath` delegates
     directly to base controller death handling.
3. If both fail, isolate squad membership/classification.
   - Evidence basis: E3 shows the drone template is party-classified,
     targetable, and uses the combat drone AI controller.
4. Do not prioritize explosion/rank changes unless new evidence contradicts E2's
   "Explosion Branch Check".

### Read-Only Follow-Up

- Use `scripts/pcc_readonly_inspect.py` for package/2DA inspection. Evidence:
  E3/E6 list the tool and commands used.
- Legendary Explorer GUI decompilation remains useful because E6 says readable
  UnrealScript source has not yet been decompiled. Verify the executable path
  before relying on it; E5 reported it was not found in the checked paths at
  that time.
- If reading the ME3Tweaks log viewer again, expand all ASI logs and summarize
  findings into a sanitized `notes/` file. Evidence: E2's inputs and analysis
  depend on expanded ASI logs, while repo policy forbids committing raw private
  logs.

## Do Not Do

- Do not edit active game packages, PTO installed files, or ME3Tweaks-managed
  source without explicit approval. Source: `AGENTS.md`.
- Do not treat the downloaded PTO archive as the active installed state. Source:
  E4 installed-state/provenance findings.
- Do not commit raw logs, downloaded mod archives, extracted assets, or generated
  backups. Source: `AGENTS.md`.
- Do not disable, install, or remove ASIs without first recording the affected
  state and getting approval. Source: `AGENTS.md`; E2 explains why ASIs matter
  here.
- Do not revive the stale conclusion that enemy-killed drones never reach
  `OnDurationEnded`. Source: E2.

## Evidence-Backed Paths

| Path or location | Evidence |
| --- | --- |
| `D:\games\steamapps\common\Mass Effect Legendary Edition` | `README.md`; E4; E5. |
| `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\BioGame\DLC\DLC_MOD_PowerAndTalentOverhaul` | E4; E5. |
| `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\Logs` | E2; E4. |
| `D:\Modding\mele-modding\me3-tweaks-mod-manager\LE1\LE1 Power and Talent Overhaul` | E4; E5. |
| `scripts/pcc_readonly_inspect.py` | E3; E6. |

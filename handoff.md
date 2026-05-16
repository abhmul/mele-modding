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

## Problem

Fact: the reported symptom is that PTO's LE1 Combat Drone can freeze or crash
the game when enemies kill the drone in combat, while timeout despawn is the
negative control. Evidence: E5 "Symptom".

Fact: the latest recorded test did **not** crash. Timeout was stable, an
enemy-kill run was stable, and recast-before-timeout was impossible because
cooldown exceeded drone duration. Evidence: E1 "Run 1", "Run 2", "Run 3"; E2
"Repro Result".

Fact: the latest stable run differed from the original crash reports because
diagnostic ASIs were active, including Debug Logger and Function Logger.
Evidence: E1 note after Run 2; E2 "Active ASIs In This Run".

Inference: the best current problem statement is no longer "enemy-killed drones
never reach cleanup." It is "enemy-killed cleanup may run too late relative to
base pawn/squad death handling, or diagnostic ASIs may have changed timing."
Evidence for the correction: E2 "Enemy-Killed Drones" and "Hypothesis Update";
E3 "Static Answers". This is still an inference because the latest run was
stable.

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
| Latest recorded setup: `Save 18 - Therum Ruins`, Therum, Vanguard, Tali/Wrex, Rocket Drone, Geth, Insanity. | E1 "Before you Start"; E2 "Repro Result". |
| Function Logger confirms six combat drone instances in the stable run. | E2 "Runtime Call-Order Summary". |
| Timeout drone path: added/joined squad, `OnSpawn`, later `SFXPawn_CombatDrone.OnDurationEnded`, then `BioPawn.Destroyed`; no `ReactToDeath` or `BioAI_CombatDrone.OnDeath` logged for Drone 0. | E2 "Drone 0 - Timeout Control". |
| Enemy-killed drones took damage, entered `BioPawnBehavior.ReactToDeath`, entered `BioAI_CombatDrone.OnDeath`, and only afterward reached `SFXPawn_CombatDrone.OnDurationEnded`, usually about 0.024-0.034 seconds later. | E2 "Enemy-Killed Drones". |
| Drone 1 local sequence was `TakeDamage` -> `GenerateTakeDamageEvent` -> `ReactToDeath` -> `BioBaseSquad.GenerateDeathEvent` -> `BioAI_CombatDrone.OnDeath` -> `BioAiController.OnDeath` -> `BioSquadPlayer.OnDeath` -> later `Tick` -> `OnDurationEnded` -> `BioPlayerSquad.MemberRemoved` -> later destroyed/pawn-died cleanup. | E2 "Enemy-Killed Drones". |
| In this stable run, enemy-killed cleanup was tick-driven and late relative to first death/squad notifications. | E2 "Enemy-Killed Drones"; this is the note's own conclusion from the listed call order. |
| Function Logger installed hooks for `UObject::ProcessEvent` and `UObject::ProcessInternal`. | E2 "Active ASIs In This Run". |
| Event Viewer in the uploaded diagnostic recorded a `2026-05-16 00:53:06` `APPCRASH` with fault module `LE1FunctionLogger-v4.asi`; E2 interprets it as likely exit/detach rather than the original drone-death freeze. | E2 "Active ASIs In This Run". |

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
| **Late cleanup / squad death ordering race.** Enemy-killed drones begin base pawn/squad death handling while still squad-associated, and PTO cleanup runs shortly afterward. | E2 call order shows death/squad notifications before `OnDurationEnded`; E3 shows no custom early `Died`/`Destroyed` cleanup and shows squad removal inside `OnDurationEnded`. | The latest run was stable, so the sequence can survive. No crash trace currently captures the failing moment. | Reproduce without invasive diagnostics; if a lab exists, test cleanup before `Super.Died(...)`. |
| **Diagnostic ASIs masked or changed the bug.** Function Logger or Debug Logger may have altered timing enough to hide a race. | E1 records diagnostic ASIs as the major difference; E2 shows Function Logger active, hooking `ProcessEvent`/`ProcessInternal`, and an Event Viewer crash in `LE1FunctionLogger-v4.asi` at exit. | No direct proof that ASIs prevented the crash. The Event Viewer crash may be unrelated exit/detach behavior. | With approval, disable diagnostic ASIs and rerun the exact E1 setup several times. |
| **Conditional trigger not covered by the Therum run.** The crash may require a different enemy, map, drone rank/evolution, squad state, repeated death pattern, or recast timing. | E5 records the original symptom; E1/E2 record one stable setup. One stable setup does not cover the full matrix. | No specific alternate condition has been isolated. | If no-diagnostic Therum remains stable, vary one factor at a time and record outcomes. |
| **`bDeleteMe` or destruction-state race.** Cleanup could be skipped if destruction advances before the tick-driven `OnDurationEnded` path. | E3 shows `OnDurationEnded` checks `bDeleteMe` before squad removal. | E2 shows cleanup did run before `BioPawn.Destroyed` in the stable run, so this was not observed. | Only pursue if a failing trace shows `OnDurationEnded` missing or skipped after death starts. |
| **Explosion branch crash.** Cleanup may crash when the optional explosion power path runs. | E3 shows the branch exists and references `SetCurrentPower` / `AcquireActive`. | E2 found no runtime evidence of `SetCurrentPower`, `AcquireActive`, `BioTeslaBurstSuicide`, or `Combat_Drone_Explode` during inspected deaths. | Keep low priority unless a repro enters the explosion path or a rank/evolution test implicates it. |
| **HUD or `SetDroneColor` bounds errors cause this crash.** | E2 records large HUD bounds noise and nine `SpawnModules` errors. | E2 says these were not tightly tied to enemy-kill death, and timeout remained stable despite `SpawnModules` errors. | Do not lead with this unless timestamps line up with a crash in a new run. |

Stale claim to avoid: "enemy-killed drones never reach `OnDurationEnded`." E2
falsifies that for the latest instrumented stable run. The evidence-backed
version is: in that run, enemy-killed drones reached `OnDurationEnded` only
after base death/squad handling had already started.

## Next Experiments

### Active Game Stack

These mutate the active game stack by enabling/disabling ASIs. Do them only with
explicit user approval, and record the affected files/state first. This safety
requirement comes from `AGENTS.md`; the specific ASI-disabling rationale comes
from E1/E2.

1. Isolate the diagnostic ASI difference.
   - Evidence basis: E1 says diagnostic ASIs were the major difference from
     crashing reports; E2 lists the active ASIs and Function Logger hooks.
   - Proposed mutation if approved: temporarily disable
     `LE1FunctionLogger-v4.asi`; consider also disabling
     `LE1DebugLogger-v8.asi` for the cleanest first repro attempt.
   - Affected state per E2: files under
     `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\ASI`
     and generated logs under `...\Binaries\Win64\Logs`.
   - Do not disable LE1 Autoload support without verifying impact; E2/E4 show
     Autoload is involved in mounting PTO.
2. Rerun the exact E1 setup several times:
   `Save 18 - Therum Ruins`, Therum, Vanguard, Tali/Wrex, Rocket Drone, Geth,
   Insanity.
3. If the crash returns without Function Logger, capture the exact setup and
   consider one short Debug Logger-only confirmation run before reintroducing
   Function Logger.
4. If the no-diagnostic run remains stable, broaden one variable at a time:
   enemy group, map/location, drone rank/evolution, squad composition, repeated
   drone deaths, and recast timing.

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

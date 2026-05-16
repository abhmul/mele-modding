# Combat Drone ASI Isolation Guidance

This is the next recommended player-side test for the PTO Combat Drone
investigation.

This file predates the recorded no-Debug/no-Function hang. For the post-hang
evidence timeline, log locations, and next investigation procedure, use
`post-hang-investigation-guide.md`.

Goal: determine whether diagnostic ASIs, especially Function Logger, changed the
result of the latest stable enemy-kill test.

## Evidence Basis

- `tests/combat-drone-repro/combat-drone-repro-result.md` recorded a stable
  timeout run and a stable enemy-kill run on `Save 18 - Therum Ruins`.
- `notes/combat-drone-runtime-repro-analysis-2026-05-16.md` found that the
  stable run had diagnostic ASIs active, including `LE1DebugLogger-v8.asi` and
  `LE1FunctionLogger-v4.asi`.
- The same runtime note found that Function Logger hooks
  `UObject::ProcessEvent` and `UObject::ProcessInternal`, and that Event Viewer
  recorded an exit-time `APPCRASH` with fault module `LE1FunctionLogger-v4.asi`.
- The same runtime note also found that enemy-killed drones did reach
  `SFXPawn_CombatDrone.OnDurationEnded`, but only after death/squad handling had
  already started.

Hypothesis tested here: Function Logger, Debug Logger, or another diagnostic ASI
may be changing timing enough to mask the original enemy-killed drone
crash/freeze.

## Approval Gate

Do not start this test until the user has explicitly approved changing active
ASI state.

This test does not edit PTO packages, basegame `.pcc` packages, ME3Tweaks-managed
mod source, saves, or downloaded mod archives. It does temporarily change which
ASI plugins load into LE1.

## Plain Terms

- PTO: LE1 Power and Talent Overhaul.
- ASI: a plugin loaded into the game process.
- Function Logger: an ASI that records UnrealScript function calls. It is useful
  but invasive.
- Debug Logger: an ASI that records script/runtime errors.
- Support ASI: an ASI that helps the active mod stack load or work. For this
  test, do not disable LE1 Autoload support.
- Timeout: Combat Drone expires naturally when its duration ends.
- Enemy kill: enemies damage Combat Drone until its health reaches zero.

## What This Test May Change

Running the game can update:

- runtime logs
- autosaves or profile timestamps
- crash or dump files if the game creates them

Disabling/re-enabling ASIs can change:

- files or enabled-state records under
  `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\ASI`
- generated ASI logs under
  `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\Logs`

Do not delete ASI files. If manual file movement is used instead of a tool UI,
record the exact filenames and paths moved and move only the ASIs named in this
guide.

## Before Changing Anything

Record the starting state:

```text
Date/time:
Install target:
Game path:
Method used to view ASIs:

Starting active ASIs:
- AutoTOCLE-v2.asi:
- LE1AutoloadEnabler-v12.asi:
- LE1TextureOverride-v3.asi:
- LE1ConsoleExtension-v3.asi:
- LE1DebugLogger-v8.asi:
- LE1FunctionLogger-v4.asi:
- Other:
```

Record approval:

```text
Approved ASI change:
Approved by:
Approval date/time:
Rollback plan:
```

Use the same gameplay setup as the previous repro unless there is a clear reason
it is unavailable:

```text
Save name or timestamp: Save 18 - Therum Ruins
Location/map: Therum
Shepard class: Vanguard
Squadmates: Tali, Wrex
Combat Drone rank: Rocket Drone
Enemy type: Geth
Difficulty: Insanity
```

## Mutation 1: Disable Function Logger Only

Purpose: isolate the most invasive diagnostic ASI while keeping Debug Logger
available for ordinary script/runtime errors.

Change:

```text
Disable: LE1FunctionLogger-v4.asi
Keep enabled if currently enabled: LE1DebugLogger-v8.asi
Keep enabled: LE1AutoloadEnabler-v12.asi
Do not change package files or mod install order.
```

Record:

```text
Mutation 1 method:
Exact file/state changed:
Function Logger disabled? yes/no
Debug Logger still enabled? yes/no
Autoload support still enabled? yes/no
Anything else changed:
```

### Run 1A: Timeout Control

Purpose: prove the basic drone expiration path still works after the ASI change.

1. Load `Save 18 - Therum Ruins`.
2. Summon Combat Drone.
3. Keep it from being killed.
4. Wait for natural expiration.
5. Record the result.

```text
Run 1A timeout result:
Did the drone disappear normally?
Did the game freeze, crash, or stutter?
Approximate time until disappearance:
Anything unusual:
```

### Runs 1B-1D: Enemy-Kill Attempts

Purpose: check whether the original crash/freeze returns without Function
Logger.

Repeat up to three enemy-kill attempts, stopping early if the crash/freeze
returns twice.

For each attempt:

1. Reload the same save.
2. Enter the same combat area.
3. Summon Combat Drone close enough for enemies to target it.
4. Let enemies kill the drone.
5. Do not recast before it dies.
6. Record exactly what happens when the drone dies and in the next 60 seconds.

```text
Run 1B enemy-kill result:
Did the game freeze?
Did the game close to desktop?
Did audio continue?
Could you alt-tab?
Did Windows show an error?
Did it recover after 30 to 60 seconds?
How long after drone death did the problem start?
Anything unusual:

Run 1C enemy-kill result:

Run 1D enemy-kill result:
```

## Mutation 2: Disable Function Logger And Debug Logger

Only do this if Mutation 1 remains stable and the user approves this second ASI
change.

Purpose: test the lowest-diagnostic version of the same active stack while
leaving Autoload support intact.

Change:

```text
Disable: LE1FunctionLogger-v4.asi
Disable: LE1DebugLogger-v8.asi
Keep enabled: LE1AutoloadEnabler-v12.asi
Do not change package files or mod install order.
```

Record:

```text
Mutation 2 method:
Exact file/state changed:
Function Logger disabled? yes/no
Debug Logger disabled? yes/no
Autoload support still enabled? yes/no
Anything else changed:
```

Repeat the same control and enemy-kill attempts:

```text
Run 2A timeout result:

Run 2B enemy-kill result:

Run 2C enemy-kill result:

Run 2D enemy-kill result:
```

## Optional Mutation 3: Console Extension

Do not do this by default.

Only consider disabling `LE1ConsoleExtension-v3.asi` if Mutations 1 and 2 stay
stable and the next question is whether every non-support ASI should be removed
from the comparison. Record a separate approval and affected-state block first.

## Stop Conditions

Stop testing if:

- the enemy-kill crash/freeze happens twice under the same ASI state
- timeout begins crashing or failing after an ASI change
- Combat Drone no longer appears or PTO no longer loads
- you cannot confirm which ASIs are enabled
- the game reports file corruption or repeated hard crashes
- any step would require reinstalling mods, validating the game, editing
  packages, or changing mod order

## Rollback

After the test, restore the starting ASI state unless we explicitly decide to
leave diagnostics disabled.

Record rollback:

```text
Rollback performed? yes/no
Rollback method:
Final active ASIs:
Any files left disabled or moved:
```

## How To Interpret Results

- If the crash returns after disabling Function Logger, that supports the
  hypothesis that Function Logger was masking a timing/order-sensitive crash.
- If Mutation 1 is stable but Mutation 2 crashes, Debug Logger may also be
  changing timing or behavior.
- If both Mutation 1 and Mutation 2 remain stable after repeated enemy-kill
  attempts, ASI masking is less likely. The next test should broaden the
  gameplay matrix one variable at a time, such as enemy group, location, drone
  rank/evolution, squad composition, repeated drone deaths, or recast timing.
- If timeout fails after an ASI change, stop. That points to a broader active
  stack or ASI-state problem, not the original enemy-kill-only hypothesis.

## What To Send Back

Send back:

```text
Starting active ASIs:

Approval and mutation records:

Mutation 1 results:
- Run 1A:
- Run 1B:
- Run 1C:
- Run 1D:

Mutation 2 results, if done:
- Run 2A:
- Run 2B:
- Run 2C:
- Run 2D:

Rollback result:

Any logs, Event Viewer entries, or crash dialogs noticed:
```

Do not send raw private logs unless we ask for a specific sanitized excerpt.

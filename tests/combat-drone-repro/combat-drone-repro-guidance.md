# Combat Drone Repro Guidance

This is the current recommended player-side experiment for the PTO Combat Drone crash.

The goal is to confirm which gameplay path fails:

- Safe path: the drone expires normally after its timer runs out.
- Suspect path: enemies kill the drone in combat.

Do not reinstall mods, edit packages, change mod order, validate/repair the game, or install diagnostic ASIs for this test.

## Plain Terms

- PTO: LE1 Power and Talent Overhaul, the mod adding the Combat Drone behavior.
- Active stack: your current installed game and mod setup.
- ASI: a plugin loaded into the game. Debug Logger, Function Logger, and Script Debugger are ASIs. Installing one changes the active stack, so skip them for this test.
- Timeout: the drone disappearing naturally when its duration ends.
- Enemy kill: enemies damage the drone until its health reaches zero.

## What This Test May Change

Running the game can update normal runtime state:

- game logs
- autosaves or profile timestamps
- a crash or dump file if the game creates one

This test should not edit installed mod files, `.pcc` package files, ME3Tweaks-managed source folders, or the downloaded PTO archive.

## Before You Start

Use the same save and location for each run if possible.

Record this setup information:

```text
Save name or timestamp:
Location/map:
Shepard class:
Squadmates:
Combat Drone rank, if visible:
Enemy type:
Difficulty:
Any obvious nearby hazards or scripted events:
```

If Combat Drone rank is not easy to see, do not spend time trying to force it. Just note "unknown".

## Run 1: Timeout Control

Purpose: prove that the normal drone cleanup path is still stable.

1. Load the chosen save.
2. Enter the same combat area, or a safe area where you can summon the drone.
3. Summon Combat Drone.
4. Prevent enemies from killing it, or keep it away from enemies.
5. Wait until the drone disappears naturally.
6. Record the result.

Record:

```text
Run 1 timeout result:
Did the drone disappear normally?
Did the game freeze, crash, or stutter?
Approximate time until disappearance:
Anything unusual:
```

Expected result from current evidence: stable.

## Run 2: Enemy-Kill Repro

Purpose: confirm whether the crash is specifically tied to enemies killing the drone.

1. Reload the same save.
2. Enter the same combat area.
3. Summon Combat Drone close enough that enemies target it.
4. Let enemies kill the drone.
5. Do not recast before it dies.
6. When the drone dies, record exactly what happens.

Record:

```text
Run 2 enemy-kill result:
Did the game freeze?
Did the game close to desktop?
Did audio continue?
Could you alt-tab?
Did Windows show an error?
Did it recover after 30 to 60 seconds?
How long after drone death did the problem start?
Anything unusual:
```

This is the most important run.

## Run 3: Recast Existing Drone

Purpose: test PTO's own "remove old drone before spawning a new one" path.

1. Reload the same save.
2. Summon Combat Drone.
3. Keep the drone alive.
4. Cast Combat Drone again while the first drone is still alive.
5. Watch whether the old drone disappears cleanly.
6. Record the result.

Record:

```text
Run 3 recast result:
Did the old drone despawn cleanly?
Did the new drone spawn?
Did the game freeze or crash?
Anything unusual:
```

Expected result if the current hypothesis is right: stable.

## Run 4: Rank Variation

Purpose: check whether the crash depends on the drone's explosion behavior.

Only do this if changing rank is easy. Skip it if it requires respec work, save editing, or a long detour.

1. Test a low or non-exploding Combat Drone rank if available.
2. Test your current or higher Combat Drone rank.
3. For each rank, repeat the enemy-kill test.

Record:

```text
Run 4 rank result:
Low-rank result:
High-rank result:
Did only one rank crash?
Was the drone explosion visible before the crash?
Anything unusual:
```

If all ranks crash, the likely culprit remains basic pawn/squad death handling.

If only exploding ranks crash, the explosion branch becomes the next priority.

## Stop Conditions

Stop testing if:

- the same enemy-kill crash happens twice
- the save starts behaving strangely outside this test
- Windows reports file corruption or repeated hard crashes
- you are unsure whether a step will modify mods or game files

Do not install Debug Logger, Function Logger, or Script Debugger unless we decide on that as a separate approved step.

## What To Send Back

Send back the setup block and the run result blocks.

The shortest useful report looks like this:

```text
Setup:
Save:
Location:
Class:
Squad:
Drone rank:
Enemy:

Run 1 timeout:

Run 2 enemy kill:

Run 3 recast:

Run 4 rank variation, if done:
```

## How The Result Will Be Used

The current static evidence suggests:

- Timeout and recast are likely safe because they use PTO's cleanup/despawn path.
- Enemy kill is likely unsafe because the drone dies like a party-style pawn before that cleanup runs.

If your results match that pattern, the first lab-only fix to test is a pawn-level death hook:

```text
SFXPawn_CombatDrone.Died calls OnDurationEnded(true) before Super.Died(...)
```

That fix should not be attempted on the active play install. It belongs in a lab/dev copy.

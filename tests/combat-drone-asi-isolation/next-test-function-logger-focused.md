# Next Test: Function Logger Focused Repro

Purpose: try to get one failing Combat Drone run with the highest-value logger
active.

Use **Function Logger** because it records UnrealScript call order around drone
death. Keep **Debug Logger disabled** for this pass because the Debug-only run
was stable, and Debug Logger mostly produced error/noise logs rather than the
death call sequence.

## ASI State

Target state:

```text
Enable:  LE1FunctionLogger-v4.asi
Disable: LE1DebugLogger-v8.asi
Keep:    LE1AutoloadEnabler-v12.asi
Keep:    AutoTOCLE-v2.asi
Keep:    LE1ConsoleExtension-v3.asi
Keep:    LE1TextureOverride-v3.asi
```

Do not change PTO install state, mod order, packages, saves, TOCs, or configs.

## Setup

Use the same repro setup as the ASI isolation result:

```text
Save name or timestamp: Save 17 - Therum Ruins
Location/map: Therum
Shepard class: Vanguard
Squadmates: Tali, Wrex
Combat Drone rank: Rocket Drone
Enemy type: Geth
Difficulty: Insanity
```

Before launching, record only this:

```text
Date/time:
Function Logger enabled? yes/no
Debug Logger disabled? yes/no
Anything else changed:
```

## Run Plan

Do up to **10 enemy-killed drone attempts**, stopping immediately if the game
hangs or crashes.

For each attempt:

1. Load the same save.
2. Enter the same fight.
3. Cast Combat Drone where enemies will target it.
4. Let enemies kill it.
5. Do not recast before that drone dies.
6. Wait about 20 seconds after death if the game stays responsive.
7. Record the outcome.

Skip timeout controls unless the drone appears broken or PTO does not load.

## If It Hangs

Leave `MassEffect1.exe` running long enough for logs to flush if possible.

If keyboard access allows it, capture a live dump before killing the process.
If that is too much friction during the hang, skip the dump and preserve the
Function Logger output first.

After ending the process, record:

```text
Hang attempt number:
Approximate local hang time:
Did MassEffect1.exe remain in Task Manager?
Was a dump captured? yes/no
Dump path if captured:
```

## What To Preserve

High-value files after the run:

```text
D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\Logs\FunctionLogger.log
D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\Logs\bink2w64_proxy.log
C:\Program Files (x86)\Steam\logs\gameoverlay_ui.txt
C:\Program Files (x86)\Steam\logs\gameprocess_log.txt
```

Do not commit raw logs or dumps. Record sanitized excerpts/timestamps in a
result file in this folder.

## Result Template

Create or update a result file with:

```text
Date/time:
ASI state:

Attempt 1:
Attempt 2:
Attempt 3:
Attempt 4:
Attempt 5:
Attempt 6:
Attempt 7:
Attempt 8:
Attempt 9:
Attempt 10:

If hang/crash:
FunctionLogger latest relevant timestamp:
Steam first no-frame warning:
Steam process end time:
Dump captured? yes/no

Interpretation:
```

## How To Interpret

- If Function Logger run fails, use `FunctionLogger.log` to inspect the last
  Combat Drone death/cleanup calls before the hang.
- If 10 Function Logger attempts pass, do not call the bug fixed. Treat that as
  evidence that Function Logger may mask or timing-shift the issue, then compare
  against another no-Debug/no-Function run.
- If PTO fails to load or Combat Drone behavior changes before any enemy-kill
  attempt, stop and restore the previous ASI state.

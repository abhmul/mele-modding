# Combat Drone ASI Isolation Log Check - 2026-05-16

Read-only follow-up on the ASI isolation crash. No game install, ME3Tweaks-managed
source, archive, ASI, save, package, or mod state was changed by this pass.

Raw uploaded diagnostics were downloaded and decompressed only under
`C:\Users\abhmu\AppData\Local\Temp` for inspection. They were not copied into
the repo.

## Inputs

- User-recorded test result:
  `tests/combat-drone-asi-isolation/combat-drone-asi-isolation-result.md`
- ME3Tweaks diagnostic URL:
  `https://me3tweaks.com/modmanager/logservice/logviewer?logid=5ac64beee68b3db38a81d16262c931c1`
- Local game log directory inspected read-only:
  `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\Logs`
- Event Viewer checked read-only for Application and System events around the
  reported crash window.
- Local crash dump and WER locations checked read-only.

## Test Result Summary

The ASI isolation result records:

- Mutation 1: Function Logger disabled, Debug Logger still enabled, Autoload
  support still enabled. Result: no crashes for all runs.
- Mutation 2: Function Logger disabled, Debug Logger disabled, Autoload support
  still enabled. Result: timeout stable, first enemy kill stable, second enemy
  kill crashed.

This is the first recorded crash in the narrowed ASI-isolation matrix. It shifts
the diagnostic-ASI hypothesis from "Function Logger may be masking the issue" to
"Debug Logger and/or the broader diagnostic runtime stack may be masking or
timing-shifting the issue." Function Logger was not required for the stable
Mutation 1 run because it was already disabled.

## Uploaded Diagnostic Findings

The uploaded diagnostic was generated at `05/16/2026 01:37`.

Installed ASIs at diagnostic time:

- `AutoTOCLE-v2.asi`
- `LE1AutoloadEnabler-v12.asi`
- `LE1ConsoleExtension-v3.asi`
- `LE1TextureOverride-v3.asi`

Not installed/active at diagnostic time:

- `LE1DebugLogger-v8.asi`
- `LE1FunctionLogger-v4.asi`

The current ASI folder matched the diagnostic. It contained only the four ASIs
listed above.

ASI logs embedded in the diagnostic:

- `bink2w64_proxy.log` starts at `01:27:42.179` and shows only the four ASIs
  above being found and loaded.
- `AutoloadEnabler.log` shows DLC scanning, PTO `AutoLoad.ini` at mount `10501`,
  ISB registration, DLC mounting at `01:28:00`, and
  `Startup_MOD_PowerAndTalentOverhaul` mounted at `01:28:02.343`.
- `TextureOverride.log` contains texture replacement activity through
  `01:28:25.041`, including Therum/LAV package texture loads.
- `DebugLogger.log` in the diagnostic is stale from the previous Debug-enabled
  run. Its newest relevant lines end around returning to the launcher/menu at
  `01:26:11`.
- `FunctionLogger.log` in the diagnostic is stale from the earlier instrumented
  run and is included because it was still a recent log file. It was not active
  for the crashing Mutation 2 run.

Interpretation: the uploaded diagnostic is not missing hidden combat-time
Debug/Function output for the crash run. Those ASIs were not active, so that
script-level output was never generated.

## Local Log And Crash Artifact Check

Local `Win64\Logs` modification times after the crash:

| File | Last write |
| --- | --- |
| `TextureOverride.log` | `05/16/2026 01:28:27` |
| `AutoloadEnabler.log` | `05/16/2026 01:28:02` |
| `bink2w64_proxy.log` | `05/16/2026 01:27:44` |
| `DebugLogger.log` | `05/16/2026 01:26:13` |
| `FunctionLogger.log` | `05/16/2026 00:53:00` |

Other local files touched near the reported run:

| File | Last write |
| --- | --- |
| `C:\Users\abhmu\Documents\BioWare\Mass Effect Legendary Edition\TrilogyGamerProfile` | `05/16/2026 01:30:06` |
| `...\Save\ME1\PROFILE\GamerProfile.pcsav` | `05/16/2026 01:28:25` |
| `...\Save\ME1\Launcher_Profile` | `05/16/2026 01:28:25` |
| `...\Save\ME1\Jane01\Jane01_AutoSave.pcsav` | `05/16/2026 01:28:25` |

No MassEffect1 crash dump was found in
`C:\Users\abhmu\AppData\Local\CrashDumps` for the `01:15` to `01:45` window.
The newest `MassEffect1.exe` dump there was the earlier `00:53:06` crash, which
matches the Function Logger exit/detach crash already recorded in prior notes.

No Application Event Log `Application Error` or `Windows Error Reporting` event
for `MassEffect1.exe` was found in the `01:15` to `01:45` window. The uploaded
diagnostic's Event Viewer section also listed no Mass Effect crash newer than
`05/16/2026 00:53:06`.

No additional `.log`, `.dmp`, `.mdmp`, `.wer`, or `.txt` artifact under the LE1
game directory was found after the startup/config/log writes around `01:27` to
`01:28`.

## Interpretation

There does not appear to be another local game crash log that ME3Tweaks failed
to catch for the reported `~01:30` to `~01:35` crash window.

The likely reason the log viewer has no output corresponding to the actual drone
death crash is simpler: the crash run had both Function Logger and Debug Logger
disabled. The remaining active ASIs log startup, mount, and texture activity, but
not the Combat Drone script/death path.

The lack of a WER event or local dump suggests the observed "crash" may have
been a hard hang, forced close, or termination path that did not go through
Windows Error Reporting. It also could be an application crash that failed to
produce a dump/event, but no evidence for a recorded post-`00:53` exception was
found.

## Current Evidence Weight

- Stronger: the bug can reproduce when both Debug Logger and Function Logger are
  absent.
- Stronger: Debug Logger alone may be enough to mask or timing-shift the issue,
  because the Function-disabled/Debug-enabled run did not crash.
- Weaker: "Function Logger alone masked the issue." Function Logger was absent
  in both ASI isolation mutations.
- Still unsupported: a crash-module or native exception address for the
  no-diagnostic crash. No WER event or dump was found for that run.

## Follow-Up Options

Do not mutate the active install without approval.

If more runtime evidence is needed, the next low-noise options are:

1. Repeat the no-Debug/no-Function test and record exact wall-clock timestamps,
   kill number, and whether the process vanished, froze, or required forced
   termination.
2. Repeat Debug-Logger-only for a larger number of drone deaths. If it remains
   stable while no-Debug reproduces, that is useful masking/timing evidence even
   without a crashing script log.
3. If a dump is required, explicitly approve a capture setup first. Candidate
   actions include configuring Windows LocalDumps for `MassEffect1.exe` or using
   a process dump tool during the repro. Affected state would be Windows dump
   configuration or a temporary capture tool plus generated dump files; generated
   dumps should not be committed.

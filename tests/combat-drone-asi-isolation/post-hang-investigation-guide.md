# Combat Drone ASI Isolation Post-Hang Investigation Guide

This guide is for future agents investigating the no-Debug/no-Function Combat
Drone hang recorded in this test folder.

Use this file as the practical runbook. The broader evidence summary is in
`../../handoff.md`; the detailed platform-log evidence note is
`../../notes/combat-drone-platform-hang-evidence-2026-05-16.md`.

## Scope And Safety

This repo is only the investigation workspace. Treat the game install,
ME3Tweaks-managed folders, downloaded mod archives, platform logs, crash dumps,
and temp files as read-only evidence unless the user explicitly approves a
specific mutation.

Do not commit raw private logs, generated dumps, extracted assets, archives,
or backups. Commit only sanitized summaries, small commands, and derived facts.

If a proposed step changes active game state, record before asking approval:

```text
Action:
Why it may help:
Affected files/state:
Rollback path:
```

For this issue, changing ASI state, installing a dump tool, editing packages,
reinstalling mods, validating game files, rebuilding TOCs/configs, or changing
mod order should be treated as mutating.

## Test Result To Start From

The associated result file is
`tests/combat-drone-asi-isolation/combat-drone-asi-isolation-result.md`.

Recorded setup:

```text
Save name or timestamp: Save 17 - Therum Ruins
Location/map: Therum
Shepard class: Vanguard
Squadmates: Tali, Wrex
Combat Drone rank: Rocket Drone
Enemy type: Geth
Difficulty: Insanity
```

Recorded ASI isolation outcome:

- Mutation 1: Function Logger disabled, Debug Logger enabled, Autoload enabled.
  Result: no crashes for all runs.
- Mutation 2: Function Logger disabled, Debug Logger disabled, Autoload enabled.
  Result: timeout stable, first enemy-killed drone stable, second enemy-killed
  drone hung.
- During the hang, `MassEffect1.exe` remained visible in Task Manager.

This was a hang, not a normal cleanly reported crash. Avoid wording that implies
Windows Error Reporting caught the failure.

## Known Runtime Stack For The Hung Run

The post-hang diagnostic showed these ASIs active:

```text
AutoTOCLE-v2.asi
LE1AutoloadEnabler-v12.asi
LE1ConsoleExtension-v3.asi
LE1TextureOverride-v3.asi
```

Not active for the hung run:

```text
LE1DebugLogger-v8.asi
LE1FunctionLogger-v4.asi
```

Because Debug Logger and Function Logger were not active, no Combat Drone
script-level log was generated for the hang. The absence of drone-specific
Debug/Function output is expected and should not be treated as a missing hidden
ME3Tweaks log.

## Established Timeline

The best current timeline for the no-Debug/no-Function run is:

| Local time | Evidence | Interpretation |
| --- | --- | --- |
| `01:27:41` | Launcher proxy log and Steam renderer log | `MassEffect1.exe` PID `16576` started and attached. |
| `01:27:42` to `01:28:25` | ASI startup, Autoload, TextureOverride logs | Game startup, DLC mount, Therum/LAV texture activity. |
| `01:30:55` | Steam overlay UI log | First warning that the game had not rendered a frame from the overlay in over 10 seconds. |
| `~01:30:45` or earlier | Inference from previous row | Render/present output likely stalled by this time. |
| `01:33:41` | Steam overlay UI log | Last repeated no-frame warning before process/run end. |
| `01:33:42` to `01:33:45` | EA/Steam lifecycle logs | EA/Steam detached or stopped tracking the process/run. |

Important caution: Steam/EA reported exit code `0`, but that does not prove a
clean game shutdown. A prior Function Logger WER crash also appeared as exit
code `0` in Steam's process log.

## Evidence Locations Worth Checking

These are the known useful locations for a repeat run.

### Game And ASI Logs

```text
D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\Logs
D:\games\steamapps\common\Mass Effect Legendary Edition\Game\Launcher\Logs\bink2w64_proxy.log
```

Expected value:

- Confirms active ASIs and start time.
- Confirms Autoload/PTO mount and startup package load.
- With Debug/Function disabled, should not contain Combat Drone script trace.

### Steam Logs

```text
C:\Program Files (x86)\Steam\logs\gameoverlay_ui.txt
C:\Program Files (x86)\Steam\logs\gameoverlay_ui.previous.txt
C:\Program Files (x86)\Steam\logs\gameoverlay_renderer.txt
C:\Program Files (x86)\Steam\logs\gameprocess_log.txt
```

Expected value:

- `gameoverlay_ui.txt` can detect a no-frame condition and give the tightest
  available post-hang onset estimate.
- `gameoverlay_ui.previous.txt` is often a control run immediately before the
  current one.
- `gameoverlay_renderer.txt` confirms `MassEffect1.exe` PID and overlay
  attach/detach.
- `gameprocess_log.txt` tracks app id `1328670` and process lifecycle.

Do not rely on Steam exit code `0` as clean-exit proof.

### EA App / EASteamProxy Logs

```text
C:\ProgramData\EA Desktop\Logs\EASteamProxy.log
C:\ProgramData\EA Desktop\Logs\EASteamProxyVerbose.log
C:\ProgramData\EA Desktop\Logs\EALocalHostSvc.log
C:\ProgramData\EA Desktop\Logs\EALocalHostSvcVerbose.log
C:\ProgramData\EA Desktop\Logs\IGO_MassEffect1_<pid>.log
C:\ProgramData\EA Desktop\Logs\IGOProxy_MassEffect1.log
```

Expected value:

- Confirms the launcher PID and end-of-run time.
- EA IGO logs may show renderer timeout or swap-chain release behavior, but in
  the current evidence they are lower weight than Steam's repeated no-frame
  warning.
- EA logs can contain account, telemetry, friends, URL, or token-like material.
  Summarize only sanitized facts.

### Windows Crash/Report Locations

```text
C:\Users\abhmu\AppData\Local\CrashDumps
C:\ProgramData\Microsoft\Windows\WER\ReportArchive
C:\ProgramData\Microsoft\Windows\WER\ReportQueue
C:\ProgramData\Microsoft\Windows\WER\Temp
C:\Users\abhmu\AppData\Local\Microsoft\Windows\WER\ReportArchive
C:\Users\abhmu\AppData\Local\Microsoft\Windows\WER\ReportQueue
C:\Users\abhmu\AppData\Local\Microsoft\Windows\WER\Temp
```

Expected value:

- For the recorded hang window, no new `MassEffect1.exe` WER event or dump was
  found.
- Keep checking these after any repeat run, but a live hang that is later killed
  may not create WER artifacts.

### Temp Files

```text
$env:TEMP
```

For the recorded run, three temp files in the window were checked:

| Local time | Size | Finding |
| --- | ---: | --- |
| `01:27:40` | 0 bytes | Empty GUID `.tmp`. |
| `01:28:32` | 9,094,094 bytes | JFIF/JPEG payload, not a dump/log. |
| `01:34:00` | 2,704,219 bytes | Gzip payload containing EA web UI/CSS assets, not MassEffect crash data. |

Do not commit temp files. Use only headers, sizes, timestamps, and sanitized
identity findings.

## Useful Read-Only Commands

Run from the repo root unless noted. Adjust dates for a new run.

List the test folder:

```powershell
Get-ChildItem -LiteralPath tests\combat-drone-asi-isolation -Force
```

Check game ASI logs for the run window:

```powershell
$logDir = 'D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\Logs'
Get-ChildItem -LiteralPath $logDir -File |
  Sort-Object LastWriteTime |
  Select-Object LastWriteTime,Length,Name
```

Check Steam app/process lifecycle:

```powershell
Select-String -LiteralPath 'C:\Program Files (x86)\Steam\logs\gameprocess_log.txt' `
  -Pattern '1328670|MassEffect|no longer tracking|exit code|adding PID' |
  Select-Object -Last 120
```

Check Steam overlay no-frame warnings:

```powershell
Get-Content -LiteralPath 'C:\Program Files (x86)\Steam\logs\gameoverlay_ui.txt'
```

Check Steam renderer attach/detach:

```powershell
Select-String -LiteralPath 'C:\Program Files (x86)\Steam\logs\gameoverlay_renderer.txt' `
  -Pattern 'MassEffect|Process ID|GameID|detaching|unloaded module|DXGI|swap chain'
```

Check EA launch and termination boundaries:

```powershell
Select-String -LiteralPath 'C:\ProgramData\EA Desktop\Logs\EASteamProxy.log' `
  -Pattern 'Mass Effect|MassEffect|MassEffectLauncher|Game process terminated|PROCESS|1328670'
```

Check EA local host game run status:

```powershell
Select-String -LiteralPath 'C:\ProgramData\EA Desktop\Logs\EALocalHostSvc.log' `
  -Pattern 'Origin.OFR.50.0004049|GameRunStatus|lchs.srvc.lcst'
```

Check WER and local dumps for a time window:

```powershell
$start = Get-Date '2026-05-16 01:20:00'
$end = Get-Date '2026-05-16 01:45:00'
Get-ChildItem -LiteralPath 'C:\Users\abhmu\AppData\Local\CrashDumps' -File -ErrorAction SilentlyContinue |
  Where-Object { $_.LastWriteTime -ge $start -and $_.LastWriteTime -le $end } |
  Sort-Object LastWriteTime |
  Select-Object LastWriteTime,Length,Name,FullName
```

Check temp files in a run window:

```powershell
$start = Get-Date '2026-05-16 01:27:00'
$end = Get-Date '2026-05-16 01:35:30'
Get-ChildItem -LiteralPath $env:TEMP -File -Force |
  Where-Object { $_.LastWriteTime -ge $start -and $_.LastWriteTime -le $end } |
  Sort-Object LastWriteTime |
  Select-Object LastWriteTime,Length,Name,FullName
```

Use `FileShare.ReadWrite` if a temp file is locked and only a header is needed.
Do not copy large temp files into the repo.

## Windows Evidence Channels Already Checked

These were checked after the recorded hang:

- Application event log: no relevant Application Error, Application Hang,
  Windows Error Reporting, or RestartManager event for the hang window.
- WER archive/queue/temp directories: no relevant new MassEffect report.
- Local CrashDumps: no `MassEffect1.exe` dump in the hang window.
- Security event log: access denied from this shell.
- Sysmon: not present.
- `Microsoft-Windows-Kernel-Process/Analytic`: exists but disabled.

Do not spend much time repeating disabled/unavailable channels unless the local
machine configuration changes.

## Highest-Value Next Evidence

The next useful artifact is a live dump of the hung `MassEffect1.exe` process.
This should be captured while the process is still visible in Task Manager and
before killing it.

Recommended repeat-run procedure:

1. Confirm ASI state matches Mutation 2:
   `LE1DebugLogger-v8.asi` and `LE1FunctionLogger-v4.asi` disabled; Autoload
   still enabled.
2. Record the exact local wall-clock time when the run starts.
3. Load the same save/setup from `combat-drone-asi-isolation-result.md`.
4. Record each drone outcome: timeout, first enemy kill, second enemy kill.
5. If the game hangs, do not kill `MassEffect1.exe` immediately.
6. In Task Manager, go to `Details`, right-click `MassEffect1.exe`, choose
   `Create dump file`.
7. Record the dump path and timestamp, but do not commit the dump.
8. After capture, end the process if needed.
9. Preserve sanitized Steam overlay/process facts around first no-frame warning
   and process end.

The dump is expected to be large and private. It is evidence, not a repo
artifact.

## What To Extract From A Future Dump

The immediate question is where the hung main/game/render thread is waiting or
spinning. A useful dump analysis should answer:

- Which thread owns the main game loop or render/present path?
- Is any thread stuck in `MassEffect1.exe`, UE3/game native code, Direct3D/DXGI,
  an ASI, Steam overlay, EA IGO, or Windows synchronization?
- Are there repeated or blocked calls involving `UObject::ProcessEvent`,
  `SFXPawn_CombatDrone`, `BioAI_CombatDrone`, `BioBaseSquad`, `BioSquadPlayer`,
  or pawn destruction/death handling?
- Are there obvious deadlocks, waits on critical sections, or infinite script
  execution symptoms?

If symbol names are limited, module names and thread call stacks are still
valuable.

## Interpretation Rules

Use these rules to avoid repeating stale conclusions:

- Do not say enemy-killed drones never reach `OnDurationEnded`. Function Logger
  evidence from the stable instrumented run showed they did reach it, but only
  after base death/squad handling had already started.
- Do not treat absence of ME3Tweaks Debug/Function output as absence of the bug.
  Those ASIs were disabled in the hung run.
- Do not treat Steam/EA exit code `0` as proof of a clean shutdown.
- Do not treat EA IGO renderer timeouts alone as the cause. They are supporting
  context unless a new control run proves correlation.
- Keep the current leading hypothesis as a hypothesis: enemy-killed drone
  cleanup may run too late relative to base pawn/squad death handling, and
  diagnostic ASIs may alter timing enough to mask the hang.

## Lab-Only Fix Direction

Do not patch the active play install.

If a lab target is available and the hang remains reproducible, the first fix
candidate remains early cleanup on enemy death:

- Add or patch `SFXPawn_CombatDrone.Died` so drone cleanup runs before
  `Super.Died(...)`.
- If that fails, test an AI-controller-level `BioAI_CombatDrone.OnDeath`
  variant.
- If both fail, isolate squad membership/classification, because the active
  drone template is party-classified and targetable.

This direction is based on prior static/runtime evidence, not on a captured
failing stack. A live dump should take priority before package mutation.

## What To Record Back Into This Folder

For the next run, add or update a small Markdown result file in this folder with:

```text
Date/time:
ASI state:
Save/setup:
Run sequence:
Exact hang time:
Was MassEffect1.exe still in Task Manager?
Was a dump captured?
Dump path, size, and timestamp:
Steam first no-frame warning:
Steam/EA process end time:
Any WER/Application/Error event:
Any new local CrashDumps file:
Interpretation:
```

Keep raw logs and dumps out of the repo. Summaries should be enough for future
agents to find the private artifacts locally if needed.

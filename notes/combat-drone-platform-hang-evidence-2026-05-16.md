# Combat Drone Platform Hang Evidence - 2026-05-16

Read-only follow-up on the no-Debug/no-Function ASI isolation hang. No game
install, ME3Tweaks-managed source, archive, ASI, save, package, mod state, or
launcher/platform state was changed by this pass.

This pass looked specifically for evidence outside the ME3Tweaks diagnostic
bundle: Steam logs, EA App / EASteamProxy logs, launcher logs, temporary files,
Windows crash/report locations, and process audit channels.

## Key Finding

Steam overlay logs captured the hang window even though the game and ME3Tweaks
ASI logs did not.

`C:\Program Files (x86)\Steam\logs\gameoverlay_ui.txt` records:

- `06:27:59 UTC` (`01:27:59` local): Steam GameOverlay process started and
  connected to `pid: 16576`, app id `1328670`.
- `06:30:55 UTC` (`01:30:55` local): first warning that the game had not
  rendered a frame from the overlay in over 10 seconds.
- Warnings repeated roughly every 10 seconds through `06:33:41 UTC`
  (`01:33:41` local).
- `06:33:45 UTC` (`01:33:45` local): Steam reported a possibly
  crashed/killed game and shut down the overlay.

Because the first warning says the game had not rendered a frame "in over 10
seconds," the visible render/present stall likely began no later than about
`01:30:45` local. This is the tightest current timestamp for the actual hang
onset.

The previous Steam overlay log,
`C:\Program Files (x86)\Steam\logs\gameoverlay_ui.previous.txt`, is a useful
control: it connected to the earlier `01:22` run and ended with `Game Exit
Event signaled` at `01:26:15`, with no repeated no-frame warnings.

## Process And Launcher Timeline

Local launcher and platform logs tie the run together:

- `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\Launcher\Logs\bink2w64_proxy.log`
  says the launcher created the LE1 process `pid = 16576` at `01:27:41.578`.
- `C:\Program Files (x86)\Steam\logs\gameoverlay_renderer.txt` says
  `MassEffect1.exe`, process id `16576`, attached at `06:27:41 UTC`
  (`01:27:41` local).
- `C:\Program Files (x86)\Steam\logs\gameprocess_log.txt` says app id
  `1328670` tracked PIDs `17520`, `8056`, and `16576` for the run, then stopped
  tracking all three at `01:33:44` local.
- `C:\ProgramData\EA Desktop\Logs\EASteamProxy.log` says EASteamProxy
  launched the game launcher as PID `8056` at `06:27:40.818 UTC`, then logged
  `Game process terminated with code[0x00000000]` at `06:33:42.372 UTC`.
- `C:\ProgramData\EA Desktop\Logs\EALocalHostSvc.log` recorded the EA game run
  status for offer `Origin.OFR.50.0004049` changing to state `2` at
  `06:27:41.252 UTC` and back to state `1` at `06:33:43.913 UTC`.

Important caution: Steam/EA exit code `0` is not proof that this was a clean
game shutdown. The earlier `00:53:06` Function Logger WER crash also appeared
as exit code `0` in Steam's process log. Treat the `01:33:42` to `01:33:45`
records as lifecycle boundaries, not as evidence against a hang.

## Overlay And Renderer Corroboration

Steam's overlay UI log is the strongest platform-side evidence because it
distinguishes the hung run from the earlier normal-overlay run.

Steam's renderer log adds end-of-process context:

- It attached to `MassEffect1.exe` at `06:27:41 UTC`.
- It set up DXGI/D3D11 hooks and a swap chain by `06:27:53 UTC`.
- At `06:33:42 UTC`, it reported hooked functions in an unloaded module and
  detached.

EA's in-game overlay log
`C:\ProgramData\EA Desktop\Logs\IGO_MassEffect1_16576.log` is lower weight but
still consistent with overlay/render instability during the session. It contains
repeated `IGORenderer timeout detected` cleanup/reinit cycles and a
`SwapChainReleaseHandler` entry at `01:33:05`. These IGO entries started earlier
than the Steam no-frame warnings, so they should not be used as the primary hang
onset marker without a new control run.

## Temp Files

Three `%TEMP%` files were created or touched in the run window:

| Local time | Size | Finding |
| --- | ---: | --- |
| `01:27:40` | 0 bytes | Empty GUID `.tmp`. |
| `01:28:32` | 9,094,094 bytes | JFIF/JPEG payload; image/XMP metadata, not a dump or log. |
| `01:34:00` | 2,704,219 bytes | Gzip payload; decompresses to EA web UI/CSS assets, not MassEffect-specific crash data. |

These temp files do not appear to be crash evidence.

## Windows Evidence Channels

The Windows crash/reporting path still does not contain a post-`00:53`
MassEffect artifact for this hang:

- No relevant Application log Application Error, Application Hang, Windows Error
  Reporting, or RestartManager event was found for `01:20` to `01:45`.
- No relevant WER report/archive/queue/temp artifact was found for `01:20` to
  `01:45`.
- No `MassEffect1.exe` dump was found in
  `C:\Users\abhmu\AppData\Local\CrashDumps` for `01:20` to `01:45`.
- Security process audit records could not be checked from this shell because
  reading the Security log was denied.
- Sysmon does not appear to be installed.
- `Microsoft-Windows-Kernel-Process/Analytic` exists but is disabled.

## Interpretation

There was evidence outside ME3Tweaks that the hang occurred. The best current
timeline is:

1. `01:27:41` local: LE1 process `MassEffect1.exe` PID `16576` started.
2. `01:28:00` to `01:28:25` local: Autoload/texture/game startup activity
   completed, as already recorded in the ASI log note.
3. No later game/ASI combat log exists because Debug Logger and Function Logger
   were inactive.
4. No later than about `01:30:45` local: render/present output stopped reaching
   Steam overlay.
5. `01:33:42` to `01:33:45` local: EA/Steam observed process/run shutdown or
   kill and detached overlays.

This supports the user's report that the game hung while the process remained
alive. It also explains why ME3Tweaks and WER did not have a normal crash
artifact: no active script logger was present, and this did not surface as a
handled WER crash/report.

## Next Evidence Step

Further post-hang log searching is unlikely to produce a stack or script path.
The next high-value evidence is a live dump of `MassEffect1.exe` while it is
still hung, before killing the process.

Recommended procedure for the next no-Debug/no-Function repro:

1. Start the run and record wall-clock time.
2. When the hang occurs, leave `MassEffect1.exe` running.
3. Capture a live dump from Task Manager (`Details` tab, right-click
   `MassEffect1.exe`, `Create dump file`) or an approved dump tool.
4. Then end the process if needed.
5. Preserve the new Steam overlay log snippets around first no-frame warning and
   process end, but do not commit the dump or raw private logs.

This is the first step likely to show whether the hung process is stuck in
script execution, native UE3/game code, rendering/device handling, or an injected
overlay/ASI/native hook boundary.

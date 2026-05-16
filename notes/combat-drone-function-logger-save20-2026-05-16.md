# Combat Drone Function-Logger Save 20 Check - 2026-05-16

Read-only inspection of the user's 2026-05-16 afternoon Save 20 run. No game
install, ME3Tweaks-managed source, ASI, save, package, mod state, platform log,
dump, or raw log file was changed or copied into the repo.

User report: with Function Logger active, the Combat Drone was enemy-killed
three times with no gameplay crash. The run was active until around `14:32`
local.

## ASI And Process Timeline

`D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\Logs\bink2w64_proxy.log`
shows the run attached at `14:16:46.180` local and loaded:

- `AutoTOCLE-v2.asi`
- `LE1AutoloadEnabler-v12.asi`
- `LE1ConsoleExtension-v3.asi`
- `LE1FunctionLogger-v4.asi`
- `LE1TextureOverride-v3.asi`

`LE1DebugLogger-v8.asi` was not active.

The same proxy log shows Function Logger installed hooks for:

- `UObject::ProcessEvent`
- `UObject::ProcessInternal`

Autoload mounted PTO at `14:17:08.525`, and
`Startup_MOD_PowerAndTalentOverhaul` loaded at `14:17:11.219`.

Steam and EA process logs place the run at:

- Steam tracked app `1328670` PIDs `9496`, `4176`, and `5200` starting
  `14:16:44` to `14:16:45`.
- Steam stopped tracking all three at `14:33:58`, exit code `0`.
- EA `EASteamProxy` launched the game launcher as PID `4176` at
  `19:16:44.420 UTC` and reported process termination at `19:33:56.210 UTC`.
- Steam overlay connected to `MassEffect1.exe` PID `5200` and did not record
  the repeated no-frame warnings seen in the earlier no-Debug/no-Function hang.

## Function Logger Summary

`FunctionLogger.log` was `4,329,542,370` bytes and last written at `14:33:48`.
It ends with normal session/menu shutdown calls around FunctionLogger time
`1021.677`, not with a drone-death tail.

The log contains at least five complete enemy-death Combat Drone cleanup paths,
plus two damaged drones that reached timeout/cleanup without `ReactToDeath`, and
one late spawned drone that was still alive or not yet cleaned up before exit.

| Drone | Spawn | Final damage | Death handling | `OnDurationEnded` | Destroyed | Status |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 0 | `0104.917` | `0118.947` | `0118.947` to `0118.948` | `0118.965` | `0120.430` | enemy death |
| 1 | `0194.795` | `0204.861` | `0204.862` | `0204.878` | `0206.377` | enemy death |
| 2 | `0277.390` | `0282.957` | `0282.958` | `0282.973` | `0284.467` | enemy death |
| 3 | `0344.338` | `0350.974` | `0350.974` | `0350.989` | `0352.472` | enemy death |
| 4 | `0645.102` | `0651.914` | `0651.914` to `0651.915` | `0651.932` | `0653.427` | enemy death |
| 5 | `0723.729` | `0738.853` | none logged | `0747.475` | `0748.145` | timeout/cleanup |
| 6 | `0863.596` | `0885.647` | none logged | `0885.778` | `0886.454` | timeout/cleanup |
| 7 | `0961.952` | `0964.775` | none logged | none logged | none logged | spawned before exit |

For all five enemy-death drones, the order matched the earlier stable
instrumented run:

1. `Engine.Pawn.TakeDamage`
2. `BioPawn.GenerateTakeDamageEvent`
3. `BioPawnBehavior.ReactToDeath`
4. `BioBaseSquad.GenerateDeathEvent`
5. `BioAI_CombatDrone.OnDeath`
6. `BioAiController.OnDeath`
7. `BioSquadPlayer.OnDeath`
8. later `SFXPawn_CombatDrone.OnDurationEnded`
9. `BioPlayerSquad.MemberRemoved`
10. later `BioPawn.Destroyed`
11. `Engine.Controller.PawnDied`

The `ReactToDeath` to `OnDurationEnded` gap was about `0.015` to `0.018`
seconds in these five enemy-death paths.

No `SetCurrentPower`, `AcquireActive`, `BioTeslaBurstSuicide`, or
`Combat_Drone_Explode` calls were found in the Function Logger search.

## Exit-Time Function Logger Crash

Even though the user did not see a gameplay crash during the drone kills,
Windows recorded an exit-time crash:

- Application Error at `14:33:53`
- Windows Error Reporting at `14:33:54`
- Faulting application: `MassEffect1.exe`
- Faulting module: `LE1FunctionLogger-v4.asi`
- Exception: `0xc0000005`
- Fault offset: `0x0000000000019c57`
- Local dump: `C:\Users\abhmu\AppData\Local\CrashDumps\MassEffect1.exe.5200.dmp`
  written at `14:33:55`, size `39,238,307` bytes.

This mirrors the earlier `00:53` pattern where Function Logger appeared as the
faulting module after a stable instrumented gameplay run. Treat it as evidence
that Function Logger is invasive and can fault on exit/detach, not as evidence
that the drone enemy-death path crashed during play.

## Interpretation

The Save 20 Function-Logger-only run did not show the no-frame render stall from
the earlier no-Debug/no-Function hang. It also showed enemy-killed drones
successfully reaching late tick-driven `OnDurationEnded` cleanup every time the
drone entered `ReactToDeath`.

This strengthens, but does not prove, the diagnostic-masking hypothesis:
Function Logger hooks the exact UnrealScript dispatch machinery involved in the
death/cleanup path, and the run was stable while that hook was active. However,
the prior Debug-only run was also stable, so the evidence does not isolate
Function Logger alone. The safer conclusion is that diagnostic ASIs may be
changing timing enough to avoid an intermittent late-cleanup/squad-death race.

The leading functional hypothesis remains unchanged: enemy-killed Combat Drone
cleanup runs after base pawn/squad death notifications, not before them. The
successful logger run shows the late cleanup can survive; it does not eliminate
the failure window seen when both Debug Logger and Function Logger were absent.

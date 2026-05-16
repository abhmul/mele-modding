# Combat Drone Static Package Findings - 2026-05-16

Read-only pass. No game install, ME3Tweaks-managed source, archive, ASI, save, or log state was changed.

## Plain Terms

- `.pcc` package: a game package file. It holds game objects such as scripts, templates, meshes, effects, sounds, and references.
- 2DA table: a spreadsheet-like gameplay data table. LE1 powers use these tables for labels, scripts, effects, parameters, and templates.
- Startup package: a custom package loaded early by the mod so its classes and objects exist when gameplay code looks for them.
- Custom DLC: the mod's DLC-style folder under the game install. PTO's active folder is `DLC_MOD_PowerAndTalentOverhaul`.
- Merge mod: a Mod Manager patch file that applies targeted changes into basegame packages instead of replacing whole files.

## Tooling Added

Added read-only helper:

- `scripts/pcc_readonly_inspect.py`

It can decompress LE packages with the Legendary Explorer Oodle DLL, list matching exports, and inspect function bytecode slices for strings and object references.

Example commands used:

```powershell
python scripts\pcc_readonly_inspect.py function 'D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\BioGame\DLC\DLC_MOD_PowerAndTalentOverhaul\CookedPCConsole\Startup_MOD_PowerAndTalentOverhaul.pcc' BioAI_CombatDrone.OnDeath SFXPawn_CombatDrone.OnDurationEnded --scan Death Destroy Squad Remove LifeCrust DroneDead CasterDied GameModeChanged PlaySound CurrentPower Acquire --hex 80

python scripts\pcc_readonly_inspect.py function 'D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\BioGame\CookedPCConsole\SFXGame.pcc' BioAiController.OnDeath BioPawn.Died BioPawn.Destroyed --scan Death Died Destroy Squad Pawn Controller Killer Behavior IsDead ReactToDeath --hex 80
```

## Findings

PTO's custom drone AI death override is extremely small:

- `Startup_MOD_PowerAndTalentOverhaul.pcc`
- `SFXGameContent_Powers.BioAI_CombatDrone.OnDeath`
- 14 bytes of script body
- References only `SFXGame.BioAiController.OnDeath` and its `oKiller` parameter

That means PTO's enemy-killed drone path appears to hand off directly to the normal LE1 AI-controller death path.

The safe timeout path is much larger and drone-specific:

- `SFXGameContent_Powers.SFXPawn_CombatDrone.OnDurationEnded`
- 1106 bytes of script body
- Embedded script comments say it destroys the drone's life VFX, avoids double-running when pending cleanup, removes the drone from the squad, checks the drone talent rank, can trigger the explode power, then chooses death/explosion/despawn VFX.
- References include `BioPawn.m_LifeCrust`, `BioBaseSquad.RemoveMember`, `SetCurrentPower`, `AcquireActive`, drone death/explosion/despawn VFX templates, and `Actor.PlaySound`.

The spawn path explicitly adds the drone to the squad. The template also makes the drone look like a party-side combat pawn:

- `Combat_Drone` uses `AIController = SFXGameContent_Powers.BioAI_CombatDrone`.
- `m_eDefaultClassification = BPC_Party`.
- `m_bCombatTargetable = True`.

Basegame LE1 death code is not lightweight. `SFXGame.pcc` shows that the normal path touches the controller pawn, pawn behavior, squad references, death reaction, destroyed cleanup, equipment cleanup, timers, and superclass death/destruction calls:

- `BioAiController.OnDeath`
- `BioPawn.Died`
- `BioPawn.Destroyed`
- `BioPawnBehavior.ReactToDeath`

## Current Diagnosis

The strongest current hypothesis is:

Enemy damage kills the drone while it is still registered as a squad/party-style BioPawn. PTO's `BioAI_CombatDrone.OnDeath` then immediately enters the normal LE1 AI/pawn/squad death path. The safe timeout path removes the drone from squad handling first and does drone-specific cleanup, which likely avoids the bad state.

In plain language: the drone may be dying like a real squadmate instead of being cleaned up like a temporary summoned object.

## Not Proven Yet

- The exact readable UnrealScript source has not been decompiled in Legendary Explorer GUI.
- Runtime call order has not been confirmed with Function Logger or Script Debugger.
- The Bio2DA binary body was partially inspected but not fully decoded into table rows.

## Next Safe Steps

1. Open the active packages in Legendary Explorer Package Editor and decompile these functions to readable script:
   - `BioAI_CombatDrone.OnDeath`
   - `SFXPawn_CombatDrone.OnDurationEnded`
   - `SFXPawn_CombatDrone.Tick`
   - `BioAiController.OnDeath`
   - `BioPawn.Died`
2. Confirm whether the enemy-killed path ever calls `OnDurationEnded(true)` before base LE1 death/squad handling.
3. If static inspection is still not enough, ask for explicit approval before installing a diagnostic ASI. Prefer Debug Logger first; use Function Logger only for a short repro because it writes large logs.
4. Any fix attempt should be done only in a lab/dev copy, not directly against the active play install. The likely fix direction is to make enemy death run the same early cleanup as timeout, or to keep the drone out of full party/squad death handling.

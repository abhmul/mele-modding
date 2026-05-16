# Combat Drone Static Follow-up - 2026-05-16

Read-only pass. No game install, ME3Tweaks-managed source, archive, ASI, save, log, or package state was changed.

## Plain Terms

- `.pcc` package: a game package file that stores scripts, templates, assets, and object references.
- 2DA table: a spreadsheet-like gameplay table. LE1 powers use 2DAs to connect labels, scripts, power stats, effects, and templates.
- Startup package: a mod package loaded early so custom script classes exist when gameplay code looks them up.
- Custom DLC: the mod's installed DLC-style folder under the game install, here `DLC_MOD_PowerAndTalentOverhaul`.
- ASI: a small native plugin loaded into the game, often used for diagnostics or mod support. Installing one changes the active game stack.

## Tooling Updated

Extended `scripts/pcc_readonly_inspect.py` with read-only commands:

- `scan-functions`: scans every function export for matching object references or embedded strings.
- `bio2da`: decodes `Bio2DANumberedRows` table rows from active `Engine.pcc`.
- `export-data`: scans arbitrary exports for matching object references, names, and strings.

Primary local source used for the Bio2DA binary layout:

- `https://raw.githubusercontent.com/ME3Tweaks/LegendaryExplorer/master/LegendaryExplorer/LegendaryExplorerCore/Unreal/BinaryConverters/Bio2DABinary.cs`

## Commands Run

Targeted function/package scans:

```powershell
python scripts\pcc_readonly_inspect.py scan-functions 'D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\BioGame\DLC\DLC_MOD_PowerAndTalentOverhaul\CookedPCConsole\Startup_MOD_PowerAndTalentOverhaul.pcc' OnDurationEnded

python scripts\pcc_readonly_inspect.py function 'D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\BioGame\DLC\DLC_MOD_PowerAndTalentOverhaul\CookedPCConsole\Startup_MOD_PowerAndTalentOverhaul.pcc' BioCombatDroneScript.SpawnDrone --scan Combat_Drone SFXPawn_CombatDrone BioAI_CombatDrone AddMember AddToSquad Squad Targetable Classification AIController OnDurationEnded LifeSpan --hex 256

python scripts\pcc_readonly_inspect.py export-data 'D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\BioGame\DLC\DLC_MOD_PowerAndTalentOverhaul\CookedPCConsole\Startup_MOD_PowerAndTalentOverhaul.pcc' BIOG_Combat_Drone_C.Combat_Drone --scan AIController BioAI_CombatDrone BPC_Party m_bCombatTargetable SFXPawn_CombatDrone Controller Classification CombatTargetable Health Shield Armor Talent Attack Rocket m_oSquadInterface --hex 192
```

Targeted active `Engine.pcc` 2DA scans:

```powershell
python scripts\pcc_readonly_inspect.py bio2da 'D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\BioGame\CookedPCConsole\Engine.pcc' Powers_Powers Combat_Drone --columns Label Type Effect Script Param1 Param2 Param3 Param4 Param5

python scripts\pcc_readonly_inspect.py bio2da 'D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\BioGame\CookedPCConsole\Engine.pcc' GameProperty_GameEffects Combat_Drone Drone --columns Label Class Property1 Value1 Property2 Value2 Property3 Value3 Property4 Value4 Property5 Value5 --limit 80

python scripts\pcc_readonly_inspect.py bio2da 'D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\BioGame\CookedPCConsole\Engine.pcc' Talent_TalentEffectLevels Combat_Drone Drone --columns Talent_Label GameProperty_Label GameEffect_Label Property Level1 Level2 Level3 Level4 Level5 Level6 Level7 Level8 Level9 Level10 Level11 Level12 --limit 120
```

## Findings

`SFXPawn_CombatDrone` still has custom `Tick`, `OnSpawn`, `OnDurationEnded`, and `SetDroneColor`, but no custom `Died` or `Destroyed` export.

The package-wide function scan for `OnDurationEnded` found no real caller of `SFXGameContent_Powers.SFXPawn_CombatDrone.OnDurationEnded`. The hits were the function's own local-variable references and an unrelated false hit through a local-name path. `BioAI_CombatDrone.OnDeath` remains a 14-byte superclass call that references only `SFXGame.BioAiController.OnDeath` and `oKiller`.

`OnDurationEnded` ordering is important:

- It checks `Engine.Actor.bDeleteMe` before squad removal.
- It references `BioBaseSquad.RemoveMember` before the explosion branch.
- Its explosion branch references `BioEpicPawnBehavior.SetCurrentPower` and `BioPawnBehavior.AcquireActive`.
- It adjusts `Engine.Actor.LifeSpan` later in the cleanup path.

That means timeout cleanup is staged: guard, remove from squad, then optional explosion/death/despawn effects.

`BioCombatDroneScript.SpawnDrone` has embedded comments for pre-despawning an existing drone, tagging the drone to the caster, and adding the drone to the squad. Its bytecode references player squad state, `SFXPawn_CombatDrone`, `BioAiController`, `m_oSquadInterface`, and `GetSquad`.

The active `BIOG_Combat_Drone_C.Combat_Drone` template contains:

- `m_eDefaultClassification = BPC_Party`
- `AIController = SFXGameContent_Powers.BioAI_CombatDrone`
- `m_bCombatTargetable = True`
- References to `SFXPawn_CombatDrone`

`Default__BioCombatDroneScript` contains a 12-rank drone health array:

```text
275, 288.75, 302.5, 316.25, 330, 343.75, 357.5, 371.25, 385, 398.75, 412.5, 440
```

Active `Powers_Powers` rows confirm:

- `Combat_Drone`: `Type=Target`, `Effect=DEFENSE`, `Script=BioCombatDroneScript`
- `Combat_Drone_Attack`: `Type=MELEE`, `Effect=ATTACK`, `Script=BioCombatDroneAttackScript`
- `Combat_Drone_Rocket`: `Type=Cylinder`, `Effect=ATTACK`, `Script=BioSiegePulseScript`
- `Combat_Drone_Explode`: `Type=Party`, `Effect=ATTACK`, `Script=BioTeslaBurstSuicideScript`, `Param3=m_SuicideThreshold`

Active `Talent_TalentEffectLevels` rows confirm:

- `Combat_Drone` duration scales from 18 seconds at rank 1 to 30 seconds at rank 12.
- `Combat_Drone_Explode` damage, EMP damage, radius/range, cooldown, and kickback are configured.
- `Combat_Drone_Explode` has `m_SuicideThreshold = 1.01` at all ranks.

## Static Answers

- Enemy-killed drone death does not appear to call `OnDurationEnded(true)` before base LE1 death handling. No direct call path was found in PTO bytecode, and the pawn has no custom `Died` or `Destroyed` override.
- Because `BioAI_CombatDrone.OnDeath` only calls the base controller death handler, it is probably too late or too indirect to prevent base pawn/squad death state.
- If `OnDurationEnded` is reached after normal death/destruction has already begun, its `bDeleteMe` guard can skip the cleanup path that would remove the drone from squad handling.
- `OnDurationEnded` removes the drone from the squad before the optional explosion branch.
- The explosion branch does call another power path through `SetCurrentPower` / `AcquireActive`, but current static evidence still points first at death/squad cleanup ordering, not explosion re-entry.

## Current Conclusion

The strongest hypothesis is now more specific:

Enemy damage kills a targetable, party-classified combat drone pawn while it is still squad-associated. The pawn has no custom early death cleanup. Its AI-controller death override immediately delegates to base LE1 death handling, while the known-safe timeout path removes the drone from squad handling before optional explosion/despawn work.

In plain language: the drone is still set up like a temporary squad combatant when enemies kill it, and it does not run the same cleanup that makes normal timeout safe.

## Next Steps

No active-install mutation is justified yet.

When a lab/dev target exists, test the first fix candidate before changing the active play install:

1. Add or patch `SFXPawn_CombatDrone.Died`.
2. If the drone is not already cleaned up, call `OnDurationEnded(true)` before `Super.Died(...)`.
3. Reproduce enemy-kill and timeout paths.

If runtime confirmation is needed before lab work, ask the user for explicit approval and record the affected state first. The lowest-impact next runtime option is a narrow active-stack repro matrix. Use diagnostic ASIs only after that, with Debug Logger before Function Logger.

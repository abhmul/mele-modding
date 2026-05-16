# LE1 Power And Combat Debugging

Use this when a Legendary Edition 1 power, talent, damage, spawned actor, or combat behavior is broken.

## LE1 Power Architecture

LE1 does not expose player classes and powers the same way LE2/LE3 do. The important state is spread across 2DA tables, script classes, package assets, and native functions.

Key 2DA tables:

- `Characters_Character`: maps characters/classes through `BaseClassID`.
- `Classes_BaseClass`: class metadata shown in UI.
- `Classes_ClassTalents`: class talent lists, rank limits, prerequisites, display order.
- `Classes_ClassSpecializations`: specialization/talent replacement behavior.
- `Talent_TalentEffectLevels`: per-rank values.
- `GameProperty_GameProperties`: groups of game effects.
- `GameProperty_GameEffects`: parameters applied by powers.
- `Talent_BonusTalents`: bonus talent routing.
- `Talent_TalentGUI`: squad screen/talent UI.
- `Powers_Powers`: power definitions and script links.
- `Template_Template`: auto-level templates.

## Script Path

Important script concepts from the LE1 power docs:

- `BioPower` stores power data from 2DAs, but most functions are native.
- `BioPowerScript` defines common power lifecycle functions.
- `BioPowerScriptDesign` in `SFXGameContent_Powers` is a shared parent for many power scripts.
- `InitializePowerScript` runs first.
- `StartPhase` and `EndPhase` run during casting phases.
- `OnImpact` runs when a power affects a target.
- Damage application often reaches native functions, which may not produce useful script-level logs.

## Table Chain To Follow

For a combat power, use the tables to separate "power availability/stat setup" from "runtime behavior":

1. `Powers_Powers`: find the power label, script class, effect behavior, UI/VFX/animation fields, and parameters.
2. `GameProperty_GameEffects`: find parameters linked back to the power through `m_powername`.
3. `Talent_TalentEffectLevels`: find rank-based values.
4. `GameProperty_GameProperties`: find grouped effects.
5. `PowerGive` style instant properties: check what powers are made available when a pawn spawns.

For death/destruction bugs, pay special attention to `Powers_Powers` effect behavior. The source docs describe effects such as `Death`, which triggers when a caster dies, and `Suicide`, which kills the caster on cast. If a spawned actor crashes only when killed, any drone-related death effect or script row is high-value.

## Native Boundary Warning

Native functions are implemented in the executable, not in package bytecode. If a crash happens inside native code, normal package inspection may only show the bad input that led there. Look for invalid objects, references, state, or table values passed into native functions.

## Timer/Tick Workaround

LE1 powers are simpler than LE2/LE3 and do not have the same rich power `Tick` model. More complex backported powers may simulate ticking behavior using actor timers attached to a caster or spawned actor. Bugs can therefore live in:

- timer setup
- timer cleanup
- caster/pawn ownership
- spawned actor lifetime
- expiry vs death/destruction path differences
- double cleanup, where enemy kill destroys an object while a timer or delayed callback still expects it alive

## Combat Drone Style Bug Pattern

If a spawned power object works until enemies kill it, but timeout expiry is safe, treat timeout as the negative control.

First suspect the death/damage/destruction path:

- spawned pawn/template/class
- controller or AI ownership
- faction/team/hostility state
- health/damage response
- `Destroyed`, death, cleanup, or timer-clearing logic
- references released by timeout but not by enemy death, or vice versa
- native damage/death calls receiving an unexpected object

Do not start by reinstalling the mod. Start by mapping:

1. Which `Powers_Powers` row represents the power?
2. Which script class does that row invoke?
3. Which `GameProperty_GameProperties` and `GameProperty_GameEffects` rows feed it?
4. Which pawn/template/object is spawned?
5. Which function handles timeout?
6. Which function handles damage/death/destruction?
7. What differs between those two paths?

## Practical Inspection Order

1. Open active merged `Engine.pcc` and inspect relevant 2DA rows.
2. Open active merged `SFXGame.pcc` and inspect modified script/classes if the mod merged there.
3. Open the mod startup package and custom DLC packages.
4. Use Asset Database to find class usages and package locations.
5. Use Package Dumper only if class/property names are hard to locate.
6. Run a short Function Logger or Script Debugger repro only after the suspected functions/classes are known.

## Source Docs

- [LE1 Power and Talent Documentation](../../docs/legendaryexplorer-wiki/LE1-Power-and-Talent-Documentation.md)
- [Modifying 2DA tables via a DLC mod (ME1 LE1)](<../../docs/legendaryexplorer-wiki/Modifying-2DA-tables-via-a-DLC-mod-(ME1-LE1).md>)
- [UnrealScript in Legendary Explorer](../../docs/legendaryexplorer-wiki/UnrealScript-in-LegendaryExplorer.md)
- [Package Editor Basics](../../docs/legendaryexplorer-wiki/Package-Editor-Basics.md)
- [Debugging the Mass Effect Trilogy](../../docs/legendaryexplorer-wiki/Debugging-the-Mass-Effect-Trilogy.md)

# Investigation - 2026-05-15

## Scope

Read-only investigation of the current LE1 "LE1 Power and Talent Overhaul" install state. No game files, ME3Tweaks-managed mod files, or downloaded mod archives were modified.

## Repo Changes Completed

- Committed repo-safety and handoff updates in `503c043 Harden mod workspace handoff`.
- `.gitignore` now excludes additional likely extracted MELE payloads: `*.sfar`, `*.tfc`, `*.dds`, `*.bin`, and `*.toc`.
- `handoff.md` now distinguishes the downloaded `.7z` archive from the active installed mod state managed by ME3Tweaks Mod Manager.

## Installed PTO State

- ME3Tweaks-managed mod source folder:
  - `D:\Modding\mele-modding\me3-tweaks-mod-manager\LE1\LE1 Power and Talent Overhaul`
- Active installed game DLC folder:
  - `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\BioGame\DLC\DLC_MOD_PowerAndTalentOverhaul`
- The installed game DLC payload is byte-for-byte identical to the ME3Tweaks-managed source payload for `DLC_MOD_PowerAndTalentOverhaul`.
- Installed metadata from `_metacmm.txt`:
  - Mod: `LE1 Power and Talent Overhaul`
  - Version: `1.5`
  - Nexus code: `2467`
  - Required DLC: `DLC_MOD_HUDEnhance`
  - Selected install option: `KaidanSquadImage: Vanilla Kaidan Squad Image`
  - Source moddesc: `LE1\LE1 Power and Talent Overhaul\moddesc.ini`
- `AutoLoad.ini` is identical between the ME3Tweaks-managed source folder and active game install.
- PTO mount:
  - `ModMount = 10501`
- Required HUD Enhancements mount:
  - `DLC_MOD_HUDEnhance`
  - `ModMount = 10500`

## Runtime Loader Evidence

LE1 runtime ASI logs exist under:

`D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\Binaries\Win64\Logs`

Relevant read-only observations:

- `bink2w64_proxy.log` shows the ASI loader finding and loading:
  - `AutoTOCLE-v2.asi`
  - `LE1AutoloadEnabler-v12.asi`
  - `LE1TextureOverride-v3.asi`
- `AutoloadEnabler.log` shows PTO being discovered:
  - `DLC_MOD_PowerAndTalentOverhaul\AutoLoad.ini`
  - mount `10501`
  - `snd_talentoverhaul.isb`
- `AutoloadEnabler.log` shows PTO being mounted and its startup package being loaded:
  - `Mounting DLC mod Autoload.ini ... DLC_MOD_PowerAndTalentOverhaul\AutoLoad.ini`
  - `Mounting startup file: Startup_MOD_PowerAndTalentOverhaul`
- No PTO-specific error lines were found in the current runtime logs.

## Basegame Merge Evidence

ME3Tweaks service cache records active basegame file provenance in:

`C:\Users\abhmu\AppData\Local\ME3Tweaks\ServicesCache\basegamefileidentificationservice.json`

The current active hashes match cache records showing PTO participation in these files:

- `BioGame\CookedPCConsole\BIOC_Materials.pcc`
  - Active size: `17058183`
  - Active MD5: `e74f237c743ffa916cf820793f09e639`
  - Source chain includes:
    - `Advanced Weapon Models for LE1 2.4`
    - `LE1 Community Patch 2.0`
    - `LE1 Power and Talent Overhaul 1.5[[BFGIS-MergeMods=PTOFramework.m3m]]`
- `BioGame\CookedPCConsole\SFXGame.pcc`
  - Active size: `6122565`
  - Active MD5: `5dfafa4871c666b61a5a2ecdc6366355`
  - Source chain includes:
    - `LE1 Community Patch 2.0`
    - `LE1 Diversification Project 2.1.2`
    - `Movement Speed (LE1) 1.0`
    - `Quick Loot 1.0`
    - `Skip Minigames (LE1) 1.0`
    - `LE1 Power and Talent Overhaul 1.5[[BFGIS-MergeMods=PTOFramework.m3m]]`
- `BioGame\CookedPCConsole\Engine.pcc`
  - Active size: `9886648`
  - Active MD5: `a27997caa7cecfab1209d4e594c27be1`
  - Source chain includes:
    - `ME1LLO 2.3`
    - `LE1 Power and Talent Overhaul 1.5[[BFGIS-MergeMods=PTOFramework.m3m]]`
    - `DLC_MOD_PowerAndTalentOverhaul-2DAMerge.m3da`
- `BioGame\CookedPCConsole\PlotManager.pcc`
  - Active size: `49406`
  - Active MD5: `468392d73a7ace73f88584a80e597b71`
  - Source chain:
    - `PlotManager sync for LE1 Power and Talent Overhaul, LE1 Diversification Project, Paragade Persuasion, Same-Gender Romances for LE1, LE1 Community Patch`
- `BioGame\CookedPCConsole\Coalesced_INT.bin`
  - Active size: `1793958`
  - Active MD5: `8c3f9a3a945f6fa7673a7997e88c7d85`
  - Source chain includes:
    - `DLC_MOD_HUDEnhance-ConfigDelta-HUD_Enhancements.m3cd`
    - `DLC_MOD_PowerAndTalentOverhaul-ConfigDelta-PowerAndTalentOverhaul.m3cd`

## PTO Config Delta

PTO ships:

`DLC_MOD_PowerAndTalentOverhaul\CookedPCConsole\ConfigDelta-PowerAndTalentOverhaul.m3cd`

It replaces/overrides these UI handlers:

- `CharacterRecord` panel resource becomes `GUI_SF_CharacterRecord_PTO.PC_CharacterRecord`
- `MessageBox` panel resource becomes `GUI_SF_Utility_PTO.WindowPop`
- `NewCharacter` handler becomes `SFXGameContent.BioSFHandler_NewCharacterPTO`
- HUD handler becomes `SFXGameContent.ModHandler_HUD_Enhanced_PTO`
- The delta removes the HUD Enhancements handler `Handler.ModHandler_HUD_Enhanced`

The plain active `.ini` files under `Game\ME1\BioGame\Config` do not contain those handler strings. The active merged config is represented by `Coalesced_INT.bin`; raw text search did not expose the handler strings from that binary, so deeper verification needs a proper coalesced parser/tool.

## Current Interpretation

The installed state looks internally consistent at the file/folder level:

- PTO DLC is present.
- PTO requires HUD Enhancements, and HUD Enhancements is present with the immediately preceding mount number.
- Runtime autoload logs show PTO being discovered, mounted, and startup-loaded.
- ME3Tweaks provenance records show PTO merge participation in basegame package files and active config delta participation in `Coalesced_INT.bin`.

No obvious missing-file or failed-load condition was found read-only. The next useful direction depends on the exact symptom.

## Candidate Mutating Actions For Review

These are not performed. They would modify game files, ME3Tweaks-managed state, runtime logs, or installed ASIs and should be reviewed first.

1. Run the game for a fresh reproduction while capturing new runtime logs.
   - Useful if the symptom is runtime-only.
   - Mutates logs under the game install and may update user/game config timestamps.
2. Open/export `Coalesced_INT.bin` with a proper coalesced parser, or use Legendary Explorer tooling to inspect applied BioUI handler entries.
   - Useful to prove PTO's UI handler replacements are actually present after the HUD Enhancements and PTO config deltas.
   - Should be done read-only if possible; exporting evidence into this repo should be sanitized text only.
3. Use ME3Tweaks Mod Manager validation/diagnostics on the LE1 install.
   - Useful to detect broken merges, TOC issues, or stale state.
   - Needs review because Mod Manager diagnostics may offer or perform repairs that mutate files.
4. Reapply/rebuild config merges or reinstall PTO through ME3Tweaks Mod Manager.
   - Useful if the symptom points at missing PTO UI handlers, character creation, HUD behavior, or talent screens.
   - Mutates `Coalesced_INT.bin`, basegame packages, and/or DLC install state.
5. Reinstall the implicated LE1 mod stack in controlled order from a known-good baseline.
   - Useful if the symptom points to merge-order conflict or stale basegame package state.
   - Destructive to the current modded install unless backed up first.
6. Temporarily disable or remove suspect interacting mods such as HUD Enhancements, Paragade Persuasion, LE1 Diversification Project, Movement Speed, Quick Loot, or Skip Minigames.
   - Useful for isolation if the symptom overlaps their modified systems.
   - Mutates installed DLC folders and/or basegame merged packages.
7. Install a diagnostic ASI such as Script Debugger or Function Logger.
   - Useful for crashes or script-path diagnosis.
   - Mutates the ASI folder and can generate very large logs; only use with a narrow repro.
8. Steam/EApp game-file verification or ME3Tweaks restore-to-vanilla.
   - Useful only after current state is captured and if a clean baseline is needed.
   - Destructive to the modded install state.

## Needed From User

Before changing game state, record:

- Actual symptom and exact reproduction steps.
- Expected behavior.
- Whether the issue appears on a new game, an existing save, or both.
- Shepard class/background, current level, squad, and location.
- Whether the symptom started immediately after PTO install or after later changes such as Paragade Persuasion.

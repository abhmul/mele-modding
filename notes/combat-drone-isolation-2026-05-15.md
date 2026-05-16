# Combat Drone Isolation - 2026-05-15

## Symptom

- PTO-added Combat Drone freezes/crashes LE1 when enemies kill the drone in combat.
- Drone timeout does not crash. Treat timeout as the negative control.
- This note is read-only: no game files, ME3Tweaks data, mod archives, ASIs, saves, or logs were changed.

## Local Evidence

- Existing context files reviewed: `README.md`, `handoff.md`, `notes/investigation-2026-05-15.md`, and `AGENTS.md`.
- PTO state still looks structurally valid:
  - Active DLC: `D:\games\steamapps\common\Mass Effect Legendary Edition\Game\ME1\BioGame\DLC\DLC_MOD_PowerAndTalentOverhaul`
  - ME3Tweaks source: `D:\Modding\mele-modding\me3-tweaks-mod-manager\LE1\LE1 Power and Talent Overhaul`
  - Autoload logs show PTO mounted and `Startup_MOD_PowerAndTalentOverhaul` rooted.
- Active LE1 ASIs: `AutoTOCLE-v2.asi`, `LE1AutoloadEnabler-v12.asi`, `LE1TextureOverride-v3.asi`.
- No current runtime logs contain obvious PTO/drone/crash errors. Only benign-looking loader text and texture replacement entries were found.
- No dump/crash files were found under the LE1 game directory.

## PTO Artifacts

- `moddesc.ini`: PTO backports Combat Drone, requires `DLC_MOD_HUDEnhance`, installs `DLC_MOD_PowerAndTalentOverhaul`, and applies `MergeMods\PTOFramework.m3m`.
- Custom DLC contains startup/UI/TLK assets plus:
  - `CookedPCConsole\Startup_MOD_PowerAndTalentOverhaul.pcc`
  - `CookedPCConsole\PowerAndTalentOverhaul_2DAMerge.pcc`
  - `CookedPCConsole\DLC_MOD_PowerAndTalentOverhaul-2DAMerge.m3da`
  - `CookedPCConsole\ConfigDelta-PowerAndTalentOverhaul.m3cd`
- `DLC_MOD_PowerAndTalentOverhaul-2DAMerge.m3da` merges Engine 2DAs including powers, templates, classes, talent effects, and game properties/effects.
- `ConfigDelta-PowerAndTalentOverhaul.m3cd` replaces the character record, message box, new-character, and HUD handlers with PTO-aware resources/classes.
- Plain binary/text search did not expose useful drone/death symbols. Next inspection should use Legendary Explorer Package Editor/Core.

## Research Conclusions

- ME3Tweaks Mod Manager is the supported install/dev harness: backups/restores, developer tools, custom DLC management, diagnostics, deployment checks, and multiple installation targets.
- Isolated testing should use a separate copied or clean game install added as a Mod Manager target. Do not use the ME3Tweaks backup directory as a target; backups are marked with `cmm_vanilla` and rejected.
- No supported Mod Manager virtual-overlay/profile system was found for content/basegame mods. Mod Manager's supported isolation model is physical targets plus backup/restore/granular target management.
- Mod developers typically iterate by creating/using a working DLC mod, copying or overriding selected files, applying through Mod Manager, testing in game, then deploying with Mod Manager checks.
- LE1 DLC support is a toolset workaround around a gutted DLC system. PTO's Autoload, merge mod, 2DA merge, and ConfigDelta behavior fits that model.
- Texture replacement is the main exception: M3 Texture Override can load texture replacements without modifying game files, but installed `.mem` texture mods still have special ordering/uninstall limits and are not relevant to a minimal PTO behavior lab.
- Legendary Explorer is the right tool for package/script/sequence inspection. Relevant LE1 diagnostic ASIs:
  - Script Debugger: variable inspection through Legendary Explorer.
  - Function Logger: UnrealScript call trace; very large logs/heavy writes, use only around a short repro.
  - Kismet Logger, Linker Printer, Console Extension: use only if the narrowed path calls for them.

Sources: https://me3tweaks.com/modmanager/, https://www.nexusmods.com/masseffectlegendaryedition/mods/2, https://www.me3tweaks.com/guides/rebuilding_dlc_tfc, https://me3tweaks.com/mods/asi/, https://www.me3tweaks.com/guides/creating_dlc_mods, https://www.me3tweaks.com/blog/modding/dlc-modding-for-mass-effect-1-legendary-edition/, https://me3tweaks.com/legendaryexplorer/, https://github-wiki-see.page/m/ME3Tweaks/LegendaryExplorer/wiki/Package-Editor-Basics

## Isolation Plan

Default to the reusable lab target first. A current-stack repro is useful only if the lab cannot reproduce the issue or if exact active-stack evidence is needed before changing anything.

1. Create a separate clean physical lab target and add it as a Mod Manager target. Prefer a clean storefront install or clean restored copy over copying the current texture-heavy install. Do not use the ME3Tweaks backup directory as a target. Keep the user's current play install read-only except for approved repro runs.
2. On the lab target, install the minimum matrix:
   - LE1 baseline + required ASIs
   - HUD Enhancements
   - PTO
   - Add current-stack mods only as needed.
3. Reproduce in the lab. Record save, location, class, squad, enemy type, drone rank, kill-vs-timeout result, logs, and whether the process hangs or exits.
4. Repeat the same setup and let the drone expire by timeout.
5. If lab behavior differs from the user's active install, reproduce once on the current active stack for comparison.
6. After a narrow repro exists, inspect in Legendary Explorer:
   - What pawn/template/class does Combat Drone spawn?
   - What event/function runs when damage kills that pawn?
   - How does that differ from timeout cleanup?
7. Install diagnostic ASIs only in the lab target. Use Function Logger only for the shortest possible run.

## Lab Setup Readiness

Not fully ready yet.

- Current modded game install size: about 185.8 GiB.
- Steam clean install reference: the local app manifest reports `SizeOnDisk` 118,346,902,966 bytes, and SteamDB reports about 110.22 GiB on disk / 97.10 GiB download for Windows English.
- Steam does not expose ME1 as a separate normal install. The local app manifest has one large content depot (`1328671`) plus tiny language/EA installer depots, and SteamDB shows the same single content depot for the trilogy.
- Steam also should not be treated as a two-profile manager for the same app. The normal client tracks one active install path for app `1328670`; to get a second fresh copy, preserve/move the current modded copy outside Steam's active install, then let Steam create a new managed clean install.
- Once multiple physical copies exist, ME3Tweaks Mod Manager can switch between them with Installation Target management.
- Current local size breakdown: `Game\ME1` about 43.8 GiB, `Game\ME2` about 55.6 GiB, `Game\ME3` about 85.8 GiB, `Game\Launcher` about 0.5 GiB.
- LE1 installed DLC mods total about 19.1 GB; the largest are `DLC_MOD_ISL` about 10.6 GB, `DLC_MOD_DiversityLE1` about 3.7 GB, `DLC_MOD_LE1CP` about 2.2 GB, and `DLC_MOD_MELLO` about 1.9 GB.
- Free space observed: C: about 6.5 GiB, D: about 9.7 GiB. A full copy of the current install is blocked by storage, and even a clean Steam lab install needs roughly 110 GiB plus working/staging room.
- ME3Tweaks Mod Manager executable found: `C:\Users\abhmu\Documents\ME3TweaksModManager\ME3TweaksModManager.exe`.
- Legendary Explorer executable was not found in the checked local paths. If still absent, install/download it through Mod Manager's Tools menu or another approved source before package inspection.
- ME3Tweaks-managed LE1 mod source folders are present under `D:\Modding\mele-modding\me3-tweaks-mod-manager\LE1`, including HUD Enhancements and PTO.

Backup/restore storage implications:

- Mod Manager backup/restore is useful for returning a physical target to vanilla, but it is not a separate live profile.
- A lab target plus a vanilla backup is the safest reversible setup. If backing up only LE1, expect tens of GiB; if backing up the full clean LE install, expect roughly another 110 GiB.
- A backup/restore-only workflow on the user's personal install would mutate the active play setup and is a poor fit with installed texture mods.
- Game-file backup/restore does not necessarily isolate Documents saves/profile/settings; if profile settings matter, handle `Documents\BioWare\Mass Effect Legendary Edition` separately.

Manual decisions needed before a future agent can build the lab:

1. Choose whether to make Steam's active install the clean lab and keep the current modded install as an unmanaged ME3Tweaks target, or vice versa. Steam should not be expected to maintain both active installs itself.
2. Free/provide enough storage for the chosen clean lab target.
3. Choose the lab install path.
4. Approve adding that lab path as a Mod Manager installation target.
5. Decide whether saves/profile data should be shared from Documents or isolated separately.

## Hypothesis To Test First

Because timeout cleanup is safe but enemy-kill cleanup freezes, the first suspect is a death/damage/destruction code path on the spawned drone pawn/template rather than the general summon/expiration path. The package-level targets are likely in PTO's startup package, Engine 2DA/template rows, and/or classes merged into basegame by `PTOFramework.m3m`.

## Candidate Mutating Actions For Review

Not performed yet:

1. Separate lab install: enables isolation; affects disk space, copied files, and Mod Manager target metadata.
2. Minimal matrix installs: isolates PTO vs interaction; mutates lab DLC/basegame/config state.
3. Lab repro runs: mutate lab logs, saves/autosaves, and profile timestamps.
4. Current-stack repro if needed: confirms exact active-stack behavior; mutates active logs, saves/autosaves, and profile timestamps.
5. Lab-only diagnostic ASIs: enables traces/debugging; mutates lab ASI folder and may produce large logs.

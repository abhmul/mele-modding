# Local State Map

This file records local state distinctions that future agents must keep straight. Verify against `README.md`, `handoff.md`, and latest `notes/` before relying on any path.

## Workspace

- Investigation workspace: `D:\Modding\mele-modding\mele-mod-debug`
- General docs source: `docs/legendaryexplorer-wiki/`
- HTML docs snapshot: `docs/legendaryexplorer-wiki-html/`
- Investigation notes: `notes/`

## Known External Evidence Paths

- Game install: `D:\games\steamapps\common\Mass Effect Legendary Edition`
- ME3Tweaks data/setup: `D:\Modding\mele-modding\me3-tweaks-mod-manager`
- Modding downloads: `D:\Modding\mele-modding`
- Mod Manager executable observed in prior notes: `C:\Users\abhmu\Documents\ME3TweaksModManager\ME3TweaksModManager.exe`

These paths are outside the repo. Treat them as read-only evidence unless a current user instruction approves a specific mutation.

## PTO State Distinction

For the current known issue, do not confuse:

- Archive source evidence: `D:\Modding\mele-modding\LE1 Power and Talent Overhaul-2467-1-5-1748294823.7z`
- ME3Tweaks-managed source folder: `D:\Modding\mele-modding\me3-tweaks-mod-manager\LE1\LE1 Power and Talent Overhaul`
- Active installed DLC: `Game\ME1\BioGame\DLC\DLC_MOD_PowerAndTalentOverhaul`

The active installed state is the evidence that matters for runtime behavior.

## Profile And Save Caveat

Game-file isolation does not automatically isolate Documents/profile/save/config state. If profile settings, saves, autosaves, keybinds, or runtime config might matter, record how they are handled.

## Source Anchors

- Repo paths and purpose: `README.md`
- Current issue and lab-state notes: `handoff.md`, `notes/`


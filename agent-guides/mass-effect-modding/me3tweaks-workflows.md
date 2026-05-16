# ME3Tweaks Workflows

Use this when the question involves installed state, custom DLC, Mod Manager behavior, merge mods, mount order, 2DA merges, config deltas, or lab setup.

## Installed State First

Start with active installed state:

- installed `DLC_MOD_*` folders
- `_metacmm.txt` metadata when present
- `moddesc.ini` from the ME3Tweaks-managed source folder
- runtime Autoload/ASI logs
- Mod Manager service cache/provenance where available
- active basegame files that merge mods or 2DA merges may have changed

Only then compare against downloaded archives.

## Moddesc Is The Install Contract

`moddesc.ini` tells Mod Manager how the mod installs:

- game and display metadata
- required DLC
- custom DLC source/destination folders
- basegame merge mods
- alternate files/options
- option groups and dependencies

For PTO-style bugs, record selected install options because they may affect installed files and merge state.

## Mount Priority

Mount priority acts like load priority for DLC package replacement. Higher mount wins when multiple DLC mods provide the same package name. Duplicate mount numbers are undefined and should be treated as a compatibility risk.

Patch reasoning usually follows mount priority: if two mods need the same file, the higher-mounted mod often needs to host the compatibility patch or include the combined edits.

## Merge Mods

Merge mods (`.m3m`) apply targeted basegame package changes without replacing the entire file. They are used for compatibility and deployment of basegame-only edits.

Debugging implication: a mod can affect active `Engine.pcc`, `SFXGame.pcc`, or another basegame package even if its visible custom DLC folder looks simple.

## Bio2DA Merge

For LE1 Legendary Edition, prefer ME3Tweaks Bio2DA Merge for 2DA table edits:

- direct `Engine.pcc` edits are poor long-term evidence and may be reset by Mod Manager behavior
- older LE1 DLC partial-table loading is documented as inconsistent
- `.m3da` files reference 2DA merge packages
- keep table structure intact
- include only changed/new rows in partial tables
- preserve vanilla row IDs for changed rows
- use unique IDs for new rows

## Config Deltas

Config deltas (`.m3cd`) can change active coalesced/config behavior. Plain text search in unpacked config folders may not prove the final merged active state. Use an appropriate coalesced/config tool or Mod Manager evidence when this matters.

## Lab Isolation

Preferred isolation is a separate physical game target managed through Mod Manager target switching:

1. clean baseline target
2. required ASIs/frameworks
3. suspect mod
4. interacting mods only as needed

Backup/restore is for returning a physical target to vanilla; it is not a live profile system. Do not treat ME3Tweaks backup folders as game targets unless tool docs explicitly support that use.

## Source Docs

- [Legendary Edition Modding: Getting Started](../../docs/legendaryexplorer-wiki/Legendary-Edition-Modding-Getting-Started.md)
- [Mounts, Patching and Moddesc](../../docs/legendaryexplorer-wiki/Mounts,-Patching-and-Moddesc-oh-my.md)
- [Modifying 2DA tables via a DLC mod (ME1 LE1)](<../../docs/legendaryexplorer-wiki/Modifying-2DA-tables-via-a-DLC-mod-(ME1-LE1).md>)
- [Editing LE1 Audio](../../docs/legendaryexplorer-wiki/Editing-LE1-Audio.md)
- Repo evidence examples: `notes/investigation-2026-05-15.md`, `notes/combat-drone-isolation-2026-05-15.md`

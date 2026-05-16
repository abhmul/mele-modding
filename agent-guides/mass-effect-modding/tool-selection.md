# Tool Selection

Choose tools by the question you need answered. Avoid opening or generating broad data when a targeted query is enough.

## ME3Tweaks Mod Manager

Use for:

- install state and mod metadata
- custom DLC installation
- moddesc inspection/editing
- merge mod application
- Bio2DA merge behavior
- ASI manager
- deployment checks
- installation target management

Be careful: Mod Manager operations can mutate game files, config, ASI folders, target metadata, and logs. Treat diagnostics that offer repairs as potentially mutating until proven otherwise.

## Legendary Explorer Package Editor

Use for:

- `.pcc`, `.u`, `.upk`, `.sfm` inspection
- Names, Imports, Exports, Tree View
- properties and metadata
- Bio2DA tables
- script classes/functions
- import/export reference checks
- object cloning or editing when explicitly approved

Package Editor is usually the first deep-inspection tool once you know the package.

## Asset Database

Use for:

- finding classes, assets, meshes, textures, VFX, GUI, plot usages
- opening usages directly in Package Editor
- checking which DLC/package contains an asset
- building custom file lists to reduce search noise

Asset Database is best for "where is this named thing used?" It usually does not search arbitrary asset contents.

Red mod-DLC entries mean the usage lives in mod-added DLC; that does not always prove the asset itself was changed. Coalesced files and arbitrary UnrealScript code are not fully covered.

## Package Dumper

Use for:

- dumping selected packages or game packages into searchable text
- finding specific property values, object names, and usages not exposed well by Asset Database
- difficult ME1/LE1 filesystem/package searches

Be careful: dumps can be large and should not be committed unless deliberately sanitized and small.

Prefer targeted package dumps over whole-game dumps unless the search space is genuinely unknown.

## Runtime Logs And ProcMon

Use for:

- proving files were read or loaded
- finding last file access before a crash
- confirming mount/load behavior
- checking for handled crash messages where the game exposes them

Logs often do not identify script/native crashes. ProcMon captures huge data; filter to the game process and stop quickly.

## Diagnostic ASIs

Use after narrowing:

- Script Debugger: inspect variables/runtime state through Legendary Explorer.
- Function Logger: trace UnrealScript calls; keep repro very short.
- Kismet Logger: sequence/event questions.
- Streaming Levels HUD: identify loaded level/package context.
- Console Extension: targeted console-driven checks.
- Linker Printer: package/linking questions.

Diagnostic ASIs mutate ASI folders and may generate large logs. Prefer lab targets.

## Source Docs

- [Debugging the Mass Effect Trilogy](../../docs/legendaryexplorer-wiki/Debugging-the-Mass-Effect-Trilogy.md)
- [Package Editor](../../docs/legendaryexplorer-wiki/Package-Editor.md)
- [Package Editor Basics](../../docs/legendaryexplorer-wiki/Package-Editor-Basics.md)
- [Asset Database](<../../docs/legendaryexplorer-wiki/Finding-in-game-assets-quickly-(Asset-Database).md>)
- [Package Dumper](../../docs/legendaryexplorer-wiki/Find-very-specific-usages-of-things-with-Package-Dumper.md)
- [Mounts, Patching and Moddesc](../../docs/legendaryexplorer-wiki/Mounts,-Patching-and-Moddesc-oh-my.md)
- [Textures in the Mass Effect Trilogy](../../docs/legendaryexplorer-wiki/Textures-in-the-Mass-Effect-Trilogy.md)

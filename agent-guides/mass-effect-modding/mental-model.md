# Mental Model

Mass Effect Legendary Edition modding is mostly evidence-driven investigation of Unreal Engine 3 package data, ME3Tweaks install state, and game-specific runtime behavior. Think like a modder by asking: what data did the game actually load, what object path did it resolve, and what code path ran when the symptom happened?

## Main Pieces

- Packages (`.pcc`, `.u`, `.upk`, `.sfm`) hold game objects. Package Editor is the primary tool for inspecting them.
- A package has three important tables:
  - Names: strings used for object names, property names, and values.
  - Imports: references to objects expected to come from another loaded package.
  - Exports: actual objects stored in the file.
- Tree View combines imports and exports into the logical object hierarchy. Most package inspection starts there.
- Imports do not point to a specific file path. At runtime, Unreal resolves them against objects already in memory by object path, class, and package-file metadata.
- Object identity matters. Same-named objects can collide or cause an import to resolve to an older object already in memory.
- Objects outside `TheWorld` need careful naming and referencing. Non-level packages can keep objects alive through `ObjectReferencer`; level packages can use `TheWorld.ExtraReferencedObjects`.
- `ForcedExport`, parent paths, and instanced full paths matter. If a modded object appears correct in a package but is ignored in game, suspect import resolution or an earlier-loaded object with the same identity.
- Duplicate index/path checks are debugging tools. They help detect objects that may collide in runtime memory.

## Mod Forms

- Custom DLC: a DLC-style folder mounted by the game or by LE1 Autoload behavior.
- Basegame merge mod (`.m3m`): a Mod Manager patch that applies targeted changes into basegame packages.
- Bio2DA merge (`.m3da`): the preferred LE1 Legendary Edition path for shipping 2DA table changes.
- Config delta (`.m3cd`): a Mod Manager config merge/update artifact.
- Texture mods and ASIs: separate systems with their own ordering and safety rules.

## LE1-Specific Shape

- LE1 stores much power/class/gameplay configuration in 2DA tables in `Engine.pcc`.
- LE1 power behavior is split across 2DAs, UnrealScript classes, package assets, and native engine functions.
- Some functions are native, meaning the script body is not available in package data. A modder usually works around these rather than editing them.
- LE1 DLC/mod support relies heavily on toolset workarounds, merge systems, mount behavior, and Autoload support.

## Debugging Implication

When a symptom occurs, do not jump directly to "bad mod install." A Mass Effect modder usually proves these layers in order:

1. Correct active install target.
2. Correct DLC folder present.
3. Correct mount and Autoload behavior.
4. Correct basegame merge/config/2DA state.
5. Correct package object/class/table row referenced by gameplay.
6. Correct runtime path under the failing condition.

## Package Naming As Triage

Filename prefixes can help choose where to inspect first:

- `BioA`: often level/assets.
- `BioD`: plot, dialogue, cutscenes, Kismet.
- `BioG`: body, face, hair, armor resources.
- `BioH`: hench/squadmate meshes, effects, combat AI.
- `BioP`: level streaming, hench loading, player relocation.

Treat this as triage, not proof. Use Asset Database or package inspection to confirm.

## Texture And Offset Caution

Texture and external offset systems can fail later than package load. A package can load, then crash or render incorrectly when an external mip/TFC offset is requested. For combat/power debugging, this is usually secondary, but do not ignore it when the failure correlates with VFX, materials, or streamed assets.

## Source Docs

- [Package Editor Basics](../../docs/legendaryexplorer-wiki/Package-Editor-Basics.md)
- [Unreal Engine 3 Memory](../../docs/legendaryexplorer-wiki/Unreal-Engine-3-Memory.md)
- [PCC File Format](../../docs/legendaryexplorer-wiki/PCC-File-Format.md)
- [Legendary Edition Modding: Getting Started](../../docs/legendaryexplorer-wiki/Legendary-Edition-Modding-Getting-Started.md)
- [Modifying 2DA tables via a DLC mod (ME1 LE1)](<../../docs/legendaryexplorer-wiki/Modifying-2DA-tables-via-a-DLC-mod-(ME1-LE1).md>)
- [LE1 Power and Talent Documentation](../../docs/legendaryexplorer-wiki/LE1-Power-and-Talent-Documentation.md)

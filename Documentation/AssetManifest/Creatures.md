# Creature body detailing

This pass is original work with no third-party assets. The monster meshes are unchanged. Detailing comes from a shared skin material that is swapped in at runtime.

## Detail maps

`Tools/Blender/creature_maps.py` generates four tileable 1024 px PNGs procedurally and writes them to `ArtSource/Creatures/textures`.

| Map | Content |
|---|---|
| T_Creature_Skin_N | Pores, fine cross creases and wrinkle folds |
| T_Creature_Scale_N | Domed scales with grooves and a slight tilt on each scale |
| T_Creature_Horn_N | Keratin striations, growth rings and pitting (claws, horn, antler, teeth, fur clumps) |
| T_Creature_Masks | R: large mottling, G: grime clouds, B: vein network |

## Material

`M_CreatureSkin` lives in `/Game/GoblinDen/Creatures` and is built by `Tools/Unreal/import_creatures.py`. It keeps each slot's original glTF colour, normal and emissive maps and adds:

- the detail normal, blended onto the base normal
- cavity darkening, derived from how far the base and detail normals tilt; it also raises roughness and lowers specular
- mottling and veins
- roughness break-up
- mud or soot that rises from the feet, measured from each mesh's own floor and height in pre-skinned space
- an optional thin-skin rim

## Instances

The instances are named `MI_<Folder>_<Slot>`:

| Creature | Slots |
|---|---|
| Stalker | Skin_Wet, Claw, Tooth |
| Spitter | Scales, Claw, Horn_Teal |
| Cyclops (and Ironjaw) | Skin, Leather, Fur, Horn, Claw, Tooth_Old |
| Bramble Crown | Skin, Fur, Antler, Claw, Tooth_Old |
| The Last Ember | Basalt, Lava_Skin (keeps its lava glow), Claw |

## Runtime

- `DenStone.cpp` `Body()` applies any matching instance to the visible rig.
- Deleting `/Game/GoblinDen/Creatures` restores the original materials.
- The Broodmother keeps Codex's scan materials. The eyes, glows, tongues, the Spitter fin, glass teeth and roots are untouched.

## QA

Comparison sheet: `Documentation/VisualQA/Creatures_before_after.png`. It was captured with `-RootveinQA`, `-QAStage=1` and `-QAStage=2`.

# Thorn Archer and Rune Mage — asset manifest

Both kits are original work. Each script fits its pieces to the champion's rest pose using the shared `Tools/Blender/den_fit.py`. The pieces are re-imported in place in /Game/GoblinDen/Cathedral under the same names, so the C++ needs no change.

| Champion | Blender script | Source rig | Import script | Materials |
|---|---|---|---|---|
| Thorn Archer | `Tools/Blender/thorn_archer.py` | grab3d-elf.glb | `Tools/Unreal/import_thorn_archer.py` | /Game/GoblinDen/Forge/Archer/ThornArcher |
| Rune Mage | `Tools/Blender/rune_mage.py` | darkplates-witch.glb | `Tools/Unreal/import_rune_mage.py` | /Game/GoblinDen/Forge/Mage/RuneMage |

Archer pieces:
- RegentCrest2, DiademArcher
- ArcherCorselet, RegentCollar2, ArcherMantle, ArcherBelt
- RegentTasset2, ArcherGreave
- ArcherCuffL, ArcherCuffR, ArcherGuard
- AstraTrain2 (skinned)

Mage pieces:
- RegentCrest3, DiademMage
- RegentCollar3, MageCorselet, MageMantle, MageBelt
- RegentTasset3, MageGreave
- MageCuffL, MageCuffR, MageGuard
- RegentBoot (shared by Blade, Archer and Mage)
- AstraTrain3 (skinned)

Each piece has 300–6,000 triangles; each cloak has about 8,600.

Base meshes:
- grab3d-elf: the Thorn_Archer_Leathers slot uses MI_ThornArcher_Leathers (Desaturate .35, moss tint).
- darkplates-witch: the Body, Gauntlet and Helmet slots use MI_RuneMage_* (Desaturate .2, weathered).

QA:
- Turnarounds: `ArtSource/Characters/{ThornArcher,RuneMage}/qa_turnaround.png`
- In game: `Documentation/VisualQA/{ThornArcher,RuneMage}_before_after.png`, captured with `Tools/Validation/capture_champion.ps1`

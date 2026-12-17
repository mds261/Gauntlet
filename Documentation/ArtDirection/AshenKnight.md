# Art direction: Ashen Order (reference standard for the champions)

- **Identity.** Knights of a burned religious order. The Three Fires sigil is a tall central flame between two leaning flames. It appears as brass relief on the helm and medallion and as faded thread on the cloth.
- **Palette.** Blackened steel, tarnished brass, and dark crimson wool dulled by ash, with charred hems. No emissive surfaces on the armor.
- **Shape.** A forged comb crest gives a readable helmet silhouette. The cape is narrow and torn, so the armor stays visible from the gameplay camera.
- **Weathering.** Grime collects in clouds, scratches catch light on worn metal, and ash settles only on up-facing surfaces. M_AshenSurface and M_AshenPBR share these layers so armor, props and cloth age the same way.
- **Avoid.** Bright gold wire trim, glowing gems, flat saturated red cloth, and stacked ornament that hides the base silhouette.
- **Known gap.** The gold wire-cage PlatePauldron overlay still renders on top of the Darkplates pauldrons. Hiding it for the Knight needs a C++ change, which is blocked until MSVC is repaired.

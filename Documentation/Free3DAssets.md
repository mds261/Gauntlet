# Free 3D Assets for Game Dev (Unreal Engine + Blender) — Agent-Friendly Edition

Compiled 2026-12-17. Focus: sites Claude/Codex can actually fetch from (direct downloads, open APIs, MCP servers) with game-shippable licenses.

**License key:** CC0 = public domain, no credit needed. CC BY = free commercially, must credit. RF = royalty-free custom terms (usually no resale of the asset itself). Always check the license field on the specific asset/page.

---

## Tier 1 — Agent-native (APIs / MCP servers, built for Claude & Codex)

| # | Site | License | Formats | Why it's agent-friendly |
|---|------|---------|---------|------------------------|
| 1 | **Polyfork** — https://polyfork.dev | CC BY 4.0 or Polyfork license (free tier) | GLB, ES module, FBX/USD (paid) | MCP server at `https://polyfork.dev/mcp` (no key to browse), REST API `https://polyfork.dev/api` (self-describing), `llms.txt` + `prompt.txt` catalog, CDN hotlinks, no account. 841+ free low-poly models. |
| 2 | **Gobkit** — https://gobkit.com | CC0 1.0 | GLB (glTF 2.0, no Draco) | MCP server at `https://gobkit.com/mcp` (no key, no login), JSON API (`/api/urls`, `/api/free`, CORS open), 453 CC0 rigged/animated models with named animation clips. |
| 3 | **Poly Haven** — https://polyhaven.com | CC0 | glTF, FBX, Blend, USD; EXR/HDR | Public keyless API (models, textures, HDRIs). 520+ realistic models, 850+ PBR textures, 990+ HDRIs up to 16K. |
| 4 | **ambientCG** — https://ambientcg.com | CC0 | PNG/JPG PBR map sets, EXR HDRIs | Documented keyless API; 2,000+ materials, 420+ HDRIs, some 3D models/decals/terrain. |
| 5 | **Poly Pizza** — https://poly.pizza | Per model: CC0 or CC BY | GLB, OBJ, glTF | Free API key; 10,700+ low-poly models; good for one-off prop searches. |

## Tier 2 — CC0 gold standards (packs with a coherent art style)

| # | Site | License | Formats | Notes |
|---|------|---------|---------|-------|
| 6 | **Kenney** — https://kenney.nl | CC0 | GLB/GLTF, FBX, OBJ, PNG, WAV | 50+ 3D kits (60k+ assets), no account needed, direct ZIPs. 2D/UI/audio too. The default prototyping library. |
| 7 | **Quaternius** — https://quaternius.com | CC0 (older packs) / QAL (newest) | FBX, OBJ, Blend, glTF (varies) | 80+ stylized packs incl. rigged Universal Base Characters + CC0 Universal Animation Library. Check each pack's license line. |
| 8 | **KayKit** — https://kaylousberg.itch.io | CC0 (free packs) | FBX, glTF | Dungeon/RPG kits, rigged characters with 161 free animations, "Bits" prop packs. Pay-what-you-want ($0) on itch. |
| 9 | **Kitpile** — https://kitpile.com | CC0 or CC BY 4.0 | GLB, FBX, OBJ, PNG | 100+ game assets, direct download, no signup. |

## Tier 3 — Big libraries & marketplaces (more variety, watch the license)

| # | Site | License | Formats | Notes |
|---|------|---------|---------|-------|
| 10 | **Fab (Epic)** — https://fab.com | CC licenses + Fab Standard (free/paid tiers) | UE, Unity, UEFN + 3D formats | Home of the old Unreal Marketplace freebies + Megascans/Megaplants. Free items rotate; download promptly. |
| 11 | **Sketchfab** — https://sketchfab.com | Per model (CC0 → CC BY-ND/BY-NC, or Standard) | glTF/GLB, FBX, OBJ | Huge catalog; use the **Downloadable** filter. API downloads require authentication. |
| 12 | **OpenGameArt** — https://opengameart.org | Per asset (CC0, CC BY, CC BY-SA, GPL, OGA-BY) | 2D/3D/audio, tilesets | Best source for free **tilemaps/tilesets** (e.g. LPC Terrains, hex tiles) plus sprites, models, music, SFX. Filter by license. |
| 13 | **itch.io free assets** — https://itch.io/game-assets/free | Per pack (often CC0) | Varies | Huge range of indie asset packs; sort by "Free" and check each pack's license. |

## Tier 4 — Textures, materials & skies ("art")

| # | Site | License | Notes |
|---|------|---------|-------|
| 14 | **3DTextures.me** — https://3dtextures.me | CC0 | 1,300+ PBR texture sets (base color, normal, roughness, AO, height). |
| 15 | **CGBookcase** — https://cgbookcase.com | CC0 | Smaller but high-quality PBR library. |
| 16 | **OpenHDRI** — https://openhdri.org | CC0 | HDRIs for lighting/sky. **HDRMaps** — https://hdrmaps.com also has 200+ free HDRIs for commercial use. |

## Tier 5 — Blender-specific

| # | Site | License | Notes |
|---|------|---------|-------|
| 17 | **Blendkit** (formerly BlenderKit) — https://blendkit.com | Royalty Free or CC0 | 23,700+ models, 42,400+ materials, 5,090+ HDRIs on the free plan (as of Oct 2026). Downloaded via the Blender add-on. RF = commercial OK, no credit, no reselling the asset itself. |

## Tier 6 — Animation & rigging

| # | Site | License | Notes |
|---|------|---------|-------|
| 18 | **Mixamo** — https://mixamo.com | Adobe royalty-free | Hundreds of mocap animations + auto-rigging; FBX export. Free with an Adobe account. Animations are on the Mixamo skeleton — retarget in UE5 with IK Retargeter. |
| 19 | **Quaternius Universal Animation Library** — https://quaternius.com | CC0 | 100+ animations that retarget onto his rigged characters (and adapt to others). |

## Tier 7 — Public-domain museum/scan collections (realistic props)

| # | Site | License | Notes |
|---|------|---------|-------|
| 20 | **Smithsonian Open Access 3D** — https://3d.si.edu | CC0 | Scanned artifacts, fossils, spacecraft — great for realistic props. |
| 21 | **NASA 3D Resources** — https://nasa3d.arc.nasa.gov | Public domain | Spacecraft, rockets, asteroids, terrain data. |

---

## Practical notes for using these with Claude / Codex

- **Easiest for an agent to fetch:** Polyfork, Gobkit (MCP servers — add once and the agent can search/download by itself), Poly Haven, ambientCG, Poly Pizza (APIs with direct file URLs).
- **No-auth bulk grabs:** Kenney, Quaternius, KayKit, Kitpile, 3DTextures.me — plain ZIP/GLB links, no login wall.
- **Needs a free account:** Sketchfab, Mixamo, Poly Pizza (API key), itch.io (sometimes).
- **Engine import:** Blender and UE5 both import `.glb` natively (no plugins). FBX is the safe fallback for UE. Watch poly counts — scanned/museum models can be 100k–1M+ triangles; decimate in Blender before shipping.
- **Housekeeping:** keep a `CREDITS.md` / `LICENSES.txt` in the project root listing every non-CC0 asset, its author, and its license. It saves pain at launch.

## Quick-start recipe for a new project

1. Graybox with **Kenney Prototype Kit** (CC0).
2. Kitbash environments from **Kenney / Quaternius / KayKit** — pick one creator and stay in their style.
3. Characters + animations: **Quaternius** packs or **Mixamo**.
4. PBR materials & sky: **ambientCG** textures + **Poly Haven** HDRI.
5. One-off props via agent: **Polyfork** or **Gobkit** MCP.
6. Megascans-quality realism in UE5: free monthly picks on **Fab**.

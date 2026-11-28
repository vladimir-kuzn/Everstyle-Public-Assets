# Everstyle Public Collection

[Русский](README.md)

A public collection of cosmetic assets for **Everstyle**, a client-side mod for Minecraft: Java Edition.

This repository contains **assets**, not the mod's source code, a Minecraft resource pack, or a standalone application. The collection is intended for an asset loader compatible with its layout.

> **Copyright:** Assets have different creators and licenses. Each cosmetic manifest documents the original work, creator, source link, and reuse terms. See the [asset provenance register](ASSET_PROVENANCE.en.md).

## Contents

| Type | Equipment slots | Count |
| --- | --- | ---: |
| Cosmetics | `ARMS`, `BACK`, `FACE`, `FULL_BODY`, `HAT`, `PANTS`, `PET`, `SHOES`, `SHOULDERS`, `SKIRT`, `TOP` | 24 |
| Emotes | — | 0 |

## Repository layout

```text
cosmetics/
  WOVEN_STRAW_HAT/
    manifest.json               # Asset manifest
    geometry.steve.json         # Bedrock Geometry
    texture.png
    skin_mask.steve.png
emotes/                         # No published emotes yet
docs/
  ASSET_FORMAT.md                # Asset format documentation (Russian)
  ASSET_FORMAT.en.md
tools/
  validate_collection.py        # Manifest and resource validation
  generate_provenance.py        # Bilingual attribution register generator
```

Each item lives in its own directory with a `manifest.json`. The manifest contains the schema version, identifier, equipment slot, and localized names; public cosmetics also require a category and attribution. The loader discovers resources by their canonical names; no resource paths or checksums need to be listed.

See the [asset format documentation](docs/ASSET_FORMAT.en.md).

## Installation

Copy the `cosmetics/` and `emotes/` directories from the repository root into `config/everstyle/collection/` in your Minecraft instance with Everstyle installed. Create an empty `emotes/` directory if the archive omits it. Documentation and tools are not needed. Press "Refresh" in the mod's wardrobe.

## Resource formats

- **Bedrock Geometry `1.12.0`** — `geometry.steve.json` and, when needed, `geometry.alex.json`.
- **Bedrock Animation `1.8.0`** — `animations.json`.
- **PNG** — textures, skin masks, and other images.
- **JSON** — manifests with optional settings and variants.

Bedrock Particle JSON `1.10.0` and OGG sounds are also supported. Not every item uses every resource type; the loader discovers them by canonical filenames.

## Validate the collection

Requires Python 3.10 or newer; no third-party dependencies.

```bash
python3 tools/validate_collection.py
```

By default the validator checks both collection branches (`cosmetics/` and `emotes/`), manifest schema, identifiers, slots, categories, resource layout, and published cosmetic attribution. GitHub Actions runs the same command.

After updating author or license metadata, regenerate both attribution registers:

```bash
python3 tools/generate_provenance.py
```

CI also checks that both generated files are current (`python3 tools/generate_provenance.py --check`).

## Contributing assets

1. Create a directory at `cosmetics/<ID>/` or `emotes/<ID>/`.
2. Add `manifest.json` with an identifier matching the directory name and the appropriate slot.
3. Place resources under their canonical filenames as described in the format documentation.
4. Test the item in Blockbench and Everstyle, including Steve and Alex models where applicable.
5. For published cosmetics, fill in `category` and the manifest `attribution` field (creator, original work, source, license, and changes).
6. Regenerate the [asset provenance register](ASSET_PROVENANCE.en.md), run the validator, and open a pull request.

Read [CONTRIBUTING.en.md](CONTRIBUTING.en.md) for submission requirements.

## Copyright and licensing

**There is no blanket license for all assets.** Manifests document the licenses displayed on the original source listings. **CC BY-NC 4.0** restricts commercial use and **CC BY-SA 4.0** imposes conditions on sharing adaptations. Attribution alone does not grant permissions beyond the license. See the [provenance register](ASSET_PROVENANCE.en.md).

Everstyle is independent and is not affiliated with Mojang or Microsoft. Minecraft is a trademark of its respective owners.

# Everstyle Public Collection

[Русский](README.ru.md)

A public collection of cosmetic assets for **Everstyle**, a client-side mod for Minecraft: Java Edition.

This repository contains **assets**, not the mod's source code, a Minecraft resource pack, or a standalone application. The collection is intended for an asset loader compatible with its layout.

> **Copyright:** Assets have different creators and licenses. Each cosmetic manifest documents the original work, creator, source link, and reuse terms. See the [asset provenance register](ASSET_PROVENANCE.md).

## Contents

<!-- BEGIN GENERATED ASSET COUNTS -->

| Asset type | Count |
| --- | ---: |
| `BACK` | 5 |
| `FACE` | 4 |
| `HAT` | 3 |
| `ARMS` | 2 |
| `PET` | 2 |
| `SHOES` | 2 |
| `FULL_BODY` | 1 |
| `PANTS` | 1 |
| `SHOULDERS` | 1 |
| `SKIRT` | 1 |
| `TOP` | 1 |
| `ACCESSORY` | 0 |
| `EARS` | 0 |
| `EFFECT` | 0 |
| `HAIR` | 0 |
| `HEAD` | 0 |
| `WINGS` | 0 |

<!-- END GENERATED ASSET COUNTS -->

## Repository layout

```text
cosmetics/
  WOVEN_STRAW_HAT/
    manifest.json               # Asset manifest
    geometry.steve.json         # Bedrock Geometry
    texture.png
    skin_mask.steve.png
docs/
  ASSET_FORMAT.md                # Asset format documentation (English)
  ASSET_FORMAT.ru.md             # Asset format documentation (Russian)
tools/
  validate_collection.py        # Manifest and resource validation
  generate_provenance.py        # Attribution register and README table generator
```

Each item lives in its own directory with a `manifest.json`. The manifest contains the schema version, identifier, asset type, and localized names; public cosmetics also require attribution. The loader discovers resources by their canonical names; no resource paths or checksums need to be listed.

See the [asset format documentation](docs/ASSET_FORMAT.md).

## Installation

Copy the `cosmetics/` directory from the repository root into `config/everstyle/collection/` in your Minecraft instance with Everstyle installed. Documentation and tools are not needed. Press "Refresh" in the mod's wardrobe.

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

By default the validator checks manifest schema, identifiers, asset types, resource layout, and attribution under `cosmetics/`. GitHub Actions runs the same command.

After changing the collection or its attribution metadata, run this command to regenerate the attribution registers and README tables.

```bash
python3 tools/generate_provenance.py
```

CI checks that both registers and both README tables are current (`python3 tools/generate_provenance.py --check`).

## Contributing assets

1. Create a directory at `cosmetics/<ID>/`.
2. Add `manifest.json` with an identifier matching the directory name and the appropriate type.
3. Place resources under their canonical filenames as described in the format documentation.
4. Test the item in Blockbench and Everstyle, including Steve and Alex models where applicable.
5. For published cosmetics, fill in the manifest `attribution` field (creator, original work, source, license, and changes).
6. Regenerate the attribution registers and README tables, run the validator, and open a pull request.

Read [CONTRIBUTING.md](CONTRIBUTING.md) for submission requirements.

## Copyright and licensing

**There is no blanket license for all assets.** Manifests document the licenses displayed on the original source listings. **CC BY-NC 4.0** restricts commercial use and **CC BY-SA 4.0** imposes conditions on sharing adaptations. Attribution alone does not grant permissions beyond the license. See the [provenance register](ASSET_PROVENANCE.md).

Everstyle is independent and is not affiliated with Mojang or Microsoft. Minecraft is a trademark of its respective owners.

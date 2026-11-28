# Everstyle Public Collection

[Русский](README.md)

A public collection of cosmetic assets for **Everstyle**, a client-side mod for Minecraft: Java Edition.

This repository contains **assets**, not the mod's source code, a Minecraft resource pack, or a standalone application. The collection is intended for an asset loader compatible with its layout.

> **Copyright:** Assets have different creators and licenses. Each cosmetic manifest documents the original work, creator, source link, and reuse terms. See the [asset provenance register](ASSET_PROVENANCE.en.md).

## Contents

| Type | Categories | Count |
| --- | --- | ---: |
| Cosmetics | `ARMS`, `BACK`, `FACE`, `FULL_BODY`, `HAT`, `PANTS`, `PET`, `SHOES`, `SHOULDERS`, `SKIRT`, `TOP` | 24 |

## Repository layout

```text
cosmetics/
  HAT/
    WOVEN_STRAW_HAT.json         # Asset manifest
    WOVEN_STRAW_HAT/
      geometry.steve.json        # Bedrock Geometry
      texture.png
      skin_mask.steve.png
      settings.json
docs/
  ASSET_FORMAT.md                # Asset format documentation (Russian)
  ASSET_FORMAT.en.md
tools/
  validate_collection.py        # Manifest and resource validation
  generate_provenance.py        # Bilingual attribution register generator
```

Each item has a JSON manifest alongside a resource directory with the same name. The manifest defines the identifier, equipment slot, localized names, resource paths, and SHA-256 checksums. **Paths in `resources` are relative to the manifest's directory.**

See the [asset format documentation](docs/ASSET_FORMAT.en.md).

## Resource formats

- **Bedrock Geometry `1.12.0`** — `geometry.steve.json` and, when needed, `geometry.alex.json`.
- **Bedrock Animation `1.8.0`** — `animations.json`.
- **PNG** — textures, skin masks, and other images.
- **JSON** — manifests and optional `settings.json` configuration files.

Not every item uses every resource type. Its manifest determines the exact file set.

## Validate the collection

Requires Python 3.10 or newer; no third-party dependencies.

```bash
python3 tools/validate_collection.py
```

The validator checks JSON syntax, identifiers, equipment slots, attribution and license fields, relative paths, resource existence, and SHA-256 hashes. Unreferenced files are warnings. GitHub Actions runs the same command.

After updating author or license metadata, regenerate both attribution registers:

```bash
python3 tools/generate_provenance.py
```

CI also checks that both generated files are current (`python3 tools/generate_provenance.py --check`).

## Contributing assets

1. Choose the appropriate equipment slot under `cosmetics/<SLOT>/`.
2. Add a JSON manifest and its matching resource directory.
3. Record relative resource paths and SHA-256 hashes of the actual file bytes.
4. Test the item in Blockbench and Everstyle, including Steve and Alex models where applicable.
5. Fill in the manifest `attribution` field (creator, original work, source, license, and changes).
6. Regenerate the [asset provenance register](ASSET_PROVENANCE.en.md), run the validator, and open a pull request.

Read [CONTRIBUTING.en.md](CONTRIBUTING.en.md) for submission requirements.

## Copyright and licensing

**There is no blanket license for all assets.** Manifests document the licenses displayed on the original source listings. **CC BY-NC 4.0** restricts commercial use and **CC BY-SA 4.0** imposes conditions on sharing adaptations. Attribution alone does not grant permissions beyond the license. See the [provenance register](ASSET_PROVENANCE.en.md).

Everstyle is independent and is not affiliated with Mojang or Microsoft. Minecraft is a trademark of its respective owners.

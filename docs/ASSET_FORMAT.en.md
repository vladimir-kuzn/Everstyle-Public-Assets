# Everstyle Public Collection asset format

[Русский](ASSET_FORMAT.md)

This page describes the resource conventions used in the current collection. It is **not a complete Minecraft Bedrock format specification** or a guarantee that the renderer supports every possible feature.

## Manifests

Each asset has an `<ASSET_ID>.json` manifest and a resource folder with the same name:

```text
cosmetics/HAT/WOVEN_STRAW_HAT.json
cosmetics/HAT/WOVEN_STRAW_HAT/geometry.steve.json
cosmetics/HAT/WOVEN_STRAW_HAT/texture.png
```

| Field | Purpose |
| --- | --- |
| `id` | Stable identifier matching the manifest filename without `.json` |
| `slot` | Equipment slot such as `HAT` |
| `names` | Localized display names such as `en_us`, optionally `ru_ru` and others |
| `categories` | Required exact category ID. The category may differ from the slot and directory name. |
| `resources` | Resource mapping: resource keys point to objects with `path` and `hash` |
| `attribution` | Creator, original title, source URL, license, and description of changes (see below) |

Abbreviated example (replace the placeholder hash and list all required resources):

```json
{
  "id": "WOVEN_STRAW_HAT",
  "slot": "HAT",
  "names": {
    "en_us": "Woven Straw Hat",
    "ru_ru": "Плетеная соломенная шляпа"
  },
  "categories": "HAT",
  "attribution": {
    "original_name": "Straw Hat",
    "creator": "alexander",
    "source_url": "https://blockbenchworkshop.com/model/alexander/straw-hat",
    "license": {
      "id": "CC-BY-4.0",
      "url": "https://creativecommons.org/licenses/by/4.0/"
    },
    "changes": {
      "en_us": "Adapted as an Everstyle cosmetic asset.",
      "ru_ru": "Адаптировано в качестве косметического ассета Everstyle."
    }
  },
  "resources": {
    "texture.png": {
      "path": "WOVEN_STRAW_HAT/texture.png",
      "hash": "<64 lowercase hexadecimal SHA-256 characters>"
    }
  }
}
```

**Path resolution:** Each `resources[*].path` is resolved relative to the **manifest's parent directory**, not the repository root. The path must remain inside the asset's `<ASSET_ID>/` folder. Absolute paths and `..` components are forbidden.

**Checksums:** `hash` must be the SHA-256 of the original file bytes, written as 64 lowercase hexadecimal characters. Even reformatting JSON changes its hash.

**Attribution:** `attribution` is required for published cosmetics. `original_name` is the source listing title, `creator` is the author handle, and `source_url` is the original page. `license.id` is the SPDX identifier (for example, `CC-BY-4.0`); `license.url` links to the full license text. `changes.en_us` and `changes.ru_ru` describe the adaptation. An optional localized `notice` can document additional source-page restrictions or ambiguity.

**Generate provenance:** `python3 tools/generate_provenance.py` creates both `ASSET_PROVENANCE*.md` documents; `--check` verifies that they are up to date. The generator does not fetch remote websites. The mod can show the same `attribution` object in its UI.

## Cosmetic resources

| File | Purpose |
| --- | --- |
| `geometry.steve.json` | Bedrock Geometry `1.12.0` for Steve |
| `geometry.alex.json` | Optional Alex model |
| `texture.png` | Texture |
| `skin_mask.steve.png`, `skin_mask.alex.png` | Optional skin masks |
| `settings.json` | Optional per-asset configuration |

The `FULL_BODY` equipment slot and the `OUTERWEAR` category can have different meanings: `slot` specifies equipment placement while `categories` describes semantic classification. Consequently, the validator does not require them to match.

Category IDs are case-sensitive and accept no surrounding whitespace.
The allowed values are `ADVANCED`, `ARMS`, `BACK`, `BASIC`, `DANCE`, `EARS`,
`FACE`, `HAIR`, `HAT`, `HEAD`, `MOVEMENT`, `OUTERWEAR`, `PANTS`, `PARTICLES`,
`PETS`, `SHOES`, `SHOULDERS`, `TOP` and `WINGS`. A waist accessory can use
`"slot": "SKIRT"` and `"categories": "PANTS"`.

## Formats for future extensions

Emotes may use `animations.json` (Bedrock Animation `1.8.0` plus project-specific `triggers`), `particles/*.particle.json` (Bedrock Particle JSON `1.10.0`), `sounds/sound_definitions.json`, and `sounds/*.ogg`. Other optional resources include `emissive.png` and `variants/<name>/texture.png`.

## Validation checklist

- The `id`, manifest filename, and resource directory are consistent.
- All JSON files parse successfully.
- Resource paths stay within their asset directory.
- Referenced files exist and match their SHA-256 hashes.
- Geometry renders correctly on Steve and Alex where both models are provided.
- UV faces, pivots, nested bones, and animations match the source model.
- Particles and audio, where applicable, work both in-game and in previews.
- The `attribution` object records the source, creator, license, and changes; redistribution terms are checked before publication.

Primary validation: `python3 tools/validate_collection.py`. Check generated provenance with `python3 tools/generate_provenance.py --check`.

See also [contribution guidelines](../CONTRIBUTING.en.md) and the [provenance register](../ASSET_PROVENANCE.en.md).

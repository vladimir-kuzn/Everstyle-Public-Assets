# Everstyle Public Collection asset format

[Русский](ASSET_FORMAT.ru.md)

This page describes the resource conventions used in the current collection. It is **not a complete Minecraft Bedrock format specification** or a guarantee that the renderer supports every possible feature.

## Manifests

Each asset lives in a directory containing a `manifest.json`. The repository root corresponds to the contents of `config/everstyle/collection/`:

```text
cosmetics/
  WOVEN_STRAW_HAT/
    manifest.json
    geometry.steve.json
    texture.png
emotes/
  MY_DANCE/
    manifest.json
    geometry.steve.json
    animations.json
    sounds/
      sound_definitions.json
      dance.ogg
```

| Field | Purpose |
| --- | --- |
| `schemaVersion` | Required JSON integer `1` |
| `id` | Required stable identifier exactly matching the directory name |
| `type` | Required AssetType ID, determines equipment slot and catalog category |
| `names` | Required object of localized names, for example `en_us` and `ru_ru` |
| `rarity` | Optional rarity string, such as `RARE` |
| `settings` | Optional behavior settings array |
| `variants` | Optional ordered variant array (1–5) |
| `attribution` | Creator, source, license, and changes; required for published cosmetics |

Example cosmetic manifest:

```json
{
  "schemaVersion": 1,
  "id": "WOVEN_STRAW_HAT",
  "type": "HAT",
  "names": {
    "en_us": "Woven Straw Hat",
    "ru_ru": "Плетеная соломенная шляпа"
  },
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
  }
}
```

Asset IDs are unique across both branches. Asset IDs and variant names match `[A-Za-z0-9][A-Za-z0-9_-]{0,127}` and are case-sensitive. The logical ID of a base cosmetic or an emote is `ID`; a cosmetic variant uses `ID#variant`.

Resources are discovered by canonical filenames inside the asset directory; the manifest rejects `resources`, `slot`, `category`, and `categories`, and checksums are not needed. Symbolic links and paths outside the asset directory are forbidden.

**Attribution:** `attribution` is required for published cosmetics. `original_name` is the source listing title, `creator` is the author handle, and `source_url` is the original page. `license.id` is the SPDX identifier (for example, `CC-BY-4.0`); `license.url` links to the full license text. `changes.en_us` and `changes.ru_ru` describe the adaptation. An optional localized `notice` can document additional source-page restrictions or ambiguity.

**Generate provenance:** `python3 tools/generate_provenance.py` creates both `ASSET_PROVENANCE*.md` documents from cosmetic manifests; `--check` verifies that they are up to date. The generator does not fetch remote websites. The mod can show the same `attribution` object in its UI.

## Resources

| File | Purpose |
| --- | --- |
| `geometry.steve.json` | Required Bedrock Geometry `1.12.0` |
| `geometry.alex.json` | Optional Alex geometry |
| `texture.png` | Base texture; cosmetics require this or variant textures, emotes may omit it |
| `emissive.png` | Optional emissive texture |
| `skin_mask.MODEL.png`, `skin_mask.MODEL.SIDE.png` | Skin masks: MODEL is steve/alex, SIDE is left/right/front/back |
| `animations.json` | Bedrock Animation `1.8.0` with project-specific triggers; required for emotes |
| `variants/NAME/texture.png`, `variants/NAME/emissive.png` | Cosmetic variant texture and optional emissive texture |
| `particles/*.particle.json`, `particles/*.png` | Bedrock Particle JSON `1.10.0` and textures |
| `sounds/sound_definitions.json`, `sounds/*.ogg` | Sound definitions and audio files |

Particle and sound files are direct children of their respective directories. Sound definitions use logical paths relative to the asset root (for example, `sounds/dance`). For a separate particle texture, use `particles/spark` or `particles/spark.png`; if no separate texture is discovered, the active atlas, including the selected variant, is used.

Without `manifest.variants`, cosmetics require root `texture.png`, may use root `emissive.png`, and must not contain a `variants/` directory. With `manifest.variants`, declare one to five unique IDs exactly matching the variant directories. Each variant contains its own `texture.png` and optional `emissive.png`; root PNGs are forbidden. The first entry is the default. Optional color is a HEX RGB string `#RRGGBB`. Emotes do not support texture variants. Standalone `settings.json` and the old `VARIANTS` setting are rejected.

```json
{
  "variants": [
    {"id": "blue", "color": "#71B8E3"},
    {"id": "amber", "color": "#E3C271"}
  ]
}
```

## Asset types

The case-sensitive `type` field is required. Cosmetic types:  `ACCESSORY`, `ARMS`, `BACK`, `EARS`, `EFFECT`, `FACE`, `FULL_BODY`, `HAIR`, `HAT`, `HEAD`, `PANTS`, `PET`, `SHOES`, `SHOULDERS`, `SKIRT`, `TOP`, `WINGS`.

Emote types: `EMOTE_BASIC`, `EMOTE_ADVANCED`, `EMOTE_DANCE`, `EMOTE_MOVEMENT`.

The asset type (`AssetType`) determines the technical equipment slot
(`CosmeticSlot`) and catalog category (`CatalogCategory`). The slot governs
equipment and compatibility, while the category determines the subcategory in
the sidebar of the main Cosmetics or Emotes wardrobe tab where the asset
appears. Subcategories are generated automatically from the loaded collection;
empty categories are not displayed. Selecting a subcategory scrolls the shared
list to its section rather than filtering the list.

The table lists all supported types and their default English subcategory
labels. The section label may be changed through `categories[].displayName`
in `catalog.json`, but an asset's category cannot be overridden.

| Asset type | Equipment slot | Category ID | Wardrobe tab | Subcategory |
|---|---|---|---|---|
| `ACCESSORY` | `ACCESSORY` | `TOP` | Cosmetics | Top |
| `ARMS` | `ARMS` | `ARMS` | Cosmetics | Arms |
| `BACK` | `BACK` | `BACK` | Cosmetics | Back |
| `EARS` | `EARS` | `EARS` | Cosmetics | Ears |
| `EFFECT` | `EFFECT` | `PARTICLES` | Cosmetics | Particles |
| `FACE` | `FACE` | `FACE` | Cosmetics | Face |
| `FULL_BODY` | `FULL_BODY` | `OUTERWEAR` | Cosmetics | Outerwear |
| `HAIR` | `HEAD` | `HAIR` | Cosmetics | Hair |
| `HAT` | `HAT` | `HAT` | Cosmetics | Hat |
| `HEAD` | `HEAD` | `HEAD` | Cosmetics | Head |
| `PANTS` | `PANTS` | `PANTS` | Cosmetics | Pants |
| `PET` | `PET` | `PETS` | Cosmetics | Pets |
| `SHOES` | `SHOES` | `SHOES` | Cosmetics | Shoes |
| `SHOULDERS` | `SHOULDERS` | `SHOULDERS` | Cosmetics | Shoulders |
| `SKIRT` | `SKIRT` | `PANTS` | Cosmetics | Pants |
| `TOP` | `TOP` | `TOP` | Cosmetics | Top |
| `WINGS` | `WINGS` | `WINGS` | Cosmetics | Wings |
| `EMOTE_BASIC` | `EMOTE` | `BASIC` | Emotes | Simple |
| `EMOTE_ADVANCED` | `EMOTE` | `ADVANCED` | Emotes | Advanced |
| `EMOTE_DANCE` | `EMOTE` | `DANCE` | Emotes | Dances |
| `EMOTE_MOVEMENT` | `EMOTE` | `MOVEMENT` | Emotes | Movement |

## Validation checklist

- `schemaVersion` is 1, and `id` matches the directory name and is globally unique.
- All JSON files parse successfully.
- Resource paths stay within their asset directory.
- Required resources exist under canonical filenames; no symbolic links are present.
- Geometry renders correctly on Steve and Alex where both models are provided.
- UV faces, pivots, nested bones, and animations match the source model.
- Particles and audio, where applicable, work both in-game and in previews.
- The `attribution` object records the source, creator, license, and changes; redistribution terms are checked before publication.

Validate both branches by default: `python3 tools/validate_collection.py`. Check generated provenance with `python3 tools/generate_provenance.py --check`.

See also [contribution guidelines](../CONTRIBUTING.md) and the [provenance register](../ASSET_PROVENANCE.md).

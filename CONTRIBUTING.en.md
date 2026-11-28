# Contributing to Everstyle Public Collection

[Русский](CONTRIBUTING.md)

Contributions are welcome **only for assets that contributors have the right to submit and authorize for redistribution**. We prioritize rendering correctness, reproducible file layouts, verified provenance, and reviewable changes.

## Before submitting

- Submit your own work or materials for which you have the necessary rights or permissions to redistribute and modify.
- Fill in the manifest `attribution` field with the original title, creator, source URL, SPDX license identifier and direct license link, and localized descriptions of changes. The [provenance register](ASSET_PROVENANCE.en.md) is generated from these fields.
- Do not publish third-party service cosmetics, sounds, textures, or animations without appropriate permission. A download link and attribution alone do not authorize redistribution.
- Avoid using names and logos in ways that imply official affiliation or endorsement.

## File organization

- Cosmetic manifest: `cosmetics/<ID>/manifest.json`; emote manifest: `emotes/<ID>/manifest.json`.
- Store all item resources inside its directory under canonical filenames.
- Prefer stable `UPPER_SNAKE_CASE` IDs. Asset IDs and variant names match `[A-Za-z0-9][A-Za-z0-9_-]{0,127}` and are case-sensitive.
- IDs are globally unique across both branches; the directory name exactly matches `id`.
- Do not rename published IDs: saved outfits and emote wheels use them.
- Published cosmetics require `category` and `attribution`, even though the mod allows an omitted category.
- Include the manifest and required resources in the same pull request. Symbolic links are forbidden.

See the [asset format documentation](docs/ASSET_FORMAT.en.md) for field and resource conventions.

## Validation

Checksums are not needed: resources are discovered by their canonical filenames. Validate both collection branches and refresh the automatically generated cosmetic attribution registers:

```bash
python3 tools/validate_collection.py
python3 tools/generate_provenance.py
python3 tools/generate_provenance.py --check
```

**Do not manually edit `ASSET_PROVENANCE*.md`.** Maintain creator and license information in the manifests.

The validator does not replace testing in Blockbench and Minecraft. Where applicable, inspect UV mapping, pivots, nested bones, animations, particles, and audio.

## Pull requests

Describe the asset or change, attach screenshots/a short preview when helpful, provide source and permission details, and include the validator result. Keep asset renames separate from unrelated changes when possible.

# Contributing to Everstyle Public Collection

[Русский](CONTRIBUTING.md)

Contributions are welcome **only for assets that contributors have the right to submit and authorize for redistribution**. We prioritize rendering correctness, reproducible file layouts, verified provenance, and reviewable changes.

## Before submitting

- Submit your own work or materials for which you have the necessary rights or permissions to redistribute and modify.
- Fill in the manifest `attribution` field with the original title, creator, source URL, SPDX license identifier and direct license link, and localized descriptions of changes. The [provenance register](ASSET_PROVENANCE.en.md) is generated from these fields.
- Do not publish third-party service cosmetics, sounds, textures, or animations without appropriate permission. A download link and attribution alone do not authorize redistribution.
- Avoid using names and logos in ways that imply official affiliation or endorsement.

## File organization

- Cosmetic manifest: `cosmetics/<SLOT>/<ASSET_ID>.json`.
- Resource directory: `cosmetics/<SLOT>/<ASSET_ID>/`.
- Prefer stable `UPPER_SNAKE_CASE` IDs.
- Do not rename published IDs without planning compatibility and migration.
- Include the manifest and required resources in the same pull request.

See the [asset format documentation](docs/ASSET_FORMAT.en.md) for field and resource conventions.

## SHA-256 and validation

The SHA-256 in `resources` hashes the **original file bytes**, not parsed or reformatted JSON. Even a whitespace change alters the digest.

macOS:

```bash
shasum -a 256 cosmetics/HAT/WOVEN_STRAW_HAT/texture.png
```

Linux:

```bash
sha256sum cosmetics/HAT/WOVEN_STRAW_HAT/texture.png
```

Update the corresponding `resources[*].hash` after changing a resource file.

Validate the cosmetics and refresh the automatically generated attribution registers:

```bash
python3 tools/validate_collection.py
python3 tools/generate_provenance.py
python3 tools/generate_provenance.py --check
```

**Do not manually edit `ASSET_PROVENANCE*.md`.** Maintain creator and license information in the manifests.

The validator does not replace testing in Blockbench and Minecraft. Where applicable, inspect UV mapping, pivots, nested bones, animations, particles, and audio.

## Pull requests

Describe the asset or change, attach screenshots/a short preview when helpful, provide source and permission details, and include the validator result. Keep asset renames separate from unrelated changes when possible.

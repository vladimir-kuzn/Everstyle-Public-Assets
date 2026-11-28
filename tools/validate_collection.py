#!/usr/bin/env python3
"""Validate self-contained Everstyle assets and attribution (stdlib only)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}\Z")
SKIN_MASK = re.compile(r"skin_mask\.(steve|alex)(\.(left|right|front|back))?\.png\Z")
ROOT_RESOURCES = frozenset({
    "geometry.steve.json", "geometry.alex.json", "animations.json",
    "texture.png", "emissive.png",
})

# Everstyle CatalogCategory.fromId and CosmeticSlot.fromId use exact enum IDs.
CATEGORIES = frozenset(
    "ADVANCED ARMS BACK BASIC DANCE EARS FACE HAIR HAT HEAD MOVEMENT OUTERWEAR "
    "PANTS PARTICLES PETS SHOES SHOULDERS TOP WINGS".split()
)
COSMETIC_SLOTS = frozenset(
    "ACCESSORY ARMS BACK EARS EFFECT FACE FULL_BODY HAT HEAD PANTS PET SHOES SHOULDERS SKIRT TOP WINGS".split()
)

LICENSE_URLS = {
    "CC-BY-4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC-BY-NC-4.0": "https://creativecommons.org/licenses/by-nc/4.0/",
    "CC-BY-SA-4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
}


def validate_attribution(data: dict, label: str, errors: list[str]) -> None:
    """Ensure provenance is complete enough to display in-game and generate docs."""
    attribution = data.get("attribution")
    if not isinstance(attribution, dict):
        errors.append(f"{label}: attribution must be an object")
        return

    for key in ("original_name", "creator", "source_url"):
        value = attribution.get(key)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{label}: attribution.{key} must be a nonempty string")

    def check_https(value: object, field: str) -> None:
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{label}: {field} must be a nonempty HTTPS URL")
            return
        try:
            parts = urlsplit(value)
            valid = (
                parts.scheme == "https"
                and bool(parts.hostname)
                and not parts.username
                and not parts.password
                and not any(char.isspace() for char in value)
            )
        except ValueError:
            valid = False
        if not valid:
            errors.append(f"{label}: {field} must be a valid HTTPS URL")

    check_https(attribution.get("source_url"), "attribution.source_url")

    license_data = attribution.get("license")
    if not isinstance(license_data, dict):
        errors.append(f"{label}: attribution.license must be an object")
    else:
        license_id = license_data.get("id")
        if not isinstance(license_id, str) or not license_id.strip():
            errors.append(f"{label}: attribution.license.id must be a nonempty string")
        check_https(license_data.get("url"), "attribution.license.url")
        if isinstance(license_id, str) and license_id in LICENSE_URLS and license_data.get("url") != LICENSE_URLS[license_id]:
            errors.append(f"{label}: incorrect URL for {license_id}")

    for field in ("changes", "notice"):
        localized = attribution.get(field)
        if field == "notice" and localized is None:
            continue
        if not isinstance(localized, dict):
            errors.append(f"{label}: attribution.{field} must be a localized object")
            continue
        for locale in ("ru_ru", "en_us"):
            value = localized.get(locale)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{label}: attribution.{field}.{locale} must be nonempty")


def strict_json(path: Path):
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate JSON property: {key!r}")
            result[key] = value
        return result

    def reject_constant(value):
        raise ValueError(f"Invalid JSON number: {value}")

    return json.loads(path.read_text(encoding="utf-8"),
                      object_pairs_hook=unique_object, parse_constant=reject_constant)


def is_resource(parts: tuple[str, ...]) -> bool:
    if len(parts) == 1:
        return parts[0] in ROOT_RESOURCES or bool(SKIN_MASK.fullmatch(parts[0]))
    if len(parts) == 2:
        branch, name = parts
        if branch == "particles":
            return name.endswith((".particle.json", ".png"))
        if branch == "sounds":
            return name == "sound_definitions.json" or name.endswith(".ogg")
    if len(parts) == 3 and parts[0] == "variants":
        return bool(IDENTIFIER.fullmatch(parts[1])) and parts[2] in {"texture.png", "emissive.png"}
    return False


def is_resource_directory(parts: tuple[str, ...]) -> bool:
    return (len(parts) == 1 and parts[0] in {"variants", "particles", "sounds"}
            or len(parts) == 2 and parts[0] == "variants" and bool(IDENTIFIER.fullmatch(parts[1])))


def validate(root: Path) -> int:
    errors: list[str] = []
    warnings: list[str] = []
    counts = {"cosmetics": 0, "emotes": 0}
    seen_ids: set[str] = set()
    json_count = resources_count = 0

    def label(path: Path) -> str:
        return path.relative_to(root).as_posix()

    def inspect(asset: Path) -> tuple[set[str], dict]:
        nonlocal json_count
        resources: set[str] = set()
        documents = {}
        pending = [asset]
        while pending:
            directory = pending.pop()
            for path in sorted(directory.iterdir()):
                parts = path.relative_to(asset).parts
                key = "/".join(parts)
                if path.is_symlink() or "\\" in path.name:
                    errors.append(f"{label(path)}: symbolic links and unsafe path components are forbidden")
                    continue
                if key == "settings.json":
                    errors.append(f"{label(path)}: standalone settings.json is not supported; use manifest.settings")
                    continue
                if path.is_dir():
                    if is_resource(parts) or key == "manifest.json":
                        errors.append(f"{label(path)}: expected a regular file")
                        continue
                    if len(parts) == 2 and parts[0] == "variants" and not IDENTIFIER.fullmatch(parts[1]):
                        errors.append(f"{label(path)}: invalid variant ID")
                    pending.append(path)
                    continue
                if not path.is_file() or is_resource_directory(parts):
                    errors.append(f"{label(path)}: invalid resource file")
                    continue
                if key != "manifest.json":
                    if is_resource(parts):
                        resources.add(key)
                    else:
                        warnings.append(f"Ignored file: {label(path)}")
                if path.suffix == ".json":
                    json_count += 1
                    try:
                        documents[key] = strict_json(path)
                    except (OSError, ValueError) as exc:
                        errors.append(f"Invalid JSON {label(path)}: {exc}")
        return resources, documents

    for group in counts:
        group_dir = root / group
        if group_dir.is_symlink():
            errors.append(f"{group}/: symbolic links are forbidden")
            continue
        if not group_dir.exists() and group == "emotes":
            continue  # Git does not track empty directories.
        if not group_dir.is_dir():
            errors.append(f"Missing or invalid directory: {group}/")
            continue

        for asset in sorted(group_dir.iterdir()):
            if asset.is_symlink():
                errors.append(f"{label(asset)}: symbolic links are forbidden")
                continue
            if not asset.is_dir():
                if asset.suffix == ".json":
                    errors.append(f"{label(asset)}: manifests must be inside an asset directory")
                else:
                    warnings.append(f"Ignored file: {label(asset)}")
                continue
            manifest = asset / "manifest.json"
            prefix = label(manifest)
            asset_id = asset.name
            if not IDENTIFIER.fullmatch(asset_id):
                errors.append(f"{label(asset)}: invalid asset ID")
            if asset_id in seen_ids:
                errors.append(f"{prefix}: duplicate asset ID {asset_id}")
            seen_ids.add(asset_id)

            resources, documents = inspect(asset)
            if not manifest.is_file() or manifest.is_symlink() or "manifest.json" not in documents:
                errors.append(f"{prefix}: missing or invalid manifest.json")
                continue
            counts[group] += 1
            resources_count += len(resources)
            data = documents["manifest.json"]
            if not isinstance(data, dict):
                errors.append(f"{prefix}: manifest must be a JSON object")
                continue
            if type(data.get("schemaVersion")) is not int or data["schemaVersion"] != 1:
                errors.append(f"{prefix}: schemaVersion must be integer 1")
            if data.get("id") != asset_id:
                errors.append(f"{prefix}: id must match {asset_id!r}")
            if "resources" in data or "categories" in data:
                errors.append(f"{prefix}: resources and categories are not supported; use canonical files and category")
            slot = data.get("slot")
            if not isinstance(slot, str) or (slot not in COSMETIC_SLOTS if group == "cosmetics" else slot != "EMOTE"):
                errors.append(f"{prefix}: invalid slot for {group}/: {slot!r}")
            names = data.get("names")
            if (not isinstance(names, dict) or not names
                    or any(not isinstance(value, str) or not value.strip() for value in names.values())):
                errors.append(f"{prefix}: names must be a nonempty object of nonempty strings")
            if group == "cosmetics" or "category" in data:
                category = data.get("category")
                if not isinstance(category, str) or category not in CATEGORIES:
                    errors.append(f"{prefix}: invalid category {category!r}")
            if "rarity" in data and not isinstance(data["rarity"], str):
                errors.append(f"{prefix}: rarity must be a string")
            if group == "cosmetics" or "attribution" in data:
                validate_attribution(data, prefix, errors)

            settings = data.get("settings", [])
            if not isinstance(settings, list):
                errors.append(f"{prefix}: manifest.settings must be an array")
            else:
                for setting in settings:
                    if not isinstance(setting, dict) or not isinstance(setting.get("type"), str):
                        errors.append(f"{prefix}: invalid behavior setting")
                    elif setting["type"] == "VARIANTS":
                        errors.append(f"{prefix}: VARIANTS setting is not supported; use manifest.variants")
            variant_dir = asset / "variants"
            has_directory = variant_dir.exists() or variant_dir.is_symlink()
            directories = {path.name for path in variant_dir.iterdir()
                           if path.is_dir() and not path.is_symlink()} if variant_dir.is_dir() and not variant_dir.is_symlink() else set()
            if "geometry.steve.json" not in resources:
                errors.append(f"{prefix}: missing geometry.steve.json")
            if group == "emotes":
                if "variants" in data or has_directory:
                    errors.append(f"{prefix}: emotes do not support texture variants")
                if "animations.json" not in resources:
                    errors.append(f"{prefix}: missing animations.json")
                if "emissive.png" in resources and "texture.png" not in resources:
                    errors.append(f"{prefix}: emissive prop requires texture.png")
            elif "variants" not in data:
                if has_directory:
                    errors.append(f"{prefix}: variant directories require manifest.variants")
                if "texture.png" not in resources:
                    errors.append(f"{prefix}: cosmetic requires texture.png")
            else:
                if "texture.png" in resources or "emissive.png" in resources:
                    errors.append(f"{prefix}: named variants cannot use root texture.png or emissive.png")
                variants = data["variants"]
                choices = set()
                if not isinstance(variants, list) or not variants:
                    errors.append(f"{prefix}: manifest.variants must be a nonempty array")
                else:
                    if len(variants) > 5:
                        errors.append(f"{prefix}: asset variant limit exceeded (maximum 5)")
                    for variant in variants:
                        name = variant.get("id") if isinstance(variant, dict) else None
                        if not isinstance(name, str) or not IDENTIFIER.fullmatch(name):
                            errors.append(f"{prefix}: invalid variant ID {name!r}")
                            continue
                        if name in choices:
                            errors.append(f"{prefix}: duplicate variant ID {name}")
                        choices.add(name)
                        if "color" in variant and (not isinstance(variant["color"], str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", variant["color"])):
                            errors.append(f"{prefix}: invalid variant color {name}")
                        if f"variants/{name}/texture.png" not in resources:
                            errors.append(f"{prefix}: missing texture for configured variant {name!r}")
                    if choices != directories:
                        errors.append(f"{prefix}: variant directories must exactly match manifest.variants")
            if len(resources) > 1024:
                errors.append(f"{prefix}: asset resource budget exceeded")

    if sum(counts.values()) == 0:
        errors.append("Collection contains no valid manifest files")
    if sum(counts.values()) > 2048 or resources_count > 16384:
        errors.append("Collection asset or resource budget exceeded")
    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    print(
        f"Validated {sum(counts.values())} manifests "
        f"({counts['cosmetics']} cosmetics, {counts['emotes']} emotes), "
        f"{resources_count} discovered resources, {json_count} JSON files; "
        f"{len(errors)} error(s), {len(warnings)} warning(s)."
    )
    return 1 if errors else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Collection root (default: repository)")
    args = parser.parse_args()
    raise SystemExit(validate(args.root))

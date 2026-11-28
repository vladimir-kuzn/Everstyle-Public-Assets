#!/usr/bin/env python3
"""Validate Everstyle asset manifests and referenced file hashes (stdlib only)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
HEX_SHA256 = re.compile(r"[0-9a-f]{64}\Z")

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


def validate(root: Path, include_emotes: bool = False) -> int:
    errors: list[str] = []
    warnings: list[str] = []
    referenced: set[Path] = set()
    manifests: set[Path] = set()
    counts = {"cosmetics": 0, "emotes": 0}
    json_count = 0
    references = 0
    seen_ids: set[tuple[str, str]] = set()
    groups = ("cosmetics", "emotes") if include_emotes else ("cosmetics",)

    for group in groups:
        group_dir = root / group
        if not group_dir.is_dir():
            errors.append(f"Missing directory: {group}/")
            continue

        # Check all JSON files, including resource files, for syntax errors.
        for json_file in sorted(group_dir.rglob("*.json")):
            json_count += 1
            try:
                json.loads(json_file.read_text(encoding="utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                errors.append(f"Invalid JSON {json_file.relative_to(root)}: {exc}")

        for category in sorted(group_dir.iterdir()):
            if not category.is_dir():
                continue
            for manifest in sorted(category.glob("*.json")):
                manifests.add(manifest)
                counts[group] += 1
                rel_manifest = manifest.relative_to(root)
                try:
                    data = json.loads(manifest.read_text(encoding="utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    continue  # Already reported by the JSON check.

                if not isinstance(data, dict):
                    errors.append(f"{rel_manifest}: manifest must be a JSON object")
                    continue

                asset_id = manifest.stem
                key = (group, str(data.get("id")))
                if key in seen_ids:
                    errors.append(f"{rel_manifest}: duplicate asset ID {key[1]}")
                seen_ids.add(key)

                if data.get("id") != asset_id:
                    errors.append(f"{rel_manifest}: id must match {asset_id!r}")

                expected_slot = category.name if group == "cosmetics" else "EMOTE"
                if group == "cosmetics" and expected_slot not in COSMETIC_SLOTS:
                    errors.append(f"{rel_manifest}: {asset_id}: unknown cosmetic slot {expected_slot!r}")
                if data.get("slot") != expected_slot:
                    errors.append(
                        f"{rel_manifest}: slot must be {expected_slot!r}, "
                        f"got {data.get('slot')!r}"
                    )

                if not isinstance(data.get("names"), dict) or not data["names"]:
                    errors.append(f"{rel_manifest}: names must be a nonempty object")
                catalog_category = data.get("categories")
                if not isinstance(catalog_category, str) or not catalog_category.strip():
                    errors.append(f"{rel_manifest}: {asset_id}: categories must be a nonempty string")
                elif catalog_category not in CATEGORIES:
                    errors.append(f"{rel_manifest}: {asset_id}: unknown catalog category {catalog_category!r}")
                if group == "cosmetics":
                    validate_attribution(data, str(rel_manifest), errors)
                # Do not enforce categories == folder name: semantic categories
                # may differ from equipment slots (e.g. OUTERWEAR/FULL_BODY).

                resources = data.get("resources")
                if not isinstance(resources, dict) or not resources:
                    errors.append(f"{rel_manifest}: resources must be a nonempty object")
                    continue

                expected_resource_dir = (manifest.parent / asset_id).resolve()
                for resource_name, metadata in resources.items():
                    references += 1
                    prefix = f"{rel_manifest} resources[{resource_name!r}]"
                    if not isinstance(metadata, dict):
                        errors.append(f"{prefix}: must be an object")
                        continue
                    resource_path = metadata.get("path")
                    if not isinstance(resource_path, str) or not resource_path:
                        errors.append(f"{prefix}: path must be a nonempty string")
                        continue
                    # POSIX paths in the manifests; reject traversal/absolute URLs.
                    posix_path = PurePosixPath(resource_path)
                    if (
                        posix_path.is_absolute()
                        or ".." in posix_path.parts
                        or "\\" in resource_path
                        or ":" in resource_path
                    ):
                        errors.append(f"{prefix}: unsafe path {resource_path!r}")
                        continue

                    candidate = (manifest.parent / resource_path).resolve()
                    if not candidate.is_relative_to(expected_resource_dir):
                        errors.append(
                            f"{prefix}: resource is outside {asset_id}/: {resource_path!r}"
                        )
                        continue
                    if not candidate.is_file():
                        errors.append(f"{prefix}: missing file {resource_path!r}")
                        continue
                    referenced.add(candidate)

                    expected_hash = metadata.get("hash")
                    if not isinstance(expected_hash, str) or not HEX_SHA256.fullmatch(expected_hash):
                        errors.append(f"{prefix}: hash must be lowercase SHA-256 hex")
                        continue
                    actual_hash = hashlib.sha256(candidate.read_bytes()).hexdigest()
                    if actual_hash != expected_hash:
                        errors.append(
                            f"{prefix}: SHA-256 mismatch "
                            f"({expected_hash[:12]}... != {actual_hash[:12]}...)"
                        )

    # Existing files not listed in any manifest are warnings rather than errors.
    for group in groups:
        group_dir = root / group
        if not group_dir.exists():
            continue
        for path in sorted(group_dir.rglob("*")):
            if not path.is_file():
                continue
            if path not in referenced and path not in manifests:
                warnings.append(f"Unreferenced file: {path.relative_to(root)}")

    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)

    print(
        f"Validated {sum(counts.values())} manifests "
        f"({counts['cosmetics']} cosmetics, {counts['emotes']} emotes), "
        f"{references} resource references, {json_count} JSON files; "
        f"{len(errors)} error(s), {len(warnings)} warning(s)."
    )
    return 1 if errors else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--include-emotes",
        action="store_true",
        help="Also validate optional emote manifests when present",
    )
    args = parser.parse_args()
    raise SystemExit(validate(ROOT, include_emotes=args.include_emotes))

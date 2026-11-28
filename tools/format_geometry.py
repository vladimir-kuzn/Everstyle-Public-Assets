#!/usr/bin/env python3
"""Normalize Everstyle Bedrock Geometry JSON to the Blockbench export style.

Install as: collection/tools/format_geometry.py

By default, reports pending changes without modifying files.
Use --write to apply changes, or --check in CI to detect noncanonical files.
"""

from __future__ import annotations

import argparse
import json
import os
import stat
import sys
import tempfile
from decimal import Decimal
from pathlib import Path
from typing import Any

FACE_NAMES = frozenset({"north", "east", "south", "west", "up", "down"})
ASSET_DIRS = ("cosmetics", "emotes")


def _reject_constant(token: str) -> None:
    raise ValueError(f"Invalid JSON number: {token}")


def _object_without_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f"Duplicate JSON property: {name!r}")
        result[name] = value
    return result


def parse_json(content: str) -> Any:
    return json.loads(
        content,
        parse_float=Decimal,
        parse_constant=_reject_constant,
        object_pairs_hook=_object_without_duplicate_keys,
    )


def add_missing_pivots(document: Any) -> int:
    """Insert explicit origin pivots without modifying existing pivots."""
    if not isinstance(document, dict) or not isinstance(document.get("minecraft:geometry"), list):
        raise ValueError("Not a Bedrock Geometry JSON document")

    added = 0
    for geometry in document["minecraft:geometry"]:
        if not isinstance(geometry, dict) or not isinstance(geometry.get("bones"), list):
            raise ValueError("Geometry must contain a bones array")
        bones = geometry["bones"]
        for index, bone in enumerate(bones):
            if not isinstance(bone, dict) or not isinstance(bone.get("name"), str):
                raise ValueError(f"Invalid bone at index {index}")
            if "pivot" in bone:
                continue

            # Put the new property immediately after `name`, like Blockbench.
            result: dict[str, Any] = {}
            for key, value in bone.items():
                result[key] = value
                if key == "name":
                    result["pivot"] = [0, 0, 0]
            bones[index] = result
            added += 1
    return added


def _scalar(value: Any) -> str:
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("Non-finite coordinate")
        if value.is_zero():
            return "0"
        # Decimal avoids binary float rounding of geometry coordinates.
        return format(value.normalize(), "f")
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


def _is_flat_array(value: Any) -> bool:
    return isinstance(value, list) and all(not isinstance(item, (dict, list)) for item in value)


def _is_uv_face(value: dict[str, Any], parent_key: str, current_key: str) -> bool:
    return (
        parent_key == "uv"
        and current_key in FACE_NAMES
        and list(value) == ["uv", "uv_size"]
        and _is_flat_array(value["uv"])
        and _is_flat_array(value["uv_size"])
    )


def format_json(value: Any, depth: int = 0, parent_key: str = "", current_key: str = "") -> str:
    """Serialize geometry in Blockbench's tab-indented, compact UV style."""
    if isinstance(value, dict):
        if not value:
            return "{}"
        if _is_uv_face(value, parent_key, current_key):
            pairs = (
                f"{_scalar(key)}: {format_json(item, depth + 1, current_key, key)}"
                for key, item in value.items()
            )
            return "{" + ", ".join(pairs) + "}"

        lines = ["{"]
        for index, (key, item) in enumerate(value.items()):
            suffix = "," if index < len(value) - 1 else ""
            rendered = format_json(item, depth + 1, current_key, key)
            lines.append("\t" * (depth + 1) + f"{_scalar(key)}: {rendered}{suffix}")
        lines.append("\t" * depth + "}")
        return "\n".join(lines)

    if isinstance(value, list):
        if _is_flat_array(value):
            return "[" + ", ".join(_scalar(item) for item in value) + "]"
        lines = ["["]
        for index, item in enumerate(value):
            suffix = "," if index < len(value) - 1 else ""
            lines.append("\t" * (depth + 1) + format_json(item, depth + 1) + suffix)
        lines.append("\t" * depth + "]")
        return "\n".join(lines)

    return _scalar(value)


def geometry_files(root: Path) -> list[Path]:
    paths: set[Path] = set()
    for directory in ASSET_DIRS:
        base = root / directory
        if base.is_dir():
            paths.update(path for path in base.rglob("geometry.*.json") if path.is_file())
    return sorted(paths)


def write_atomically(path: Path, content: str) -> None:
    """Replace safely, preserving existing file permissions."""
    fd, temporary_name = tempfile.mkstemp(prefix=".geometry-", suffix=".tmp", dir=path.parent)
    try:
        os.fchmod(fd, stat.S_IMODE(path.stat().st_mode))
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)
        os.replace(temporary_name, path)
    finally:
        if os.path.exists(temporary_name):
            os.unlink(temporary_name)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Collection directory (default: parent of tools/)",
    )
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--write", action="store_true", help="Overwrite changed geometry files")
    actions.add_argument("--check", action="store_true", help="Exit 1 if any file is noncanonical")
    arguments = parser.parse_args()

    root = arguments.root.resolve()
    paths = geometry_files(root)
    if not paths:
        print(f"ERROR: No geometry.*.json files found under {root}", file=sys.stderr)
        return 2

    changes: list[tuple[Path, str]] = []
    total_pivots = 0
    # Parse/validate every asset first, before writing any files.
    for path in paths:
        try:
            original_bytes = path.read_bytes()
            original = original_bytes.decode("utf-8-sig")
            document = parse_json(original)
            total_pivots += add_missing_pivots(document)
            formatted = format_json(document)
            if parse_json(formatted) != document:
                raise ValueError("Internal round-trip validation failed")
        except (OSError, UnicodeError, ValueError, TypeError) as exc:
            print(f"ERROR: {path.relative_to(root)}: {exc}", file=sys.stderr)
            return 2

        if original_bytes != formatted.encode("utf-8"):
            changes.append((path, formatted))
            print(f"{'WRITE' if arguments.write else 'CHANGE'} {path.relative_to(root)}")

    if arguments.write:
        for path, formatted in changes:
            write_atomically(path, formatted)

    verb = "Updated" if arguments.write else "Would update"
    print(f"{verb} {len(changes)}/{len(paths)} files; missing pivots: {total_pivots}.")
    if arguments.check and changes:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

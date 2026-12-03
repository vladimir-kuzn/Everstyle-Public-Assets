#!/usr/bin/env python3
"""Generate bilingual attribution registers and README asset counts from cosmetic manifests.

No network requests are made. Keep source and license details in the manifests.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from validate_collection import COSMETIC_TYPES

ROOT = Path(__file__).resolve().parent.parent
COUNTS_START = "<!-- BEGIN GENERATED ASSET COUNTS -->"
COUNTS_END = "<!-- END GENERATED ASSET COUNTS -->"


def cell(value: str) -> str:
    """Escape a string for a Markdown table cell."""
    return value.replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def make_document(items: list[tuple[Path, dict]], lang: str) -> str:
    ru = lang == "ru_ru"
    lines = [
        "# Происхождение ассетов и права на использование" if ru else "# Asset provenance and reuse permissions",
        "",
        "[English](ASSET_PROVENANCE.md)" if ru else "[Русский](ASSET_PROVENANCE.ru.md)",
        "",
        (
            "> **Документ генерируется автоматически.** Источник данных — поля `attribution` в JSON-манифестах. "
            "Не редактируйте таблицу вручную: после изменения манифестов выполните `python3 tools/generate_provenance.py`."
            if ru else
            "> **This document is generated automatically.** Its source of truth is each JSON manifest's "
            "`attribution` field. Do not edit the table manually; after editing manifests, run "
            "`python3 tools/generate_provenance.py`."
        ),
        "",
        (
            "Сведения о лицензиях приведены по страницам первоисточников. Публикация лицензии на сайте "
            "не является независимой проверкой прав загрузившего файл пользователя. Авторские права на исходные "
            "работы остаются у соответствующих правообладателей."
            if ru else
            "License details reflect the original source listings. The license shown by a listing "
            "does not independently establish that the uploader owns all rights. Copyright in the "
            "original works remains with the respective rights holders."
        ),
        "",
        "## Каталог источников" if ru else "## Source register",
        "",
    ]
    license_counts = Counter(data['attribution']['license']['id'] for _, data in items)
    if ru:
        lines.append(
            f"Всего **{len(items)} косметических предмета**. "
            + ", ".join(f"**{license}: {n}**" for license, n in sorted(license_counts.items()))
            + "."
        )
        lines += ["", "| Ассет | Исходная модель | Автор | Лицензия | Изменения |", "| --- | --- | --- | --- | --- |"]
    else:
        lines.append(
            f"**{len(items)} cosmetic assets**. "
            + ", ".join(f"**{license}: {n}**" for license, n in sorted(license_counts.items()))
            + "."
        )
        lines += ["", "| Asset | Original model | Creator | License | Changes |", "| --- | --- | --- | --- | --- |"]
    extra_notes = []
    for path, data in items:
        attr = data['attribution']
        name = data.get('names', {}).get(lang) or data.get('names', {}).get('en_us') or data['id']
        manifest_link = f"[{cell(name)}]({path.as_posix()})"
        model_link = f"[{cell(attr['original_name'])}]({attr['source_url']})"
        license_link = f"[{cell(attr['license']['id'])}]({attr['license']['url']})"
        change_desc = cell(attr['changes'].get(lang) or attr['changes']['en_us'])
        lines.append(f"| {manifest_link} | {model_link} | @{cell(attr['creator'])} | {license_link} | {change_desc} |")
        if attr.get('notice'):
            note = attr['notice'].get(lang) or attr['notice']['en_us']
            extra_notes.append((data['id'], note))
    if extra_notes:
        lines += ["", "## Особые примечания" if ru else "## Special notes", ""]
        for asset_id, note in extra_notes:
            lines.append(f"- **`{asset_id}`:** {note}")
    lines += [
        "",
        "## Условия использования" if ru else "## Reuse conditions",
        "",
    ]
    if ru:
        lines += [
            "- **CC BY 4.0:** необходимо указать автора, лицензию (со ссылкой), источник и сделанные изменения.",
            "- **CC BY-NC 4.0:** дополнительно запрещено коммерческое использование в смысле условий лицензии; бесплатное распространение само по себе не гарантирует некоммерческий характер проекта.",
            "- **CC BY-SA 4.0:** при распространении адаптированной работы действуют требования ShareAlike к лицензии адаптированного материала.",
            "- Общая лицензия на всю коллекцию **не назначена**: применяйте условия конкретного ассета и проверяйте отдельные компоненты с иными правообладателями.",
            "",
            "Полные тексты лицензий приведены по ссылкам в таблице. "
            "См. [правила внесения изменений](CONTRIBUTING.ru.md) и [описание манифестов](docs/ASSET_FORMAT.ru.md).",
        ]
    else:
        lines += [
            "- **CC BY 4.0:** credit the creator, provide the license link and source, and indicate changes.",
            "- **CC BY-NC 4.0:** commercial uses are additionally restricted under the license; distributing something for free does not automatically make it non-commercial.",
            "- **CC BY-SA 4.0:** when sharing adapted material, the ShareAlike licensing requirements apply to that adaptation.",
            "- There is **no blanket license** for the whole collection. Apply the terms of each asset and verify any components with separate rightsholders.",
            "",
            "Full license texts are linked in the table. "
            "See the [contribution guidelines](CONTRIBUTING.md) and [manifest format](docs/ASSET_FORMAT.md).",
        ]
    return "\n".join(lines).rstrip() + "\n"


def update_readme(source: str, counts: Counter[str], lang: str) -> str:
    before, start, rest = source.partition(COUNTS_START)
    current, end, after = rest.partition(COUNTS_END)
    if not start or not end or source.count(COUNTS_START) != 1 or source.count(COUNTS_END) != 1:
        raise ValueError("expected one ordered pair of generated asset count markers")

    header = "| Тип ассета | Количество |" if lang == "ru_ru" else "| Asset type | Count |"
    lines = ["", "", header, "| --- | ---: |"]
    for asset_type in sorted(COSMETIC_TYPES, key=lambda asset_type: (-counts[asset_type], asset_type)):
        lines.append(f"| `{asset_type}` | {counts[asset_type]} |")
    newline = "\r\n" if current.startswith("\r\n") else "\n"
    return before + start + newline.join([*lines, "", ""]) + end + after


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if a register or README asset table is out of date")
    args = parser.parse_args()

    items = []
    for manifest in sorted((ROOT / 'cosmetics').glob('*/manifest.json')):
        data = json.loads(manifest.read_text(encoding='utf-8'))
        items.append((manifest.relative_to(ROOT), data))
        if not isinstance(data.get('attribution'), dict):
            print(f"ERROR: Missing attribution in {manifest.relative_to(ROOT)}", file=sys.stderr)
            return 1
        asset_type = data.get("type")
        if not isinstance(asset_type, str) or asset_type not in COSMETIC_TYPES:
            print(f"ERROR: Invalid asset type in {manifest.relative_to(ROOT)}: {asset_type!r}", file=sys.stderr)
            return 1

    if not items:
        print('ERROR: No cosmetic manifests found', file=sys.stderr)
        return 1

    counts = Counter(data["type"] for _, data in items)
    changes = {}
    for lang, suffix in [("ru_ru", ".ru"), ("en_us", "")]:
        readme = ROOT / f"README{suffix}.md"
        try:
            source = readme.read_bytes().decode("utf-8")
            expected = update_readme(source, counts, lang)
        except (OSError, ValueError) as exc:
            print(f"ERROR: {readme.name}: {exc}", file=sys.stderr)
            return 1
        if source != expected:
            changes[readme] = expected

        register = ROOT / f"ASSET_PROVENANCE{suffix}.md"
        expected = make_document(items, lang)
        if not register.exists() or register.read_text(encoding="utf-8") != expected:
            changes[register] = expected

    if args.check and changes:
        print("ERROR: Outdated generated content: " + ", ".join(path.name for path in changes), file=sys.stderr)
        print('Run: python3 tools/generate_provenance.py', file=sys.stderr)
        return 1
    for path, expected in changes.items():
        path.write_bytes(expected.encode("utf-8"))
        print(f"Updated {path.name}")
    print(f"Asset registers and README counts {'are up to date' if args.check else 'generated'} ({len(items)} assets).")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

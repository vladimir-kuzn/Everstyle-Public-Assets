# Формат ассетов Everstyle Public Collection

[English](ASSET_FORMAT.en.md)

Здесь описаны соглашения по хранению ресурсов, используемые в текущей коллекции. Это **не полная спецификация форматов Minecraft Bedrock** и не гарантия, что рендерер поддерживает все возможные их возможности.

## Манифесты

Каждый ассет имеет манифест `<ASSET_ID>.json` и одноимённую папку ресурсов:

```text
cosmetics/HAT/WOVEN_STRAW_HAT.json
cosmetics/HAT/WOVEN_STRAW_HAT/geometry.steve.json
cosmetics/HAT/WOVEN_STRAW_HAT/texture.png
```

| Поле | Назначение |
| --- | --- |
| `id` | Стабильный идентификатор, совпадающий с именем файла манифеста без `.json` |
| `slot` | Слот экипировки (например, `HAT`) |
| `names` | Локализованные названия (`en_us`, при наличии `ru_ru` и другие) |
| `categories` | Обязательный ID категории. Категория может отличаться от слота и имени директории. |
| `resources` | Объект ресурсов: ключ — тип/имя ресурса, значение — объект с `path` и `hash` |
| `attribution` | Автор, оригинальное название, URL источника, лицензия и описание изменений (см. ниже) |

Сокращённый пример (хеш нужно заменить и указать остальные необходимые ресурсы):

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
      "hash": "<64 символа SHA-256 в нижнем регистре, шестнадцатерично>"
    }
  }
}
```

**Разрешение путей:** каждый `resources[*].path` вычисляется относительно **директории манифеста**, а не корня репозитория. Путь должен оставаться внутри папки `<ASSET_ID>/`. Абсолютные пути и сегменты `..` запрещены.

**Контрольные суммы:** поле `hash` должно содержать SHA-256 исходных байтов файла в виде 64 строчных шестнадцатеричных символов. Даже форматирование JSON меняет его хеш.

**Атрибуция:** объект `attribution` обязателен для публикуемых косметических ассетов. `original_name` — точное имя первоисточника, `creator` — публичное имя автора, `source_url` — исходная страница. В `license.id` указывается SPDX-идентификатор (например, `CC-BY-4.0`), в `license.url` — полный текст лицензии. `changes.en_us` и `changes.ru_ru` фиксируют, что было изменено при адаптации; при необходимости можно добавить локализованный `notice` с оговорками источника.

**Генерация реестра:** `python3 tools/generate_provenance.py` создаёт оба `ASSET_PROVENANCE*.md`; `--check` проверяет их актуальность. Программа не обращается к внешним сайтам. Для отображения сведений в моде используется тот же объект `attribution`.

## Ресурсы косметики

| Файл | Назначение |
| --- | --- |
| `geometry.steve.json` | Геометрия Bedrock `1.12.0` для Steve |
| `geometry.alex.json` | Необязательная модель для Alex |
| `texture.png` | Текстура |
| `skin_mask.steve.png`, `skin_mask.alex.png` | Необязательные маски скина |
| `settings.json` | Необязательная конфигурация конкретного ассета |

В качестве примера, категории `FULL_BODY` и `OUTERWEAR` могут обозначать разные вещи: `slot` — место экипировки, а `categories` — семантическую классификацию. Поэтому валидатор не требует их совпадения.

Указывайте ID категории с точным регистром и без пробелов по краям.
Допустимы `ADVANCED`, `ARMS`, `BACK`, `BASIC`, `DANCE`, `EARS`, `FACE`, `HAIR`,
`HAT`, `HEAD`, `MOVEMENT`, `OUTERWEAR`, `PANTS`, `PARTICLES`, `PETS`, `SHOES`,
`SHOULDERS`, `TOP` и `WINGS`. Для поясного предмета можно указать
`"slot": "SKIRT"` и `"categories": "PANTS"`.

## Форматы для будущего расширения

При работе с эмоциями встречаются `animations.json` (Bedrock Animation `1.8.0` и проектные `triggers`), `particles/*.particle.json` (Bedrock Particle JSON `1.10.0`), `sounds/sound_definitions.json` и `sounds/*.ogg`. Также могут использоваться `emissive.png` и `variants/<name>/texture.png`.

## Контрольный список

- `id`, имя манифеста и папка ресурсов согласованы.
- Все JSON-файлы корректны.
- Ресурсы находятся внутри папки своего ассета.
- Все указанные файлы существуют и соответствуют SHA-256.
- Геометрия корректно отображается на Steve и Alex, если предусмотрены обе модели.
- UV-стороны, pivots, вложенные bones и анимации соответствуют исходной модели.
- Партиклы и звуки (если используются) работают как в игре, так и в превью.
- В `attribution` указаны первоисточник, автор, лицензия и изменения; условия распространения проверены перед публикацией.

Основная проверка: `python3 tools/validate_collection.py`. Контроль актуальности реестра: `python3 tools/generate_provenance.py --check`.

См. также [правила участия](../CONTRIBUTING.md) и [реестр происхождения](../ASSET_PROVENANCE.md).

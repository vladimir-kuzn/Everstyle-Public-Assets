"""Regression tests for the public collection file contract."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from validate_collection import validate


class CollectionValidationTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "cosmetics").mkdir()

    def asset(self, identifier="HAT_TEST", group="cosmetics"):
        folder = self.root / group / identifier
        folder.mkdir(parents=True)
        data = {
            "schemaVersion": 1, "id": identifier,
            "type": "HAT" if group == "cosmetics" else "EMOTE_BASIC",
            "names": {"en_us": "Test"},
            "attribution": {
                "original_name": "Test", "creator": "Test",
                "source_url": "https://example.com/model",
                "license": {"id": "CC-BY-4.0", "url": "https://creativecommons.org/licenses/by/4.0/"},
                "changes": {"en_us": "Test", "ru_ru": "Test"},
            },
        }
        self.write(folder, data)
        (folder / "geometry.steve.json").write_text("{}")
        if group == "cosmetics":
            (folder / "texture.png").write_bytes(b"fixture")
        else:
            (folder / "animations.json").write_text("{}")
        return folder, data

    @staticmethod
    def write(folder, data):
        (folder / "manifest.json").write_text(json.dumps(data))

    def result(self, expected, diagnostic=""):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            self.assertEqual(validate(self.root), expected, stdout.getvalue() + stderr.getvalue())
        self.assertIn(diagnostic, stdout.getvalue() + stderr.getvalue())

    def test_cosmetics_only_and_emotes_discovered(self):
        self.asset()
        self.result(0, "1 cosmetics, 0 emotes")
        self.asset("DANCE", "emotes")
        self.result(0, "1 cosmetics, 1 emotes")

    def test_named_variants_require_manifest(self):
        folder, data = self.asset()
        (folder / "texture.png").unlink()
        variants = folder / "variants" / "BLUE"
        variants.mkdir(parents=True)
        (variants / "texture.png").write_bytes(b"fixture")
        self.result(1, "variant directories require manifest.variants")
        self.write(folder, dict(data, variants=[{"id": "BLUE", "color": "#71B8E3"}]))
        self.result(0, "2 discovered resources")
        self.write(folder, dict(data, variants=[{"id": "RED"}]))
        self.result(1, "missing texture for configured variant")
        self.write(folder, dict(data, variants=[{"id": "BLUE"}]))
        (variants.parent / "EXTRA").mkdir()
        self.result(1, "variant directories must exactly match manifest.variants")

    def test_variant_limit(self):
        folder, data = self.asset()
        (folder / "texture.png").unlink()
        names = ["blue", "amber", "crimson", "emerald", "rose", "sixth"]
        for name in names:
            directory = folder / "variants" / name
            directory.mkdir(parents=True)
            (directory / "texture.png").write_bytes(b"fixture")
        self.write(folder, dict(data, variants=[{"id": name} for name in names]))
        self.result(1, "asset variant limit exceeded (maximum 5)")
        (folder / "variants/sixth/texture.png").unlink()
        (folder / "variants/sixth").rmdir()
        self.write(folder, dict(data, variants=[{"id": name} for name in names[:5]]))
        self.result(0)

    def test_mixed_textures_and_invalid_variants(self):
        folder, data = self.asset()
        v = folder / "variants/blue"
        v.mkdir(parents=True)
        (v / "texture.png").write_bytes(b"fixture")
        valid = [{"id": "blue", "color": "#71b8e3"}]
        self.write(folder, dict(data, variants=valid))
        self.result(1, "named variants cannot use root")
        (folder / "texture.png").unlink()
        (folder / "emissive.png").write_bytes(b"fixture")
        self.result(1, "named variants cannot use root")
        (folder / "emissive.png").unlink()
        self.result(0)
        for variants, diagnostic in [
            ([], "nonempty array"),
            ([{"id": "blue"}, {"id": "blue"}], "duplicate variant ID"),
            ([{"id": "blue", "color": 0}], "invalid variant color"),
            ([{"id": "blue", "color": "#123"}], "invalid variant color"),
            ([{"id": ""}], "invalid variant ID"),
        ]:
            with self.subTest(variants=variants):
                self.write(folder, dict(data, variants=variants))
                self.result(1, diagnostic)

    def test_settings_in_manifest_only(self):
        folder, data = self.asset()
        self.write(folder, dict(data, settings=[{"type": "ARMOR_HANDLING", "data": {"head": True}}]))
        self.result(0)
        (folder / "settings.json").write_text("[]")
        self.result(1, "standalone settings.json")
        (folder / "settings.json").unlink()
        self.write(folder, dict(data, settings=[{"type": "VARIANTS", "enabled": False, "data": {}}]))
        self.result(1, "VARIANTS setting is not supported")

    def test_emotes_cannot_declare_variants(self):
        self.asset()
        folder, data = self.asset("DANCE", "emotes")
        self.write(folder, dict(data, variants=[{"id": "blue"}]))
        self.result(1, "emotes do not support texture variants")

    def test_legacy_manifest_fields_rejected(self):
        folder, data = self.asset()
        for key in ("resources", "slot", "category", "categories"):
            with self.subTest(key=key):
                self.write(folder, dict(data, **{key: {}}))
                self.result(1, f"unsupported manifest field: {key}")

    def test_type_is_required_and_matches_branch(self):
        folder, data = self.asset()
        for invalid in (None, [], "hat", "EMOTE_DANCE", "UNKNOWN"):
            with self.subTest(invalid=invalid):
                self.write(folder, dict(data, type=invalid))
                self.result(1, "invalid type for cosmetics/")
        self.write(folder, dict(data, type="HAIR"))
        self.result(0)
        emote, data = self.asset("DANCE", "emotes")
        self.write(emote, dict(data, type="HAT"))
        self.result(1, "invalid type for emotes/")
        self.write(emote, dict(data, type="EMOTE_DANCE"))
        self.result(0)

    def test_old_sibling_layout_rejected(self):
        folder = self.root / "cosmetics" / "HAT"
        folder.mkdir()
        (folder / "OLD.json").write_text("{}")
        self.result(1, "missing or invalid manifest.json")

    def test_wrong_version_and_id_rejected(self):
        folder, data = self.asset()
        for version in (True, "1", 2, 1.0, None):
            with self.subTest(version=version):
                self.write(folder, dict(data, schemaVersion=version))
                self.result(1, "schemaVersion must be integer 1")
        self.write(folder, dict(data, id="OTHER"))
        self.result(1, "id must match")

    def test_duplicate_id_across_branches(self):
        self.asset("SAME")
        self.asset("SAME", "emotes")
        self.result(1, "duplicate asset ID")

    def test_required_resources(self):
        folder, _ = self.asset()
        (folder / "geometry.steve.json").unlink()
        self.result(1, "missing geometry.steve.json")

    def test_emotes_require_animations(self):
        self.asset()
        folder, _ = self.asset("DANCE", "emotes")
        (folder / "animations.json").unlink()
        self.result(1, "missing animations.json")

    def test_symlink_resource_rejected(self):
        folder, _ = self.asset()
        texture = folder / "texture.png"
        texture.unlink()
        texture.symlink_to(folder / "geometry.steve.json")
        self.result(1, "symbolic links")

    def test_malformed_json_rejected(self):
        folder, _ = self.asset()
        (folder / "geometry.steve.json").write_text('{"a":1,"a":2}')
        self.result(1, "Duplicate JSON property")

    def test_attribution_remains_required(self):
        folder, data = self.asset()
        del data["attribution"]
        self.write(folder, data)
        self.result(1, "attribution must be an object")


if __name__ == "__main__":
    unittest.main()

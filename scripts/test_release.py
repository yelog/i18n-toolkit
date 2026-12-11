import io
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from release import release_metadata, validate_archive


class ReleaseMetadataTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.properties = self.root / "gradle.properties"
        self.properties.write_text("pluginVersion = 1.2.3\n", encoding="utf-8")
        self.changelog = self.root / "CHANGELOG.md"

    def test_extracts_only_the_requested_markdown(self):
        notes = '### Fixed\n\n- Preserve `$HOME`, "$(literal)" and 中文.\n'
        self.changelog.write_text(
            f"## [Unreleased]\n- Later\n\n## 1.2.3\n\n{notes}\n## 1.2.2\n- Older",
            encoding="utf-8",
        )
        self.assertEqual(("1.2.3", notes), release_metadata(self.root, "v1.2.3"))

    def test_accepts_a_historical_tag_and_changelog_ending_without_a_newline(self):
        self.changelog.write_text("## 1.2.3\n\n- Last line", encoding="utf-8")
        self.assertEqual(("1.2.3", "- Last line\n"), release_metadata(self.root, "1.2.3"))

    def test_accepts_prerelease(self):
        self.properties.write_text("pluginVersion = 1.2.3-rc.1\n", encoding="utf-8")
        self.changelog.write_text("## 1.2.3-rc.1\n- Preview\n", encoding="utf-8")
        self.assertEqual(("1.2.3-rc.1", "- Preview\n"), release_metadata(self.root, "v1.2.3-rc.1"))

    def test_rejects_invalid_tags(self):
        for tag in ("main", "v1.2", "v01.2.3", "v1.2.3/branch", "v1.2.3-rc.01"):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                release_metadata(self.root, tag)

    def test_requires_a_single_matching_plugin_version(self):
        for properties in ("", "pluginVersion = 1.2.2", "pluginVersion=1.2.3\npluginVersion=1.2.3"):
            self.properties.write_text(properties, encoding="utf-8")
            with self.subTest(properties=properties), self.assertRaisesRegex(ValueError, "pluginVersion"):
                release_metadata(self.root, "v1.2.3")

    def test_rejects_missing_empty_or_duplicate_changelog_sections(self):
        for notes in (
            "## 1.2.30\n- Other",
            "## 1.2.3\n\n## 1.2.2\n- Old",
            "## 1.2.3\n- A\n## 1.2.3\n- B",
            "## 1.2.3\n- A\n## 1.2.3",
        ):
            self.changelog.write_text(notes, encoding="utf-8")
            with self.subTest(notes=notes), self.assertRaisesRegex(ValueError, "CHANGELOG"):
                release_metadata(self.root, "v1.2.3")


class ReleaseArchiveTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.archive = Path(directory.name) / "i18n-toolkit-1.2.3.zip"

    def build_archive(
        self,
        paths=("i18n-toolkit/lib/plugin.jar",),
        plugin_id="com.github.yelog.i18ntoolkit",
        version="1.2.3",
        notes="<ul><li>New</li></ul>",
    ):
        jar_bytes = io.BytesIO()
        with ZipFile(jar_bytes, "w") as jar:
            jar.writestr(
                "META-INF/plugin.xml",
                f"<idea-plugin><id>{plugin_id}</id><version>{version}</version>"
                f"<change-notes><![CDATA[{notes}]]></change-notes></idea-plugin>",
            )
        with ZipFile(self.archive, "w") as distribution:
            for path in paths:
                distribution.writestr(path, jar_bytes.getvalue())

    def test_accepts_installable_archive(self):
        self.build_archive()
        validate_archive(self.archive, "1.2.3")

    def test_rejects_wrong_version_or_missing_notes(self):
        for metadata in ({"version": "1.2.2"}, {"notes": ""}):
            self.build_archive(**metadata)
            with self.subTest(metadata=metadata), self.assertRaises(ValueError):
                validate_archive(self.archive, "1.2.3")

    def test_requires_one_matching_descriptor_in_the_plugin_lib_directory(self):
        for metadata in (
            {"paths": ("lib/plugin.jar",)},
            {"paths": ("i18n-toolkit/lib/nested/plugin.jar",)},
            {"paths": ("i18n-toolkit/lib/a.jar", "i18n-toolkit/lib/b.jar")},
            {"plugin_id": "another.plugin"},
        ):
            self.build_archive(**metadata)
            with self.subTest(metadata=metadata), self.assertRaisesRegex(ValueError, "descriptor"):
                validate_archive(self.archive, "1.2.3")

    def test_rejects_renamed_archive(self):
        self.build_archive()
        renamed = self.archive.rename(self.archive.with_name("plugin.zip"))
        with self.assertRaisesRegex(ValueError, "i18n-toolkit-1.2.3.zip"):
            validate_archive(renamed, "1.2.3")


if __name__ == "__main__":
    unittest.main()

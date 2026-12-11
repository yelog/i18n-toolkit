#!/usr/bin/env python3
"""Check a release tag, extract its changelog, and validate the installable plugin ZIP."""

import argparse
import io
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import BadZipFile, ZipFile


PLUGIN_ID = "com.github.yelog.i18ntoolkit"
VERSION_PATTERN = re.compile(
    r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
    r"(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
)


def release_metadata(root: Path, tag: str) -> tuple[str, str]:
    version = tag.removeprefix("v")  # Historical tags can lack the v prefix.
    if not VERSION_PATTERN.fullmatch(version):
        raise ValueError(f"Invalid version tag {tag!r}. Expected X.Y.Z with an optional v prefix and prerelease suffix")
    for identifier in version.partition("-")[2].split("."):
        if identifier.isdigit() and len(identifier) > 1 and identifier.startswith("0"):
            raise ValueError("Numeric prerelease identifiers must not have leading zeros")

    properties = (root / "gradle.properties").read_text(encoding="utf-8")
    versions = re.findall(r"^[ \t]*pluginVersion[ \t]*=[ \t]*(.*?)[ \t]*$", properties, re.MULTILINE)
    if versions != [version]:
        raise ValueError(f"Tag {tag} must match the single pluginVersion in gradle.properties (found {versions})")

    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    sections = re.findall(
        rf"^## {re.escape(version)}[ \t]*(?:\n|\Z)(.*?)(?=^##[ \t]+|\Z)",
        changelog,
        re.MULTILINE | re.DOTALL,
    )
    if len(sections) != 1 or not sections[0].strip():
        raise ValueError(f"CHANGELOG.md must contain exactly one nonempty '## {version}' section")
    return version, sections[0].strip("\n") + "\n"


def validate_archive(archive: Path, version: str) -> None:
    expected_name = f"i18n-toolkit-{version}.zip"
    if archive.name != expected_name:
        raise ValueError(f"Expected archive {expected_name}, got {archive.name}")

    descriptors = []
    with ZipFile(archive) as distribution:
        for entry in distribution.infolist():
            if not re.fullmatch(r"i18n-toolkit/lib/[^/]+\.jar", entry.filename):
                continue
            with ZipFile(io.BytesIO(distribution.read(entry))) as jar:
                if "META-INF/plugin.xml" in jar.namelist():
                    descriptor = ET.fromstring(jar.read("META-INF/plugin.xml"))
                    if descriptor.findtext("id") == PLUGIN_ID:
                        descriptors.append(descriptor)
    if len(descriptors) != 1:
        raise ValueError(f"Expected one {PLUGIN_ID} plugin descriptor under i18n-toolkit/lib/")
    descriptor = descriptors[0]
    if descriptor.findtext("version") != version:
        raise ValueError(f"Packaged plugin version must match {version}")
    if not (descriptor.findtext("change-notes") or "").strip():
        raise ValueError("Packaged plugin is missing change notes")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Tagged repository (default: current directory)")
    parser.add_argument("--tag", required=True)
    parser.add_argument("--notes-file", type=Path, help="Write the Markdown notes for this version")
    parser.add_argument("--archive", type=Path, help="Also check the built distribution ZIP")
    args = parser.parse_args()
    try:
        version, notes = release_metadata(args.root, args.tag)
        if args.archive:
            validate_archive(args.archive, version)
        if args.notes_file:
            args.notes_file.parent.mkdir(parents=True, exist_ok=True)
            args.notes_file.write_text(notes, encoding="utf-8")
    except (ValueError, OSError, BadZipFile, ET.ParseError) as error:
        print(f"Release validation failed: {error}", file=sys.stderr)
        return 1
    print(f"Validated release {args.tag} (pluginVersion {version})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

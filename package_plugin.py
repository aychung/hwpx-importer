#!/usr/bin/env python3
"""Build the Sigil plugin ZIP into dist/."""

from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parent
DIST_DIR = ROOT / "dist"
MANIFEST = ROOT / "plugin.xml"
REQUIRED_FILES = (
    "plugin.py",
    "plugin.xml",
    "plugin.png",
)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Package this Sigil plugin as an installable ZIP."
    )
    parser.add_argument(
        "--dist-dir",
        default=DIST_DIR,
        type=Path,
        help="Directory for the generated ZIP. Defaults to ./dist.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite an existing ZIP with the same name.",
    )
    args = parser.parse_args()

    plugin_name, version = read_plugin_metadata(MANIFEST)
    archive_name = f"{safe_filename(plugin_name)}_v{safe_filename(version)}.zip"
    dist_dir = args.dist_dir.resolve()
    archive_path = dist_dir / archive_name

    validate_required_files()
    dist_dir.mkdir(parents=True, exist_ok=True)

    if archive_path.exists() and not args.force:
        raise SystemExit(
            f"{archive_path} already exists. Re-run with --force to replace it."
        )

    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for filename in REQUIRED_FILES:
            source_path = ROOT / filename
            zf.write(source_path, f"{plugin_name}/{filename}")

    print(f"Wrote {archive_path}")
    return 0


def read_plugin_metadata(manifest_path: Path) -> tuple[str, str]:
    try:
        root = ET.parse(manifest_path).getroot()
    except ET.ParseError as exc:
        raise SystemExit(f"Could not parse {manifest_path}: {exc}") from exc

    name = read_required_text(root, "name")
    version = read_required_text(root, "version")
    return name, version


def read_required_text(root: ET.Element, tag: str) -> str:
    elem = root.find(tag)
    if elem is None or not elem.text or not elem.text.strip():
        raise SystemExit(f"plugin.xml is missing required <{tag}> text.")
    return elem.text.strip()


def validate_required_files() -> None:
    missing = [filename for filename in REQUIRED_FILES if not (ROOT / filename).is_file()]
    if missing:
        missing_text = ", ".join(missing)
        raise SystemExit(f"Missing required plugin file(s): {missing_text}")


def safe_filename(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "-", value.strip())
    return cleaned.strip("-") or "plugin"


if __name__ == "__main__":
    raise SystemExit(main())

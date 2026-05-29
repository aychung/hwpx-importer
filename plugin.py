#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
HWPXImport for Sigil

Imports a .hwpx file into the current EPUB as XHTML.

Scope:
- Extracts text from Contents/section*.xml
- Converts text paragraphs to <p class="text">
- Converts empty paragraphs and line breaks to <br/>
- Adds one XHTML file to Sigil
- Inserts that file at the end of the EPUB spine

Limitations:
- Basic text import only
- Does not yet preserve styles, tables, images, footnotes, page breaks, or ruby
"""

import html
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path


XHTML_MIME = "application/xhtml+xml"


def run(bk):
    """
    Sigil edit plugin entry point.
    Sigil calls this function and passes a BookContainer instance.
    """
    try:
        hwpx_path = choose_hwpx_file()
        if not hwpx_path:
            print("No HWPX file selected.")
            return 0

        title, body_html = convert_hwpx_to_body_html(hwpx_path)

        xhtml = build_xhtml_document(title=title, body_html=body_html)
        basename = unique_basename(bk, "Text/hwpx_import.xhtml")
        manifest_id = unique_manifest_id(bk, "hwpx_import")

        bk.addfile(
            manifest_id,
            basename,
            xhtml,
            XHTML_MIME
        )

        # Append to spine.
        bk.spine_insert_before(-1, manifest_id, "yes")

        print("Imported HWPX:", hwpx_path)
        print("Added XHTML:", basename)
        return 0

    except Exception as exc:
        print("HWPXImport failed:", str(exc), file=sys.stderr)
        return -1


def choose_hwpx_file():
    """
    Opens a file picker. Uses Qt first, then Tkinter, then console fallback.
    Sigil may run with PySide6, PyQt5, or an external Python.
    """
    # Qt: PySide6
    try:
        from PySide6.QtWidgets import QApplication, QFileDialog
        app = QApplication.instance() or QApplication([])
        path, _ = QFileDialog.getOpenFileName(
            None,
            "Select HWPX file",
            "",
            "HWPX files (*.hwpx);;All files (*)"
        )
        return path
    except Exception:
        pass

    # Qt: PyQt5
    try:
        from PyQt5.QtWidgets import QApplication, QFileDialog
        app = QApplication.instance() or QApplication([])
        path, _ = QFileDialog.getOpenFileName(
            None,
            "Select HWPX file",
            "",
            "HWPX files (*.hwpx);;All files (*)"
        )
        return path
    except Exception:
        pass

    # Tkinter fallback
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        path = filedialog.askopenfilename(
            title="Select HWPX file",
            filetypes=[("HWPX files", "*.hwpx"), ("All files", "*.*")]
        )
        root.destroy()
        return path
    except Exception:
        pass

    # Last resort
    return input("Path to .hwpx file: ").strip().strip('"')


def convert_hwpx_to_body_html(hwpx_path):
    """
    Converts a HWPX ZIP package into a tuple:
        (title, body_html)
    """
    hwpx_path = Path(hwpx_path)
    if not hwpx_path.exists():
        raise FileNotFoundError(hwpx_path)

    if hwpx_path.suffix.lower() != ".hwpx":
        raise ValueError("Selected file does not have a .hwpx extension.")

    with zipfile.ZipFile(hwpx_path, "r") as zf:
        names = zf.namelist()

        section_names = find_section_files(names)
        if not section_names:
            raise ValueError("No Contents/section*.xml files found in HWPX.")

        title = read_title_from_content_hpf(zf) or hwpx_path.stem

        paragraphs = []
        for section_name in section_names:
            xml_bytes = zf.read(section_name)
            paragraphs.extend(extract_paragraphs_from_section(xml_bytes))

    if not paragraphs:
        body_html = render_text_block("")
    else:
        body_html = "\n".join(paragraphs)

    return title, body_html


def find_section_files(names):
    """
    Finds HWPX body section files in reading order.
    Typical names:
        Contents/section0.xml
        Contents/section1.xml
    """
    section_re = re.compile(r"^Contents/section(\d+)\.xml$", re.IGNORECASE)

    found = []
    for name in names:
        m = section_re.match(name)
        if m:
            found.append((int(m.group(1)), name))

    found.sort(key=lambda item: item[0])
    return [name for _, name in found]


def read_title_from_content_hpf(zf):
    """
    Best-effort title extraction from Contents/content.hpf.
    HWPX uses an OPF-like package file.
    """
    try:
        data = zf.read("Contents/content.hpf")
    except KeyError:
        return None

    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return None

    for elem in root.iter():
        local = strip_ns(elem.tag).lower()
        if local == "title" and elem.text and elem.text.strip():
            return elem.text.strip()

    return None


def extract_paragraphs_from_section(xml_bytes):
    """
    Extracts paragraphs from one section XML file.

    This handles the common HWPX structure:
        hp:p
          hp:run
            hp:t

    It also handles line break-like elements with a <br/>.
    """
    root = ET.fromstring(xml_bytes)

    paragraphs = []
    for p in iter_local(root, "p"):
        parts = []
        collect_inline_text(p, parts)
        paragraph_html = "".join(parts)
        paragraphs.append(render_text_block(paragraph_html))

    return paragraphs


def render_text_block(inline_html):
    """
    Applies the same tag conversion rule used by the JS text converter:
    empty lines become <br/>, non-empty lines become <p class="text">.
    """
    if not inline_html:
        return "<br/>"

    return f'<p class="text">\n{inline_html}\n</p>'


def collect_inline_text(elem, parts):
    """
    Recursively collects text from a paragraph, preserving rough line breaks.
    """
    local = strip_ns(elem.tag).lower()

    if local == "t":
        if elem.text:
            parts.append(html.escape(elem.text))
        return

    # Common HWPX-ish break controls. This is intentionally permissive.
    if local in {
        "linebreak",
        "linebreakforprinting",
        "br",
        "colbreak",
    }:
        parts.append("<br/>")
        return

    # Page/column breaks are not great in EPUB body text; preserve as simple break.
    if local in {
        "pagebreak",
        "pagebreakforprinting",
    }:
        parts.append('<br class="pagebreak"/>')
        return

    for child in list(elem):
        collect_inline_text(child, parts)

        # Preserve meaningful child tail text, but ignore XML formatting whitespace.
        if child.tail and child.tail.strip():
            parts.append(html.escape(child.tail))


def build_xhtml_document(title, body_html):
    """
    Creates EPUB-compatible XHTML.
    """
    safe_title = html.escape(title or "Imported HWPX")

    return f'''<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" lang="ko" xml:lang="ko">
<head>
  <title>{safe_title}</title>
  <meta charset="utf-8"/>
</head>
<body>
<section class="hwpx-import">
  <h1>{safe_title}</h1>
{body_html}
</section>
</body>
</html>
'''


def strip_ns(tag):
    """
    Converts '{namespace}tag' to 'tag'.
    """
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def iter_local(root, local_name):
    """
    Iterates all XML elements whose local name matches.
    """
    for elem in root.iter():
        if strip_ns(elem.tag) == local_name:
            yield elem


def unique_manifest_id(bk, base):
    """
    Produces a manifest id that does not collide with existing manifest ids.
    """
    existing = set()
    try:
        for item_id, _href, _mime in bk.manifest_iter():
            existing.add(item_id)
    except Exception:
        pass

    candidate = base
    index = 1
    while candidate in existing:
        index += 1
        candidate = f"{base}_{index}"

    return candidate


def unique_basename(bk, base_href):
    """
    Produces a book href/basename that does not collide.
    Sigil's addfile basename can include a folder such as Text/foo.xhtml.
    """
    existing_hrefs = set()
    try:
        for _item_id, href, _mime in bk.manifest_iter():
            existing_hrefs.add(href)
    except Exception:
        pass

    folder, filename = os.path.split(base_href)
    stem, ext = os.path.splitext(filename)

    candidate = base_href
    index = 1
    while candidate in existing_hrefs:
        index += 1
        candidate = os.path.join(folder, f"{stem}_{index}{ext}").replace("\\", "/")

    return candidate


def main():
    """
    Allows command-line testing outside Sigil:
        python plugin.py input.hwpx > output.xhtml
    """
    if len(sys.argv) < 2:
        print("Usage: python plugin.py input.hwpx > output.xhtml", file=sys.stderr)
        return 2

    title, body_html = convert_hwpx_to_body_html(sys.argv[1])
    print(build_xhtml_document(title, body_html))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

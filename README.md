# HWPX Importer for Sigil

HWPX Importer is a Sigil edit plugin for bringing Korean HWPX manuscript
content into the current EPUB. Its design goal is to produce EPUB content
formatted in a reading style similar to a Naver Series web novel.

## Current Status

The current `0.0.1` implementation provides the basic import path:

- Opens a `.hwpx` file selected by the user.
- Reads `Contents/section*.xml` from the HWPX ZIP package in section order.
- Converts HWPX paragraphs to XHTML `<p>` elements.
- Preserves recognized line and page breaks as simple `<br/>` elements.
- Uses the HWPX title, when available, for the generated document title.
- Adds one XHTML file to the open EPUB and appends it to the spine.

The Naver Series-inspired presentation is a target of the project, not yet
fully implemented. The generated XHTML currently has a
`<section class="hwpx-import">` wrapper but does not add an EPUB stylesheet.

## Limitations

The importer currently performs text-focused conversion only. It does not
preserve:

- Original HWPX fonts, paragraph styles, indentation, or alignment.
- Images, tables, footnotes, ruby text, or other rich document structures.
- Exact page or column layout.
- Naver Series-specific typography or spacing rules.

## Requirements

- [Sigil](https://sigil-ebook.com/) with edit plugin support.
- Python support as configured by Sigil.

Sigil's plugin API uses `<engine>python3.4</engine>` to designate its Python
3.4-or-later plugin engine; it is not a request to use Python 3.4 exactly. This
plugin's use of f-strings means that its practical runtime requirement is
Python 3.6 or later.

## Install In Sigil

Create a ZIP archive containing a plugin directory named `HWPX-Importer`, with
these files at that directory's root:

```text
HWPX-Importer/
  plugin.py
  plugin.xml
  plugin.png
```

From this repository, run:

```bash
python3 package_plugin.py
```

The script writes `dist/HWPX-Importer_v0.0.1.zip`, using the plugin name and
version from `plugin.xml`. To replace an existing archive, run:

```bash
python3 package_plugin.py --force
```

In Sigil, install the generated ZIP using the plugin management interface, then
open the EPUB that should receive imported content.

## Usage

1. Open an EPUB in Sigil.
2. Run the `HWPX-Importer` edit plugin.
3. Select an `.hwpx` manuscript file.
4. Review the newly added `Text/hwpx_import.xhtml` content in the EPUB.

If a file with that name already exists, the plugin selects a unique filename
such as `Text/hwpx_import_2.xhtml`.

## Command-Line Conversion

The conversion layer can be exercised without Sigil:

```bash
python3 plugin.py input.hwpx > output.xhtml
```

This writes the generated XHTML to standard output. It is useful for examining
text extraction before testing insertion into an EPUB.

## Project Files

| File | Purpose |
| --- | --- |
| `plugin.py` | Sigil entry point and HWPX-to-XHTML conversion logic. |
| `plugin.xml` | Sigil plugin manifest. |
| `plugin.png` | Plugin icon. |
| `package_plugin.py` | Builds the installable Sigil plugin ZIP in `dist/`. |

## Development Direction

The next presentation-focused work should define the XHTML structure and CSS
used for web-novel chapters, including paragraph spacing, first-line handling,
chapter headings, and any scene-break conventions. Since visual styles may be
protected branding or product behavior, implementations should aim for a
readable web-novel-inspired EPUB style rather than claiming an exact copy of
Naver Series rendering.

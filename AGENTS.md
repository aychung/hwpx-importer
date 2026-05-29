# AGENTS.md

## Project Scope

This repository implements `HWPX-Importer`, a Sigil edit plugin. The intended
workflow is:

1. Select a Korean `.hwpx` manuscript.
2. Extract its readable content.
3. Insert EPUB-compatible XHTML into the currently open Sigil book.
4. Evolve the output toward a web-novel reading style inspired by Naver Series.

Keep target styling and implemented behavior separate in code and
documentation. At present, the plugin imports basic text and line breaks but
does not provide the intended stylesheet or rich HWPX conversion.

## Repository Layout

- `plugin.py`: All current conversion logic and the Sigil `run(bk)` entry
  point.
- `plugin.xml`: Sigil plugin metadata.
- `plugin.png`: Plugin icon asset.
- `package_plugin.py`: Builds the installable plugin ZIP in `dist/`.
- `README.md`: User-facing setup, usage, limitations, and status.

## Engineering Guidelines

- Preserve EPUB-valid XHTML output and escape all imported user text.
- Treat HWPX input as an external ZIP/XML document: handle missing or malformed
  package content with clear failures rather than silent corruption.
- Keep conversion functions usable without Sigil so they can be tested from
  the command line.
- Avoid introducing third-party dependencies unless there is a concrete need;
  the plugin currently relies on the Python standard library and optional GUI
  bindings already available in its runtime.
- Keep Sigil `BookContainer` integration inside the plugin entry path. Parsing,
  XHTML generation, and future styling behavior should remain independently
  testable.
- Do not claim style preservation or Naver Series-compatible formatting until
  the generated XHTML/CSS actually implements and tests that behavior.

## Compatibility

Sigil's plugin API defines `<engine>python3.4</engine>` as its Python plugin
engine identifier and minimum supported interpreter requirement. Keep that
manifest value unless Sigil's API changes. Because `plugin.py` uses f-strings,
this plugin itself requires Python 3.6 or newer at runtime.

## Implementation Priorities

When extending the importer, prefer this order:

1. Add focused fixtures and automated tests for HWPX paragraph extraction and
   XHTML escaping.
2. Define stable chapter/document markup and a stylesheet attachment strategy
   for Sigil EPUB output.
3. Add supported HWPX features deliberately, such as scene breaks, emphasis,
   images, or footnotes, with fixture-backed tests.

## Verification

For documentation-only changes, inspect the rendered Markdown and confirm it
matches `plugin.py` and `plugin.xml`.

For conversion changes, run a command-line smoke test using a representative
HWPX fixture:

```bash
python3 plugin.py path/to/sample.hwpx > output.xhtml
```

Validate that the output parses as XHTML, preserves expected Korean text and
paragraph order, and escapes XML-sensitive characters. For Sigil integration
changes, package the plugin ZIP and test installation and import against a
disposable EPUB in Sigil.

## Packaging

The installable Sigil plugin archive should contain its files beneath a
top-level plugin directory whose name matches the plugin name:

```text
HWPX-Importer/
  plugin.py
  plugin.xml
  plugin.png
```

Use the packaging script to create the archive:

```bash
python3 package_plugin.py
```

Re-run with `--force` to replace an existing archive. Add documentation files
to a source or release archive only if they do not interfere with Sigil plugin
loading.

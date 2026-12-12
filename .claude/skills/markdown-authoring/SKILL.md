---
name: markdown-authoring
description: >-
  Authors Markdown documents, especially documents with equations, for reliable
  rendering in source editors and publication platforms. Use when creating or
  changing Markdown whose rendered form matters; do not use for plain text or
  formats with their own authoring workflow.
---

# Markdown Authoring

Write for the requested output and the renderers readers will use. Prefer the
smallest compatible Markdown and math notation that displays the intended
content. A successful parser or validator run does not establish that the
rendered layout or equation identity is correct.

## Authoring

- Keep prose, lists, and headings outside display-math blocks. Put a blank line
  before and after each `$$` display; use `$...$` for short inline math.
- Prefer common Markdown constructs over renderer-specific extensions unless
  the target platform requires one.
- In equations, prefer named LaTeX spacing and relation commands over escaped
  ASCII punctuation that Markdown preprocessing may alter. Use the project's
  documented compatibility rules when they exist.
- Keep code fences, links, lists, and math delimiters balanced. Do not place
  ordinary Markdown link or list syntax inside a display equation.
- Make the intended equation and its notation explicit; do not reformat math
  merely to satisfy a checker when a semantics-preserving form is available.

## Check the authored result

1. Preview the affected region in the primary editor or target renderer; inspect
   its layout and equation identity.
2. Use an existing normalizer or validator on the changed region when supported.
   Check the whole document when surrounding structure can affect the result;
   do not rerun unchanged fragments without a reason.
3. Correct actual layout or rendering problems and recheck only the affected
   region.
4. Report which renderer was inspected and any material limitation. Do not call
   mathematical validity, visual similarity, or a passing validator proof of
   the underlying scientific claim.

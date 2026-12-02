# CP061 — dialogue and subtitle layout, approved fonts retained

Run the five scripts from the existing private CP060 integration root, which
contains `tools-real`, `private-original`, `full-060`, `font-be-056` and
`sw050_export`. Copy these scripts there first. This source directory is not a
standalone ROM or save package.

1. `python build_layout_061.py`
2. `python verify_layout_061.py`
3. `python render_layout_061.py`
4. `python package_layout_061.py`

Do not run font builders. All four CP060 XF files are retained byte for byte.
The superseded smaller-font experiment was never installed or included here.

Only event/NPC dialogue, phase choices/notices and opening subtitles are
reflowed. Fixed item/help/menu grids remain untouched. Text widths use the
actual approved XF advances, with conservative reserves for dynamic tags.
Speech pages reserve the first native row for the overlapping name tab and
contain at most three body lines. Existing `<PG>` pages remain ordered; 146
additional native page boundaries handle longer localized speech. Four-line
paragraphs are balanced 2+2 instead of leaving a one-line last page.

Choice lines are 108 px, with a 124 px fallback and at most three rows.
Opening lyrics are limited to two 276 px rows; credit lines retain their
original four-line structure. One lyric is shortened without changing meaning.
Two malformed `<\nPG>` / `<\nCG>` tags inherited from the English source are
repaired. Voice paths, choices, variables, colors and all other tags keep their
order. Development placeholders and a conditional inline branch are preserved.

The comparison PNG is a static diagram rendered from real XF glyph bitmaps,
not a screenshot of a completed emulator/hardware test. No emulator or save is
opened or modified by this workflow. Do not claim gameplay verification.

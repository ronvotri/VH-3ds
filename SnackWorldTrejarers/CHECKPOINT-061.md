# Snack World — CP061: giữ font, sửa căn dòng

Date: 2026-12-03 (Asia/Saigon). Parent: CP060 (`fe07fda`).

The owner clarified that the font itself was approved and only wrapping and
alignment needed correction. This checkpoint keeps all four approved XF files,
all image payloads (including the title credit) and the existing `code.ips`.
No smaller-font candidate is included or installed.

- Reflowed 15,788 records in 1,654 CFG files.
- Read back all 32,067 localization records.
- Checked all selected payloads and 17,068 unselected ARC0 payloads.
- Reserved a native blank row below dialogue name tabs; wrapped choices and
  the opening song with separate width/row budgets.
- Preserved all words apart from one documented shortened lyric. Preserved
  existing control references, with 146 additional native `<PG>` page tags
  and two repairs of already-malformed English-source formatting tags.
- Retained fixed item/help/menu grids, boss names and the approved artwork.

Validation: typed CFG pointers, non-text fields, key/footer bytes, control-tag
order, selected/unselected archive payloads, font hashes and ZIP member hashes.
Static previews were inspected. Runtime and real-hardware verification are
**not performed**; the owner requested self-testing and no desktop control.

Delivery: `release/SnackWorld-VietHoa-VotriValley-CP061-Luma.zip`, cumulative,
with a short UTF-8 TXT guide. These complete local ARC0 files are not a public
binary delta patch. Original game data and the text edit dump stay local.

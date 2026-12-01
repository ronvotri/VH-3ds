# INTEGRATION 054 — real CFG pilot and XF glyph candidates

This milestone uses the locally supplied game binaries, not just synthetic fixtures.
The merged 32,067-ID dataset reproduces its pinned SHA-256 unchanged.
Both supplied CIA hashes match the original survey. Base Title ID: 00040000001C1800;
Update TMD version: 5264. No ROM, archive, XF binary, keys or source font is committed.

## Results

* 1,868/1,868 source CFG pools match the original manifest.
* Seven original pilot CFGs parse and serialize byte identically. Importing 123 rows
  (108 changed) passes pointer, label, attribute, key/footer and reparse checks.
* Original CFG footer padding is `00 FF FF FF FF FF FF` after the encoding fields;
  the older candidate assumed all zeros. Both explicitly recognized forms are checked.
* Exported `record_byte_offset` points to the TEXT_INFO tag, four bytes before its
  descriptor. This convention is now checked against actual binary fields.
* 1,867/1,868 full-source CFG files round-trip byte identically. Generic typed parsing
  identifies references for 3,419 changed rows missed by the initial pattern exporter.
  This does not import the full dataset or establish game compatibility.
* The remaining Update `chara_text.cfg.bin` reports 323 strings for 322 physical pool
  strings and has seven typed pointers to offset 6487 outside its 3803-byte pool.
  This is retained as a blocker, not accepted via a hash exception or relaxed bounds.
* All four original XF maps parse after correcting FNTC01 table descriptors to 0x1C.
  The font candidate adds 107 missing primary-map glyphs per XF, preserving every old
  map/metric and every old atlas pixel. Primary maps cover all pilot characters and
  required Vietnamese letters. The secondary ruby map is retained unchanged.
* 32 synthetic regression tests pass, separately from the real-file checks above.

## Run

Use separate extracted Base and Update roots. Supply NotoSans-SemiBold.ttf under
its SIL Open Font License; see the upstream Noto Sans distribution for the license.
Do not replace an original game font or distribute the original XF as a tool asset.

```sh
python -m unittest -v test_cfg_import test_xf_audit
python cfg_import.py --pilot /path/to/pilot_050.jsonl --base /path/to/base --update /path/to/update --output /new/pilot --write
python build_font_candidate.py --base /path/to/base --update /path/to/update --ttf /path/to/NotoSans-SemiBold.ttf --output /new/font-candidate
```

The image codec deliberately accepts only the observed IMGC00 RGB5551 variant.
It uses the existing native Level-5 LZ10 method for candidate tables/pixels and
validates decoded readback; compatibility must still be tested in the game.
The independent layout implementation was cross-checked with XFontEditor source:
https://github.com/onepiecefreak3/XFontEditor (not vendored).

## Pending; not a Beta

ARC0 repack and mount/Update precedence, emulator/console rendering, the full import,
Japanese text embedded in images, and title credit placement remain to be verified.
The required in-game credit is **Việt hóa bởi Votri Valley**, below the title.
The earlier POLISH 028 ZIP is still absent; do not invent its 173-ID delta.
The font previews are experimental raster/readback checks, not screenshots from a game.

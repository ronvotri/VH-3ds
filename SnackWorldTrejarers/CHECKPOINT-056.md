# CP056 — full text integration and image audit (2026-12-02)

Branch: `vh/snack-world-trejarers`. Preceding checkpoint: `d6a89210680eb44c63f30a7b351eb61c97cd0bfd`.

## User decisions

- The user approved the embedded Be Vietnam Pro font on 2026-12-02. Preserve that face, glyph appearance, mapping and metrics.
- The title credit replaces the existing "English Translation" strip: **Việt hóa bởi Votri Valley**.
- The user has only the two supplied English CIAs; a clean Japanese update is unavailable. Do not ask again without new evidence.
- The user controls gameplay testing. No computer-use inputs were issued during this integration step.

## Applied and checked

The canonical QA049/POLISH033 source remains byte-for-byte unchanged, SHA256 `59890d439ac893cd9de370e5e9c4fa38dabe2367f60c9cf74beaa2a30e71dab8`.

- Input: 32,067 records in 1,868 source/version CFG files.
- 1,867 CFG files / 31,745 records passed source-hash/string/reference/control-tag checks and parse/rebuild/readback. 28,225 string values changed. The 3,520 unchanged records include proper nouns, retained game terms, technical strings and placeholders; unchanged does not automatically mean a translation error.
- Added a separately recorded 24-ID UI correction overlay (Chat, Camera, ordinary status/style labels). Do not rewrite the handed-over JSONL or redo translations from scratch.
- Four fonts have full character coverage for the supplied dataset. Missing em/en dashes, Å, β and small-font hearts were appended. All previously approved glyph mappings, metrics and atlas pixels are asserted unchanged. Hearts are copied from the original normal font; β uses the already available OFL Noto Sans fallback. No shared/system font, extra CIA or Shared Font Tool is required by this resource implementation.
- Image pipeline: 13 manually specified UI archive/version files plus 51 additional atlas/version files; the latter contain 251 label placements. These include duplicate button states. Exact labels, confidence, bounds and source/candidate hashes are recorded. Runtime layout/appearance of all new images has not been approved.
- Final ARC0 repack: 1,490 Base and 425 Update payloads replaced. Every archive entry, selected and unselected, is read back. Original directory tables/name CRCs/order and unselected payload bytes are retained.
- The existing hash-guarded one-byte archive-path IPS is unchanged. No game logic or control flow was patched.
- 32 existing regression tests pass, in addition to the actual-binary checks above. These tests do not prove complete gameplay or console stability.

## Source file still blocked

`update/data/txt/ja/gamedata/chara/chara_text.cfg.bin`, SHA256 `f420ad7663093898530e08d88c2db66d01c7220f73cc065a29809beaa59085e1`:

- Header declares 323 physical strings but the original pool contains 322.
- Seven NOUN_INFO field-2 pointers have value 6,487 outside the 3,803-byte pool.
- The 322 handed-over records for this file remain unapplied; its entire original payload is retained. Do not convert those pointers to null, invent the missing string, exempt the hash, or weaken the importer checks.

Base names are handled independently. Keeping this Update source intact avoids introducing a guessed repair; it does not establish that the supplied English source is bug-free.

## Image audit and remaining work

Cataloged 3,360 image references / 3,025 unique source images. OCR scanned 3,023 unique source images. The two remaining 32px LA-format resources were separately inspected as stripe/rounded masks, with no visible text; their normal decoder support remains unimplemented.

The effective v3.2 audit resolves Update overrides by full archive filename, rather than counting superseded Base images as active. It contains 3,195 references and 2,959 unique images after the current patch. Patched UI assets were rescanned separately: 290 references. Original image hashes cannot be reused to claim that patched text was checked.

The conservative residual queue contains **429 images with possible remaining text**. This is a review queue, not proof that every detection is an untranslated label. It includes OCR mistakes on Vietnamese, retained names/logos and text genuinely still in Japanese or English. Groups include 145 nested menu atlases, 66 help images, 55 skill telops, 51 mini-name strips, plus banners, photo/event art and other images. OCR is not a full visual review, and the Chinese recognition model is unreliable for Japanese kana; do not translate its noisy output blindly.

Local `full-056/IMAGES_REQUIRING_REVIEW.jsonl` binds every candidate to source kind, archive/member, actual image hash, OCR text, boxes and confidence. `IMAGE_AUDIT_SUMMARY.json` records counts; `BLOCKED_FILES.json`, `UI_TEXT_FIXES.json`, `FONT_COVERAGE.json` and ARC0 reports preserve the technical audit.

**The localization is not complete.** Next work is visual/source-based treatment of this residual image queue, especially tutorial screenshots and Japanese text baked into skill/name images, followed by runtime validation of the full text patch. Do not mark CP056 as a fully translated/final community release.

## Local test delivery

`full-056/PRIVATE_LUMA_TEST/luma/titles/00040000001C1800/` contains the private test resource tree for the verified Base plus English v3.2 Update (TMD version 5264), with a short TXT guide and font licenses. It contains original game archive content and must not be uploaded as a public full-ROM asset bundle; a future public release needs an appropriate delta/builder workflow.

The same resources have been installed and hash-compared in the isolated `azahar-pilot/user/load/mods/00040000001C1800/` while its emulator process was closed. Open `azahar-pilot/SnackWorld-Test.exe` for user testing. This does not change the user's ordinary Azahar profile, save data or other game projects.

No complete gameplay test, full-image visual approval or physical-3DS CP056 test is recorded. The user's earlier approval applies to the Be Vietnam Pro font candidate, not to the entire CP056 release.

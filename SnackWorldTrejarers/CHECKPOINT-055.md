# Checkpoint 055: embedded Be Vietnam Pro and early-game test

Branch: `vh/snack-world-trejarers`. This supersedes the initial seven-CFG pilot.

## Verified locally

- Reused the handed-over QA049/POLISH033 translations. Selected 138 source/version CFG files: 4,182 records, 3,928 changed strings, covering menu/system text and ev00/ev01 groups. This is not the full 32,067-ID integration.
- Source hashes, original pool bytes, original descriptors and control tags are checked before rebuilding. Typed pointers are relocated; rebuilt CFGs are parsed back. Unknown relocation types remain rejected.
- ARC0 append replacement checks every selected and unselected payload. Base and v3.2 Update remain separate. The hash-guarded, one-byte IPS renames only the update archive path to avoid identical LayeredFS basenames.
- Four embedded XF fonts now use complete Be Vietnam Pro SemiBold glyphs for Latin/Vietnamese, fixed 14px face and 12.75px baseline. No hand-drawn tone-mark composition is used. Uppercase accent overshoot is fitted above the unchanged body placement. All replacement metrics fit the 16px line. Original non-Latin mappings, ruby mappings and original atlas pixels are retained.
- Font source is `https://raw.githubusercontent.com/google/fonts/main/ofl/bevietnampro/BeVietnamPro-SemiBold.ttf`, SHA256 `bd8e27eb02720b9d91e59e4f10a90878643219f25ce6a8d9a4f06a8a88d3bb71`. SIL OFL included separately. No font installation, Shared Font Tool, system shared-font change or auxiliary font CIA is part of this implementation.
- UI images are decoded/re-encoded as native IMGC ETC1/A4 within XPCK. Only changed tile positions receive new compressed tiles; unchanged tiles/payloads are verified. Several early UI labels and the title credit are included. "Việt hóa bởi Votri Valley" replaces the exact "English Translation" strip at the user's request.
- XPVB vertex UV coordinates were decoded to correct the earlier approximate label rectangles: Diary, character-creation labels and Start/Game overlap. Image labels remain a separate texture pipeline from the dynamic game font.
- 32 existing regression tests pass. Generated archives were copied into the isolated Azahar profile and compared byte-for-byte by SHA256.

## Actual runtime evidence and limits

The user reached save selection and character creation using an earlier embedded-font candidate. Screenshots confirmed Vietnamese text, modified image labels and working native resource loading, but exposed clipped/uneven glyphs. The first appended font and manual-accent candidates are superseded; do not distribute them as final.

The latest Be Vietnam Pro candidate has static readback/coverage/metric validation only. No visual approval or physical Nintendo 3DS test has yet been recorded. The user stopped Computer Use with Escape; no additional emulator controls were issued afterward. A common resource patch is intended for Azahar and Luma, but hardware stability is unconfirmed.

The complete game is not finished. Most image assets remain unlocalized, the update chara_text source with invalid string count/pointers remains blocked, and the missing POLISH028 delta remains an unresolved source-history uncertainty. Do not weaken source checks to bypass these issues.

## Reproduction material

`build_font_native_vi.py`, `imgc_etc.py`, `arc0_append.py`, `build_early_test.py`, and `build_ui_fix_v2.py` capture the current experimental integration. The UI script name is historical; its output is `ui-fix-v3`. The early build output is `early-test-v4-BeVietnamPro`. These local workspace scripts assume the verified extracted source/export folder layout described in prior checkpoints; they are not a turnkey public installer.

Game archives, font XF files, decrypted executable bytes and source game content are deliberately excluded from this commit. The local test payload is private and should not be uploaded as a community full-ROM asset bundle.

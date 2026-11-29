# Snack World: Trejarers — Codex handoff (2026-11-29)

Language dataset handoff, not a playable patch.

- Branch: `vh/snack-world-trejarers`; work only under `SnackWorldTrejarers/`.
- Audited data/tools baseline: `d9aebceeecd1df694eddb5d80dda7d943e798300` (INTEGRATION 052).
- Local handoff package delivered to user: `SnackWorld_Trejarers_Codex_Handoff_2026-11-29.zip` (30,589 bytes, 18 entries). SHA-256: `175215cb3f29952f75be87e05eebc930aaffb58a698aa2c97fc7e56313a9e0e1`. It is not stored in this repository. Extract it on the local Codex machine and read README_BAN_GIAO.md and PROMPT_CODEX.md.
- The package includes prepare_handoff.py, source and tests for INTEGRATION 051/052/053, logs and per-file checksums. All 36 synthetic tests rerun successfully (7 + 12 + 17). The 051/052 scripts match repository Git blob SHAs; XF audit 053 is only in the handoff ZIP, not yet committed. None of these tests validates game binaries or runtime.

## Reproduce the translation

From the local clone, use prepare_handoff.py in the package, or run from SnackWorldTrejarers/integration:

    python INTEGRATION_050/export_050.py --output /path/to/new/export

QA049 snapshot is in 17 ZIP parts in QA049/parts. Apply the guarded consolidated 029–033 overlay (288 IDs). The expected original JSONL SHA-256 is 77c11605dc8e6b8b2b452892652afdc38a2b215ba7620acce44c07d98e191809; merged SHA-256 is 59890d439ac893cd9de370e5e9c4fa38dabe2367f60c9cf74beaa2a30e71dab8. Expect 32,067 unique IDs (18,896 Base / 13,171 Update), 1,868 file/version pairs. The package does not contain the full JSONL; regenerate from the pinned GitHub snapshot. Python export end-to-end on the true repository is still to be run locally. Do not disable hash guards.

## Remaining work

1. Find the user-supplied original source ZIP (SnackWorldTrejarers-BoTaiLieu-VietHoa-2026-11-19.zip) or legally dumped Base/Update archive_a.fa, extracted to separate roots. Match the 7 pilot CFG hashes in pilot_manifest.json, and find fnt/ft_nrm.xf and fnt/ft_sml.xf. Original binaries are unavailable in the ChatGPT session.
2. Recover missing POLISH 028 ZIP if accessible; compare the reported 173-ID delta against the merged snapshot before applying any changes. Do not claim it has been merged or overwrite newer edits. No wholesale retranslation.
3. Use the 051 probe and 052 strict importer as starting points. Require real no-change CFG round-trip, verify pointer/entry/label/variant/attribute/padding/key table, import and read back 123 pilot rows (108 source/target differences). Investigate actual format if a gate fails, don't bypass. Resolve 3,440 changed records lacking recognized references before full import.
4. Audit and modify real XF fonts, preserving original mappings, pixels, baseline/advance and special symbols. All 134 non-ASCII precomposed Vietnamese letters should be supported; 053 is read-only, not a font builder.
5. Validate real ARC0 repack, correct Base/Update override and actual Title ID; create Luma LayeredFS test patch. Test startup, dialogue, menu, trade, quest rewards, dynamic variables, Vietnamese diacritics, wrapping, save/load, rollback. Expand to full dataset only after pilot succeeds.
6. Commit only appropriate tools, reports and localization deltas, not ROM dumps, original fonts, secrets or unrelated games. Record actual results and blockers. Deliver patch with installation/rollback instructions and credits as agreed by the project owner.

Do not generate more synthetic-only checkpoints as a substitute for missing game assets. Work locally with the real source. No runtime success is claimed at handoff.

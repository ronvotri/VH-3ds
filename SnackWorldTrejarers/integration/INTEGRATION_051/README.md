# Snack World — INTEGRATION 051 (source-blocked pilot probe)

**Status:** 7/7 unit tests passed locally on synthetic binary fixtures (2026-11-29). No original CFG file, full parser/serializer round-trip, font, repack, or game runtime has been validated. This is not a playable patch.

## Run on the machine that holds legally dumped game data

From SnackWorldTrejarers/integration, Python 3.9+:

    python INTEGRATION_050/export_050.py --output ./sw050_export
    python INTEGRATION_051/test_probe.py
    python INTEGRATION_051/pilot_probe_051.py --pilot INTEGRATION_050/pilot_050.jsonl --base /path/to/base --update /path/to/update --output probe_report

Use separate extracted archive roots. Keep source files unmodified. See ../pilot_manifest.json for the exact paths and SHA-256 of six Base CFGs and one Update CFG. The output directory must not exist and must be outside both source roots.

If the seven source checks pass, an explicit second invocation using a fresh output directory and --write-equal-length can produce experimental candidates. The probe preserves opaque bytes and offsets, verifies reversibility and rejects controls, nonmatching hashes, invalid bounds and noncontiguous pool data. It does not parse all reference types or establish renderer safety. The pool-only reconstruction is not a full CFG round-trip.

Static inspection of INTEGRATION_050: 123 records, seven contiguous recorded pools, six plain-text equal-byte-length changes in three files. Only those are eligible for the experimental probe.

## Stop conditions and next actual work

- The original ZIP SnackWorldTrejarers-BoTaiLieu-VietHoa-2026-11-19.zip and Base/Update game binaries are still unavailable in this session.
- Library metadata for SnackWorld_FINAL_POLISH_028.zip, SnackWorld_FINAL_POLISH_028_FULL.zip, and SnackWorld_QA049_INTEGRATION_READY.zip was located, but raw-byte materialization was denied. Do not invent the missing 028 delta or claim it was merged. QA049 and overlays 029–033 are already reproducible from the branch.
- Recover the original source, verify exact SHA-256, run the probe, then identify complete CFG grammar, references, alignment and tail. Require a true no-change parse/serialize round-trip before testing length-changing translations.
- Recover and compare the two original font files ft_nrm.xf and ft_sml.xf from each version. Inspect glyph coverage and renderer behavior. Do not assume UTF-8 storage implies display support.
- Only then repack the correct archive version and validate on emulator/3DS. Keep Base and Update separate, test controls and clipping, and never overwrite the originals.
- No new translation edits in this checkpoint. The goal is actual working game integration, not more text-polish batches. A local Codex session with the original files is suitable for these steps.

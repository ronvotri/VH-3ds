# Snack World — CFG importer candidate (INTEGRATION 052)

Status: strict experimental implementation, **12/12 synthetic tests passed**. No original Snack World CFG was accessible; no real binary round-trip or game test performed. Does not include game assets or a playable patch.

Based on the documented layout in [Nyanko](https://github.com/Tiniifan/Nyanko/blob/main/Nyanko/Level5/Binary/CfgBin.cs) and its header definitions. The code is an independent implementation. Do not assume that the exact format variant or renderer matches Snack World. In particular, physical string count, CRC, record types, descriptor offsets, footer and padding are strict gates rather than confirmed facts about Snack World.

## Run locally

Clone the `vh/snack-world-trejarers` branch of https://github.com/ronvotri/VH-3ds. Keep the legally dumped, extracted Base and Update archive roots separate. Run from this directory with Python 3.9+:

```
python -m unittest -v test_cfg_import
python cfg_import.py --pilot /path/to/INTEGRATION_050/pilot_050.jsonl --base /path/to/base --update /path/to/update --output report_052
```

Inspect `report_052/report.json`. Only if all seven files pass, run again using a new output directory and `--write` to emit experimental files. No originals are modified. The 123-row pilot contains 108 source/target differences; that is not a verified import count. The code verifies the exact pilot and source hashes, parses typed string pointers, cross-checks known descriptors/labels/variants/attributes, requires a byte-identical no-change parse/serialize, then rebuilds the pool and validates the relocated pointers. Unknown parameter types, unaccounted references to edited strings, noncanonical padding, unsupported footer or unexpected key CRC are stop conditions. It preserves keys, footer and non-pointer values. All seven files must pass before emitting candidates.

## Next work, no extra translation rounds

1. Obtain the seven original CFGs specified in `integration/pilot_manifest.json` from the existing source archive or local dump. If a gate rejects the format, inspect actual bytes and fix the hypothesis, not the SHA check.
2. Test the candidate on the original game through an archive repacker. The existing INTEGRATION_051 same-length probe remains a useful smaller first test.
3. Inspect both original XF fonts (Base and Update); use [XFontEditor](https://github.com/onepiecefreak3/XFontEditor) if compatible. Test Vietnamese precomposed glyphs and line wrapping. [Kuriimu](https://github.com/IcySon55/Kuriimu) has ARC0 save support; [3ds-xfsatool](https://github.com/mhvuze/3ds-xfsatool) supports unpacking. Neither is verified here with this game.
4. Resolve the missing POLISH 028 delta from the original ZIP if available; never overwrite the later merged translations without a three-way comparison. Complete the Luma package only after real tests.

Do not mark CFG integration, XF font work, ARC0 repack or 3DS runtime as finished based on these synthetic tests.

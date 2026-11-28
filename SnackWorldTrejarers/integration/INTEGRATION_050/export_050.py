#!/usr/bin/env python3
"""Reproduce the verified INTEGRATION 050 localization export; no game writes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
INTEGRATION = ROOT.parent
EXPECTED = '59890d439ac893cd9de370e5e9c4fa38dabe2367f60c9cf74beaa2a30e71dab8'
PILOT_SHA = '19f8d1b0f75bed06b426e78bcdfea5d9db27a1aee201d240d24f1c7ccd437876'
ORIGINAL = '77c11605dc8e6b8b2b452892652afdc38a2b215ba7620acce44c07d98e191809'
COUNT = 32067
PATCH_COUNT = 288


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def validate(raw, merged, overlay, pilot, manifest):
    if sha(raw) != ORIGINAL or sha(merged) != EXPECTED:
        raise ValueError('Dataset SHA-256 mismatch; export not accepted')
    if sha(pilot) != PILOT_SHA:
        raise ValueError('Pilot SHA-256 mismatch')
    changes = {p['id']: p for p in overlay['patch']}
    if len(changes) != PATCH_COUNT or len(overlay['patch']) != PATCH_COUNT:
        raise ValueError('Overlay count mismatch')
    old_lines, new_lines = raw.splitlines(keepends=True), merged.splitlines(keepends=True)
    if len(old_lines) != COUNT or len(new_lines) != COUNT:
        raise ValueError('Row count mismatch')
    seen, applied, groups, counts = set(), set(), {}, {}
    keys = {(p['source_kind'], p['file']) for p in manifest['files']}
    pilot_rows = []
    for before, after in zip(old_lines, new_lines):
        old, new = json.loads(before), json.loads(after)
        key = old['id']
        if key in seen or old['id'] != new['id']:
            raise ValueError('ID or ordering mismatch: ' + key)
        seen.add(key)
        if key in changes:
            p = changes[key]
            if any(old[k] != p[k] for k in ('source', 'raw_hex')) or old['vi'] != p['old_vi']:
                raise ValueError('Overlay guard mismatch: ' + key)
            old['vi'] = p['vi']
            if old != new:
                raise ValueError('Non-translation field changed: ' + key)
            applied.add(key)
        elif before != after:
            raise ValueError('Unpatched row changed: ' + key)
        group = (new['source_kind'], new['file'])
        groups[group] = groups.get(group, 0) + 1
        counts[group[0]] = counts.get(group[0], 0) + 1
        if group in keys:
            pilot_rows.append(new)
    if applied != set(changes) or counts != {'base': 18896, 'update': 13171} or len(groups) != 1868:
        raise ValueError('Coverage mismatch')
    if len(pilot_rows) != 123 or pilot_rows != [json.loads(s) for s in pilot.splitlines()]:
        raise ValueError('Pilot mismatch')
    return {'rows': len(seen), 'modified_ids': len(applied), 'source_file_pairs': len(groups),
            'counts': counts, 'original_sha256': sha(raw), 'merged_sha256': sha(merged),
            'pilot_sha256': sha(pilot), 'merged_bytes': len(merged),
            'missing_polish_028': True, 'source_binaries_verified': False,
            'runtime_verified': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='New output directory')
    args = parser.parse_args()
    dest = args.output.resolve()
    if dest.exists():
        parser.error('Output directory already exists')
    dest.parent.mkdir(parents=True, exist_ok=True)
    overlay_path = INTEGRATION / 'FINAL_POLISH_033/consolidated_029_033_overlay.json'
    try:
        with tempfile.TemporaryDirectory(prefix='sw050-', dir=dest.parent) as tmp:
            work = Path(tmp)
            stage = work / 'export'
            stage.mkdir()
            archive = work / 'qa049.zip'
            subprocess.run([sys.executable, str(INTEGRATION/'QA049/assemble_qa049.py'),
                            '--output', str(archive)], check=True)
            original = stage / 'QA049_FULL_32067.jsonl'
            merged = stage / 'QA049_POLISH033.jsonl'
            with zipfile.ZipFile(archive) as z:
                for name in ('QA049_FULL_32067.jsonl', 'source_manifest.json', 'pilot_manifest.json'):
                    (stage/name).write_bytes(z.read(name))
            subprocess.run([sys.executable, str(INTEGRATION/'FINAL_POLISH_030/apply_consolidated.py'),
                            str(original), str(merged), '--overlay', str(overlay_path)], check=True)
            pilot = (ROOT/'pilot_050.jsonl').read_bytes()
            result = validate(original.read_bytes(), merged.read_bytes(),
                              json.loads(overlay_path.read_text(encoding='utf-8')), pilot,
                              json.loads((stage/'pilot_manifest.json').read_text(encoding='utf-8')))
            (stage/'pilot_050.jsonl').write_bytes(pilot)
            (stage/'export_report.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
            if dest.exists():
                raise FileExistsError('Output directory appeared during export')
            os.rename(stage, dest)
            print(json.dumps(result, indent=2))
            print('Exported:', dest)
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()

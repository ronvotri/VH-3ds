#!/usr/bin/env python3
"""Apply the guarded POLISH 029-030 overlay to the original QA049 JSONL."""
import argparse
import hashlib
import json
from pathlib import Path

SHA256 = '77c11605dc8e6b8b2b452892652afdc38a2b215ba7620acce44c07d98e191809'
COUNT = 32067


def merge(raw, overlay, expected_sha=SHA256, expected_count=COUNT):
    if hashlib.sha256(raw).hexdigest() != expected_sha:
        raise ValueError('Original dataset SHA-256 mismatch')
    if overlay.get('format') != 'snack-world-translation-overlay-v1':
        raise ValueError('Unknown overlay format')
    if overlay.get('base_dataset_sha256_from_snapshot_readme') != expected_sha:
        raise ValueError('Overlay targets a different dataset')
    if overlay['stats']['total_ids'] != expected_count:
        raise ValueError('Overlay dataset count mismatch')
    patch = {}
    for p in overlay['patch']:
        if p['id'] in patch or not isinstance(p['vi'], str):
            raise ValueError('Duplicate or invalid patch: ' + p['id'])
        patch[p['id']] = p
    if len(patch) != overlay['stats']['modified_ids']:
        raise ValueError('Overlay patch count mismatch')
    result, seen, applied = [], set(), set()
    for line in raw.splitlines(keepends=True):
        row = json.loads(line)
        key = row['id']
        if key in seen:
            raise ValueError('Duplicate dataset ID: ' + key)
        seen.add(key)
        if key not in patch:
            result.append(line)
            continue
        p = patch[key]
        if any(row[k] != p[k] for k in ('source', 'raw_hex')) or row['vi'] != p['old_vi']:
            raise ValueError('Guard conflict: ' + key)
        row['vi'] = p['vi']
        eol = b'\r\n' if line.endswith(b'\r\n') else b'\n' if line.endswith(b'\n') else b''
        result.append(json.dumps(row, ensure_ascii=False, separators=(',', ':')).encode('utf-8') + eol)
        applied.add(key)
    if len(seen) != expected_count or applied != set(patch):
        raise ValueError('Dataset count or patch coverage mismatch')
    return b''.join(result), len(applied)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dataset', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--overlay', type=Path, default=Path(__file__).with_name('consolidated_029_030_overlay.json'))
    args = p.parse_args()
    try:
        if args.output.exists():
            raise FileExistsError('Output already exists; refusing to overwrite')
        data, count = merge(args.dataset.read_bytes(), json.loads(args.overlay.read_text(encoding='utf-8')))
        with args.output.open('xb') as f:
            f.write(data)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        p.error(str(exc))
    print(f'Applied {count} guarded IDs to {COUNT} rows. SHA-256: {hashlib.sha256(data).hexdigest()}')


if __name__ == '__main__':
    main()

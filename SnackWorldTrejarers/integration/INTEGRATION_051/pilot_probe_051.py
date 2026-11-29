#!/usr/bin/env python3
"""Guarded CFG pilot probe. NOT a general CFG importer or a playable patch."""
import argparse
import hashlib
import json
import re
import struct
from collections import defaultdict
from pathlib import Path

PILOT_SHA = '19f8d1b0f75bed06b426e78bcdfea5d9db27a1aee201d240d24f1c7ccd437876'
CONTROL = re.compile(r'[<>\[\]{}%\\\x00-\x1f\x7f]')


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def inspect(data, rows):
    rows = sorted(rows, key=lambda r: r['pool_offset'])
    hashes = {r['file_sha256'] for r in rows}
    if hashes != {sha(data)}:
        raise ValueError('source SHA-256 mismatch')
    if len(data) < 12:
        raise ValueError('header too short')
    start, size = struct.unpack_from('<II', data, 4)
    if start < 12 or start > len(data) or size > len(data)-start:
        raise ValueError('invalid candidate pool bounds')
    original = bytearray()
    ids = set()
    for r in rows:
        raw = bytes.fromhex(r['raw_hex'])
        if r['id'] in ids or r['pool_offset'] != len(original) or b'\0' in raw:
            raise ValueError('duplicate ID, noncontiguous pool or embedded NUL')
        ids.add(r['id'])
        original.extend(raw+b'\0')
        for ref in r['references_known']:
            off = ref['record_byte_offset']
            if not 0 <= off < start:
                raise ValueError('known reference outside candidate record region')
    if len(original) > size or data[start:start+len(original)] != original:
        raise ValueError('reconstructed pool does not match binary')
    end = start + len(original)
    if data[:start] + bytes(original) + data[end:] != data:
        raise ValueError('pool-only no-change reconstruction mismatch')
    patched = bytearray(data)
    changed, skipped, unchanged = [], [], []
    for r in rows:
        raw = bytes.fromhex(r['raw_hex'])
        target = r['vi'].encode('utf-8')
        if target == raw:
            unchanged.append(r['id'])
            continue
        reason = None
        if len(target) != len(raw):
            reason = 'different_byte_length'
        elif (r['encoding'] != 'utf-8' or r['source'].encode('utf-8') != raw
              or r['tags'] or CONTROL.search(r['source']) or CONTROL.search(r['vi'])
              or not r['references_known']):
            reason = 'not_plain_verified_utf8'
        if reason:
            skipped.append({'id': r['id'], 'reason': reason})
            continue
        off = start+r['pool_offset']
        patched[off:off+len(raw)] = target
        changed.append({'id': r['id'], 'offset': off, 'bytes': len(raw)})
    candidate = bytes(patched)
    # Prove all edits are reversible and restricted to equal-length string bytes.
    reverse = bytearray(candidate)
    by_id = {r['id']: r for r in rows}
    for c in changed:
        r = by_id[c['id']]
        off, n = c['offset'], c['bytes']
        if candidate[off:off+n] != r['vi'].encode('utf-8') or candidate[off+n] != 0:
            raise ValueError('candidate readback mismatch')
        reverse[off:off+n] = bytes.fromhex(r['raw_hex'])
    if bytes(reverse) != data or len(candidate) != len(data):
        raise ValueError('candidate reversibility mismatch')
    return candidate, {'status': 'pool_probe_pass', 'source_sha256': sha(data),
        'candidate_sha256': sha(candidate), 'file_bytes': len(data),
        'pool_start': start, 'pool_size': size, 'opaque_pool_tail_bytes': size-len(original),
        'pool_only_no_change_byte_identical': True, 'candidate_reversible': True,
        'changed': changed, 'skipped': skipped, 'unchanged': unchanged,
        'full_cfg_round_trip_verified': False, 'runtime_verified': False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot', required=True, type=Path)
    p.add_argument('--base', required=True, type=Path)
    p.add_argument('--update', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    p.add_argument('--write-equal-length', action='store_true', help='Emit experimental candidates, not a patch')
    args = p.parse_args()
    blob = args.pilot.read_bytes()
    if sha(blob) != PILOT_SHA:
        p.error('pilot SHA-256 mismatch; use unmodified INTEGRATION 050 pilot')
    rows = [json.loads(line) for line in blob.splitlines()]
    groups = defaultdict(list)
    for r in rows:
        groups[r['source_kind'], r['file']].append(r)
    if len(rows) != 123 or len(groups) != 7 or len({r['id'] for r in rows}) != 123:
        p.error('pilot coverage mismatch')
    roots = {'base': args.base.resolve(), 'update': args.update.resolve()}
    dest = args.output.resolve()
    if roots['base'] == roots['update'] or any(dest == x or x in dest.parents for x in roots.values()):
        p.error('separate source roots and an output outside both source roots required')
    dest.mkdir(parents=True, exist_ok=False)
    results = []
    for (kind, file), group in groups.items():
        root = roots[kind]
        path = (root/file).resolve()
        record = {'source_kind': kind, 'file': file, 'records': len(group)}
        try:
            if root not in path.parents:
                raise ValueError('source path escapes root')
            candidate, report = inspect(path.read_bytes(), group)
            record.update(report)
            if args.write_equal_length and report['changed']:
                target = dest/'experimental'/kind/file
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open('xb') as f:
                    f.write(candidate)
                if target.read_bytes() != candidate:
                    raise ValueError('written candidate mismatch')
                record['candidate_path'] = str(target.relative_to(dest))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            record.update(status='blocked', error=str(exc))
        results.append(record)
    passed = [r for r in results if r['status'] == 'pool_probe_pass']
    summary = {'pilot_sha256': sha(blob), 'passed_files': len(passed), 'total_files': 7,
        'eligible_equal_length_edits': sum(len(r['changed']) for r in passed),
        'candidates_requested': args.write_equal_length, 'full_cfg_round_trip_verified': False,
        'runtime_verified': False, 'files': results}
    (dest/'report.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k!='files'}, indent=2))
    return 0 if len(passed)==7 else 2


if __name__ == '__main__':
    raise SystemExit(main())

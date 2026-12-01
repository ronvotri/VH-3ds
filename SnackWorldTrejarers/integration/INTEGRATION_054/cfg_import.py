#!/usr/bin/env python3
"""Experimental strict T2B CFG importer. Requires original, hash-matched files.
Format reference: Tiniifan/Nyanko, CfgBin.cs and CfgBinSupport.cs (MIT).
Independent implementation preserving entry bytes, original pool order and key table.
No Snack World binary compatibility or game rendering is claimed.
"""
import argparse
from collections import defaultdict, Counter
import hashlib
import json
from pathlib import Path
import struct
import zlib

PILOT_SHA = '19f8d1b0f75bed06b426e78bcdfea5d9db27a1aee201d240d24f1c7ccd437876'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def require(condition, reason):
    if not condition:
        raise ValueError(reason)

def align(n, a):
    return (n+a-1)//a*a

def u32(data, p):
    return struct.unpack_from('<I', data, p)[0]

def parse(data):
    require(len(data) >= 48, 'short CFG')
    count, start, size, strings = struct.unpack_from('<4I', data)
    end = start+size
    key = align(end,16)
    require(16 <= start <= end <= key <= len(data)-32 and start%16 == 0, 'pool bounds/alignment')
    p = 16
    pointers, records, unknown = {}, {}, []
    for _ in range(count):
        require(p+5 <= start, 'record header bounds')
        tag, n = u32(data,p), data[p+4]
        types_end = p+5+(n+3)//4
        values = align(types_end,4)
        stop = values+4*n
        require(stop <= start, 'record values bounds')
        desc = p+4
        records[desc] = (tag,values,n)
        for i in range(n):
            kind = (data[p+5+i//4] >> (2*(i%4))) & 3
            pos = values+4*i
            if kind == 0 and u32(data,pos) != 0xffffffff:
                pointers[pos] = u32(data,pos)
            elif kind == 3:
                unknown.append(pos)
        p = stop
    require(start == align(p,16) and all(x == 255 for x in data[p:start]), 'record alignment padding')
    require(all(x == 255 for x in data[end:key]), 'pool alignment padding')
    pool = data[start:end]
    require(not pool or pool.endswith(b'\0'), 'pool terminator')
    raw = pool.split(b'\0')[:-1] if pool else []
    require(len(raw) == strings, 'physical string count mismatch')
    by_offset = {}
    pos = 0
    for s in raw:
        by_offset[pos] = s
        pos += len(s)+1
    require(all(x in by_offset for x in pointers.values()), 'pointer to non-string boundary')
    length, keys, ks, kl = struct.unpack_from('<4I', data, key)
    require(length%16 == 0 and 16+8*keys <= ks <= ks+kl <= length and key+length+16 == len(data), 'key table/footer bounds')
    tags = set()
    for i in range(keys):
        h, offset = struct.unpack_from('<2I',data,key+16+i*8)
        require(offset < kl, 'key string offset')
        beg = key+ks+offset
        stop = data.find(b'\0',beg,key+ks+kl)
        require(stop >= beg and zlib.crc32(data[beg:stop]) == h, 'key CRC mismatch')
        require(h not in tags, 'duplicate key hash')
        tags.add(h)
    require(all(r[0] in tags for r in records.values()), 'record key missing')
    footer = data[key+length:]
    require(footer[:6] == b'\x01t2b\xfe\x01' and footer[6] == 1 and footer[7:10] == b'\x00\x01\x00' and footer[10:] in (bytes(6), b'\xff'*6), 'unsupported footer/encoding (requires UTF-8)')
    for s in raw:
        s.decode('utf-8','strict')
    return dict(count=count,start=start,size=size,strings=strings,records=records,pointers=pointers,unknown=unknown,raw=by_offset,key=key)

def parse_source(data):
    return parse(data)


def rebuild(data, model, targets):
    require(set(targets) == set(model['raw']), 'target pool coverage mismatch')
    offsets, pool = {}, bytearray()
    for old in model['raw']:
        val = targets[old]
        require(b'\0' not in val, 'embedded NUL in target')
        val.decode('utf-8','strict')
        offsets[old] = len(pool)
        pool.extend(val+b'\0')
    moved = any(old != new for old,new in offsets.items())
    require(not (model['unknown'] and (moved or len(pool)!=model['size'])), 'unknown parameter types: refuse relocation')
    prefix = bytearray(data[:model['start']])
    struct.pack_into('<I',prefix,8,len(pool))
    for pos,old in model['pointers'].items():
        struct.pack_into('<I',prefix,pos,offsets[old])
    newend = model['start']+len(pool)
    candidate = bytes(prefix)+bytes(pool)+b'\xff'*(align(newend,16)-newend)+data[model['key']:]
    after = parse(candidate)
    require(after['records'] == model['records'] and after['raw'] == {offsets[o]:v for o,v in targets.items()}, 'candidate parse mismatch')
    require(after['pointers'] == {p:offsets[o] for p,o in model['pointers'].items()}, 'candidate pointer mismatch')
    require(candidate[after['key']:] == data[model['key']:], 'key/footer mismatch')
    return candidate

def import_file(data, rows):
    require(rows and {r['file_sha256'] for r in rows} == {sha(data)}, 'source hash mismatch')
    model = parse_source(data)
    require(rebuild(data,model,model['raw']) == data, 'no-change parse/rebuild mismatch')
    rows = sorted(rows,key=lambda r:r['pool_offset'])
    require(len({r['id'] for r in rows}) == len(rows), 'duplicate ID')
    require(len(rows)==len(model['raw']), 'row count mismatch')
    targets, known = {}, set()
    for r in rows:
        o = r['pool_offset']
        raw = bytes.fromhex(r['raw_hex'])
        require(o not in targets and model['raw'].get(o) == raw and r['encoding']=='utf-8' and r['source'].encode('utf-8')==raw, 'source pool row mismatch')
        target = r['vi'].encode('utf-8')
        if target != raw:
            require(o in model['pointers'].values() and r['references_known'], 'changed row without validated references')
        for ref in r['references_known']:
            tag_pos = ref['record_byte_offset']
            d = tag_pos + 4
            require(d in model['records'] and model['records'][d][0] == 0x49f47e89 and data[d:d+4][::-1].hex()==ref['type_hex'], 'known descriptor mismatch')
            _,v,n = model['records'][d]
            require(n in (3,4) and model['pointers'].get(v+8)==o, 'known string reference mismatch')
            require(u32(data,v)==int(ref['label_hash'],16) and u32(data,v+4)==ref['variant'], 'known label/variant mismatch')
            if ref['attribute'] is not None:
                require(n==4 and u32(data,v+12)==ref['attribute'], 'known attribute mismatch')
            known.add(v+8)
        targets[o] = target
    # Every typed pointer is relocated; reject unaccounted references to changed strings.
    require(all(p in known or targets[o]==model['raw'][o] for p,o in model['pointers'].items()), 'unaccounted reference to changed string')
    candidate = rebuild(data,model,targets)
    return candidate,dict(status='candidate_verified_static',rows=len(rows),changed=sum(targets[o]!=model['raw'][o] for o in targets),typed_refs=len(model['pointers']),known_refs=len(known),no_change_byte_identical=True,source_sha256=sha(data),candidate_sha256=sha(candidate),source_bytes=len(data),candidate_bytes=len(candidate),runtime_verified=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('pilot','base','update','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    blob=a.pilot.read_bytes()
    require(sha(blob)==PILOT_SHA,'pilot hash mismatch')
    rows=[json.loads(x) for x in blob.splitlines()]
    groups=defaultdict(list)
    for r in rows: groups[r['source_kind'],r['file']].append(r)
    require(len(rows)==123 and len(groups)==7 and len({r['id'] for r in rows})==123,'pilot coverage mismatch')
    roots={'base':a.base.resolve(),'update':a.update.resolve()}
    dest=a.output.resolve()
    require(roots['base']!=roots['update'] and all(root!=dest and root not in dest.parents for root in roots.values()),'unsafe output or source roots')
    dest.mkdir(parents=True,exist_ok=False)
    reports=[]; outputs={}
    for (kind,name),group in groups.items():
        r=dict(source_kind=kind,file=name)
        try:
            root=roots[kind]; path=(root/name).resolve()
            require(root in path.parents,'source path escapes root')
            candidate,stats=import_file(path.read_bytes(),group)
            r.update(stats); outputs[(kind,name)]=candidate
        except (OSError,ValueError,KeyError,struct.error) as exc:
            r.update(status='blocked',reason=str(exc))
        reports.append(r)
    passed=len(outputs)==7
    if passed and a.write:
        for (kind,name),data in outputs.items():
            path=dest/'experimental'/kind/name
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f: f.write(data)
            require(path.read_bytes()==data,'write verification failed')
    report=dict(all_pilot_passed=passed,candidates_written=passed and a.write,counts=dict(Counter(r['status'] for r in reports)),runtime_verified=False,files=reports)
    (dest/'report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='files'},indent=2))
    return 0 if passed else 2

if __name__=='__main__': raise SystemExit(main())

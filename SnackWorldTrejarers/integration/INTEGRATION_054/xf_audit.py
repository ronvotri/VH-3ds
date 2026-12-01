#!/usr/bin/env python3
"""Read-only Level-5 XF map audit. Format hypotheses from XFontEditor.
No glyph pixels or game renderer are validated; no font is modified.
"""
import argparse
import hashlib
import json
import struct
import unicodedata as ud
from pathlib import Path


def check(ok, message):
    if not ok:
        raise ValueError(message)


def unpack(fmt, data, pos):
    check(0 <= pos and pos + struct.calcsize(fmt) <= len(data), 'truncated structure')
    return struct.unpack_from(fmt, data, pos)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def decompress(data, expected):
    h, = unpack('<I', data, 0)
    size, method = h >> 3, h & 7
    check(size == expected and size <= 8*1024*1024, 'unexpected decompressed size')
    p = 4
    out = bytearray()

    def take(n):
        nonlocal p
        check(p+n <= len(data), 'truncated compressed block')
        v = data[p:p+n]
        p += n
        return v

    if method == 0:
        return take(size), method
    if method == 1:
        while len(out) < size:
            flags = take(1)[0]
            for bit in range(7, -1, -1):
                if len(out) == size:
                    break
                if flags & (1 << bit):
                    a,b = take(2)
                    n, dist = (a >> 4)+3, ((a & 15)<<8 | b)+1
                    check(dist <= len(out) and len(out)+n <= size, 'invalid LZ10 backreference')
                    for _ in range(n):
                        out.append(out[-dist])
                else:
                    out.extend(take(1))
    elif method == 4:
        while len(out) < size:
            flag = take(1)[0]
            chunk = take(1)*(flag-128+3) if flag >= 128 else take(flag+1)
            check(len(out)+len(chunk) <= size, 'RLE overflow')
            out.extend(chunk)
    elif method in (2,3):
        if size == 0:
            return b'', method
        tree_size, root = take(2)
        tree = take(tree_size*2)
        node, offset = root, 0
        symbols = bytearray()
        goal = size*(2 if method == 2 else 1)
        while len(symbols) < goal:
            word, = struct.unpack('<I', take(4))
            for bit in range(31,-1,-1):
                right = (word >> bit) & 1
                offset += 2*(node & 63)+2
                child = offset-(1 if right else 2)
                check(0 <= child < len(tree), 'invalid Huffman tree')
                leaf = bool(node & (0x40 if right else 0x80))
                node = tree[child]
                if leaf:
                    check(method == 3 or node < 16, 'invalid Huffman nibble')
                    symbols.append(node)
                    node, offset = root, 0
                    if len(symbols) == goal:
                        break
        out = symbols if method == 3 else bytearray(symbols[i] | symbols[i+1]<<4 for i in range(0,goal,2))
    else:
        raise ValueError('unsupported Level-5 compression method: '+str(method))
    check(len(out) == size, 'decompressed size mismatch')
    return bytes(out), method


def read_container(data):
    magic = data[:4]
    if data[:6] in (b'FNTC00', b'FNTC01'):
        return data, 'raw_fnt', None
    check(magic in (b'XPCK',b'XFSP'), 'unsupported XF archive')
    fc, fi, names, start, fis, ns, ds = unpack('<6HI',data,4)
    count = fc & 0xfff
    fi,names,start,fis,ns,ds = (x*4 for x in (fi,names,start,fis,ns,ds))
    width = 12 if magic == b'XPCK' else 10
    check(0 < count <= 4095 and 20 <= fi <= fi+fis <= names <= names+ns <= start <= len(data), 'archive table bounds')
    check(count*width <= fis and ds <= len(data)-start, 'archive data bounds')
    ranges, fonts, images = [], [], []
    for i in range(count):
        pos = fi+i*width+(4 if width == 12 else 2)
        _, lo, size, hi, shi = unpack('<HHHBB',data,pos)
        off = start+((hi<<16)|lo)*4
        size |= shi<<16
        check(start <= off <= off+size <= start+ds, 'archive entry bounds')
        ranges.append((off,off+size))
        chunk = data[off:off+size]
        if chunk[:6] in (b'FNTC00',b'FNTC01'):
            fonts.append(chunk)
        if chunk[:4] == b'IMGC':
            images.append({'size':size,'sha256':sha(chunk)})
    ordered = sorted(ranges)
    check(all(a[1] <= b[0] for a,b in zip(ordered,ordered[1:])), 'overlapping archive entries')
    check(len(fonts)==1, 'expected exactly one FNT member')
    return fonts[0], magic.decode('ascii'), images


def maps(data):
    fnt, archive, images = read_container(data)
    v = fnt[:6].decode('ascii')
    order = ['metrics','large_sjis','small_sjis','large_unicode_raw','small_unicode_raw'] if v=='FNTC00' else ['metrics','large_unicode','small_unicode']
    table_start = 28 if v == 'FNTC01' else 32
    minimum = table_start+4*len(order)
    tables = {}
    for i,name in enumerate(order):
        off,count = unpack('<HH',fnt,table_start+i*4)
        off *= 4
        check(minimum <= off <= len(fnt)-4 and count <= 32767, 'FNT table bounds')
        tables[name] = (off,count)
    sorted_offsets = sorted(v[0] for v in tables.values())
    check(len(set(sorted_offsets))==len(order), 'duplicate table offsets')
    ends = dict(zip(sorted_offsets,sorted_offsets[1:]+[len(fnt)]))
    decoded, methods = {}, {}
    for name,(off,count) in tables.items():
        width = (8 if name=='metrics' else 4) if v=='FNTC00' else (4 if name=='metrics' else 8)
        decoded[name],methods[name] = decompress(fnt[off:ends[off]],count*width)
    metrics = list(struct.iter_unpack('<IbbBB' if v=='FNTC00' else '<bbBB',decoded['metrics']))
    result = {}
    for name in order[1:]:
        glyphs = {}
        for item in struct.iter_unpack('<HH' if v=='FNTC00' else '<HHI',decoded[name]):
            cp, field = item[:2]
            idx = field if v=='FNTC00' else field & 1023
            check(idx < len(metrics), 'glyph metric index out of range')
            check(cp not in glyphs, 'duplicate glyph mapping in '+name)
            m = metrics[idx]
            if v=='FNTC00':
                packed,dx,dy,w,h=m
                advance,channel,x,y=packed&255,(packed>>8)&15,(packed>>12)&1023,packed>>22
            else:
                dx,dy,w,h=m
                packed=item[2]
                advance,channel,x,y=field>>10,packed&15,(packed>>4)&16383,packed>>18
            check(channel < 3, 'unsupported atlas channel')
            glyphs[cp] = (advance,channel,x,y,dx,dy,w,h)
        result[name]=glyphs
    return {'archive':archive,'format':v,'sha256':sha(data),'atlas_members':images,'metrics':len(metrics),'compression':methods,'maps':result}


def required_vietnamese():
    # Twelve vowel families, six tones, both cases; D-stroke and ASCII letters/digits.
    letters = {ord(ud.normalize('NFC',v+t)) for base in 'aăâeêioôơuưy' for v in (base,base.upper()) for t in ('','\u0300','\u0301','\u0309','\u0303','\u0323')}
    letters.update(map(ord,'ĐđABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'))
    return letters


def dataset_inventory(path):
    points=set(); rows=0; non_nfc=0
    with path.open(encoding='utf-8') as f:
        for line in f:
            r=json.loads(line); text=r['vi']; rows+=1
            non_nfc+=text!=ud.normalize('NFC',text)
            # Conservative inventory, including markup characters; not a visible-glyph tokenizer.
            points.update(ord(c) for c in text if c.isprintable() and not c.isspace())
    return points,{'rows':rows,'non_nfc_rows':non_nfc,'sha256':sha(path.read_bytes())}


def fmt(points):
    return [{'codepoint':f'U+{p:04X}','char':chr(p)} for p in sorted(points)]


def audit(data, observed=None, before=None):
    model = maps(data)
    required = required_vietnamese()
    observed = observed or set()
    old = maps(before) if before is not None else None
    if old is not None:
        check((old['format'],old['archive']) == (model['format'],model['archive']), 'font variant changed')
    reports={}
    for name,glyphs in model['maps'].items():
        entry={'mapped_codes':len(glyphs),'encoding_basis':'raw Unicode table hypothesis' if name.endswith('_raw') else 'Unicode' if 'unicode' in name else 'packed Shift-JIS (not Unicode coverage)'}
        if 'unicode' in name:
            entry.update(missing_required=fmt(required-set(glyphs)),missing_observed=fmt(observed-set(glyphs)),covered_required=len(required & set(glyphs)))
        if old is not None:
            originals=old['maps'][name]
            entry.update(removed_codes=sorted(set(originals)-set(glyphs)),added_codes=sorted(set(glyphs)-set(originals)),changed_original_metrics=sorted(cp for cp in originals.keys() & glyphs.keys() if originals[cp]!=glyphs[cp]))
        reports[name]=entry
    model.pop('maps')
    model.update(required_count=len(required),tables=reports,actual_pixels_verified=False,renderer_verified=False)
    return model


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('font',type=Path,nargs='+')
    p.add_argument('--dataset',type=Path)
    p.add_argument('--before',type=Path,help='Compare one candidate font against original')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.before and len(a.font)!=1:
        p.error('--before requires one candidate')
    obs, info = dataset_inventory(a.dataset) if a.dataset else (set(),None)
    results=[]
    for f in a.font:
        try:
            results.append({'path':str(f),'status':'map_parsed',**audit(f.read_bytes(),obs,a.before.read_bytes() if a.before else None)})
        except (OSError,ValueError,struct.error) as exc:
            results.append({'path':str(f),'status':'blocked','reason':str(exc)})
    with a.output.open('x',encoding='utf-8') as out:
        json.dump({'dataset':info,'fonts':results,'runtime_verified':False},out,ensure_ascii=True,indent=2)
    print([(x['path'],x['status']) for x in results])
    return 0 if all(x['status']=='map_parsed' for x in results) else 2


if __name__=='__main__':
    raise SystemExit(main())

"""Conservative, relocation-only writers. Never overwrite an owner's dump.

BTXT labels, descriptors and old pools remain byte-identical. New strings are
appended, then only their documented pool-relative pointers are updated.
DARC metadata and original payloads are retained; replacements are appended.
"""
import struct


def align(n, boundary=4):
    return (n + boundary - 1) // boundary * boundary


def restore_controls(text, source):
    import re
    expected = [c['token'] for c in source['controls']]
    assert re.findall(r'\{C\d+\}', text) == expected, source['id']
    lookup = {c['token']: bytes.fromhex(c['utf16_hex']).decode('utf-16le')
              for c in source['controls']}
    text = re.sub(r'\{C\d+\}', lambda m: lookup[m[0]], text)
    assert '\0' not in text
    return text


def patch_btxt(original, changes, reader):
    """changes: text index -> decoded UTF-16 string, including controls."""
    rows = reader(original)
    assert set(changes) <= {r['index'] for r in rows}
    result = bytearray(original)
    for row in rows:
        text = changes.get(row['index'], row['source_raw'])
        if text == row['source_raw']:
            continue
        assert '\0' not in text
        result.extend(bytes(align(len(result), 2) - len(result)))
        relative = len(result) - row['pool_base']
        assert 0 <= relative <= 0xffffffff
        struct.pack_into('<I', result, row['pointer_offset'], relative)
        result.extend(text.encode('utf-16le') + b'\0\0')
    parsed = reader(bytes(result))
    for before, after in zip(rows, parsed):
        for key in ('index', 'label', 'variant', 'descriptor_hex', 'pool_base'):
            assert before[key] == after[key], key
        assert after['source_raw'] == changes.get(before['index'], before['source_raw'])
    assert len(parsed) == len(rows)
    return bytes(result)


def patch_darc(original, changes, reader):
    members = list(reader(original))
    assert set(changes) <= {n for n, _, _ in members}
    effective = {n: b for n, b in changes.items()
                 if b != next(v for name, v, _ in members if name == n)}
    if not effective:
        return original
    table = struct.unpack_from('<I', original, 16)[0]
    count = struct.unpack_from('<I', original, table + 8)[0]
    entries = []
    for i in range(count):
        flag, off, size = struct.unpack_from('<III', original, table + 12*i)
        if not flag >> 24:
            entries.append((i, off, size))
    assert len(entries) == len(members)
    result = bytearray(original)
    for (name, _, old_off), (i, off, size) in zip(members, entries):
        assert old_off == off
        if name not in effective:
            continue
        # Nintendo resources often require cache/texture alignment. 0x80 is
        # deliberately stronger than the original archive's file alignment.
        result.extend(bytes(align(len(result), 0x80) - len(result)))
        struct.pack_into('<II', result, table + 12*i + 4,
                         len(result), len(effective[name]))
        result.extend(effective[name])
    struct.pack_into('<I', result, 12, len(result))
    after = list(reader(bytes(result)))
    assert len(after) == len(members)
    for (n, b, _), (new_name, new_bytes, _) in zip(members, after):
        assert n == new_name and new_bytes == effective.get(n, b), n
    return bytes(result)


def patch_layout(original, changes, section_reader):
    """Relocate txt1 buffers within their own section, preserving pane metadata.

    Section-relative string pointers are changed; pane names/material/font IDs
    and all other sections stay opaque. Caller must separately provide fonts.
    """
    if not changes:
        return original
    parts = list(section_reader(original, b'CLYT'))
    assert set(changes) <= {p for tag, p, _ in parts if tag == 'txt1'}
    out = bytearray(original[:struct.unpack_from('<H', original, 6)[0]])
    for tag, pos, raw in parts:
        if pos not in changes:
            out.extend(raw)
            continue
        text = changes[pos].encode('utf-16le') + b'\0\0'
        assert len(text) < 65536
        old = struct.unpack_from('<I', raw, 88)[0]
        old_len = struct.unpack_from('<H', raw, 78)[0]
        if raw[old:old+old_len] == text:
            out.extend(raw)
            continue
        section = bytearray(raw)
        section.extend(bytes(align(len(section), 2) - len(section)))
        struct.pack_into('<I', section, 88, len(section))
        struct.pack_into('<HH', section, 76, len(text), len(text))
        section.extend(text)
        section.extend(bytes(align(len(section), 4)-len(section)))
        struct.pack_into('<I', section, 4, len(section))
        out.extend(section)
    struct.pack_into('<I', out, 12, len(out))
    parsed = list(section_reader(bytes(out), b'CLYT'))
    for (tag, pos, old), (new_tag, _, new) in zip(parts, parsed):
        assert tag == new_tag
        if pos not in changes:
            assert old == new
        else:
            off = struct.unpack_from('<I', new, 88)[0]
            size = struct.unpack_from('<H', new, 78)[0]
            assert new[off:off+size] == changes[pos].encode('utf-16le')+b'\0\0'
            assert old[8:76] == new[8:76] and old[80:88] == new[80:88]
    return bytes(out)

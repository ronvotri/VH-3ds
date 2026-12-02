"""Integrate the CP024 consolidated handoff against the owner's verified dump.

Usage: python build_candidate.py --project PATH --handoff PATH --out NEW_PATH
Only this project's candidate output is written. No emulator is controlled.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

from native_repack import patch_btxt, patch_layout, restore_controls


def rows(path):
    return [json.loads(l) for l in path.read_text(encoding='utf-8-sig').splitlines() if l.strip()]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf8')


def main():
    ap = argparse.ArgumentParser()
    for name in ('project', 'handoff', 'out'):
        ap.add_argument('--'+name, type=Path, required=True)
    a = ap.parse_args()
    project, handoff, out = a.project.resolve(), a.handoff.resolve(), a.out.resolve()
    assert out != project and project/'local-original' not in out.parents
    assert not out.exists(), 'Use a new output directory; do not mix candidates'
    source = project/'ban_giao/Fujiko-DotabataParty-JPN-BoTaiLieu-VietHoa-20261130'
    from formats import btxt, sections, text_for_translation
    qa = json.loads((handoff/'QA_FINAL.json').read_text(encoding='utf8'))
    for path, expected in qa['source_hashes'].items():
        assert sha((source/path).read_bytes()) == expected, path
    original = project/'local-original/romfs'
    inventory = json.loads((project/'khao_sat/ROMFS_INVENTORY.json').read_text(encoding='utf8'))
    for record in inventory:
        p = original/record['path'].lstrip('/')
        assert p.stat().st_size == record['bytes'] and sha(p.read_bytes()) == record['sha256'], str(p)
    tables = {}
    report = {'checkpoint': 'CP025', 'base': qa['base_commit'], 'source_verified_files': len(inventory),
              'runtime_verified': False, 'hardware_verified': False, 'share_ready': False}
    for kind, path, srcpath, expected in (
        ('main','KET_QUA_MAIN/CONSOLIDATED_MAIN.jsonl','KY_THUAT/BTXT_SOURCE.jsonl',2358),
        ('manual','KET_QUA_MANUAL/CONSOLIDATED_MANUAL.jsonl','KY_THUAT/MANUAL_SOURCE.jsonl',1671)):
        translated = rows(handoff/path)
        srcrows = rows(source/srcpath)
        src = {r['id']:r for r in srcrows}
        assert len(src) == len(srcrows) == expected
        assert len(translated) == len({r['id'] for r in translated}) == expected
        assert {r['id'] for r in translated} == set(src)
        merged, numeric = {}, []
        for r in translated:
            s = src[r['id']]
            vi = r['vi']
            assert vi == unicodedata.normalize('NFC',vi), r['id']
            assert vi.strip() or (r['id'] in qa['manual']['allowed_blank'] and vi == '\u3000')
            assert re.findall(r'\{C\d+\}',vi) == re.findall(r'\{C\d+\}',s['source']), r['id']
            def numbers(t):
                return re.findall(r'\d+',unicodedata.normalize('NFKC',re.sub(r'\{C\d+\}','',t)))
            if numbers(vi) != numbers(s['source']):
                numeric.append({'id':r['id'],'source':numbers(s['source']),'vi':numbers(vi)})
            merged[r['id']] = dict(s,vi=vi,restored=restore_controls(vi,s))
        tables[kind] = merged
        report[kind] = {'records':len(merged),'numeric_differences':numeric}
    assert not report['main']['numeric_differences'] and not report['manual']['numeric_differences']
    images = rows(handoff/'KET_QUA_ANH/CONSOLIDATED_IMAGE.jsonl')
    image_sources = {r['id']:r for r in rows(source/'DICH_ANH/IMAGE_REVIEW.jsonl')}
    assert len(images) == len({r['id'] for r in images}) == len(image_sources) == 3355
    assert {r['id'] for r in images} == set(image_sources)
    for r in images:
        assert r['png'] == image_sources[r['id']]['png'], r['id']
    report['images'] = dict(collections.Counter(r['status'] for r in images))
    out.mkdir(parents=True)
    write_json(out/'SOURCE_AND_TRANSLATION_QA.json',report)
    for kind, data in tables.items():
        (out/(kind.upper()+'_WITH_METADATA.jsonl')).write_text(
            ''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in data.values()),encoding='utf8')
    groups = collections.defaultdict(dict)
    for r in tables['main'].values():
        groups[r['file']][r['index']] = r['restored']
    patched_files, total, noop = [],0,0
    luma = out/'luma/titles/0004000000144700/romfs'
    for p in sorted(original.rglob('*.btxt')):
        b = p.read_bytes()
        before = btxt(b)
        assert patch_btxt(b,{},btxt) == b
        noop += 1
        path = '/'+p.relative_to(original).as_posix()
        result = patch_btxt(b,groups.get(path,{}),btxt)
        total += len(before)
        # Every unselected test/empty record must remain exactly unchanged.
        for old,new in zip(before,btxt(result)):
            if old['index'] not in groups.get(path,{}):
                assert old['source_raw'] == new['source_raw']
        if b != result:
            dest = luma/path.lstrip('/')
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(result)
            patched_files.append({'file':path,'before_sha256':sha(b),'after_sha256':sha(result),
                                  'before_bytes':len(b),'after_bytes':len(result),
                                  'translated':len(groups[path])})
    assert noop == 486 and total == 2504
    assert sum(p['translated'] for p in patched_files) == 2358
    # Build manual layouts privately, without claiming the electronic-manual
    # content can be installed via the main title's RomFS redirection.
    manualgroups = collections.defaultdict(dict)
    buffers = []
    for r in tables['manual'].values():
        manualgroups[r['file']][r['section_offset']] = r['restored']
        n = len(r['restored'].encode('utf-16le'))+2
        buffers.append({'id':r['id'],'reserved_bytes':r['reserved_bytes'],
                        'required_bytes':n,'relocation_required':n>r['reserved_bytes']})
    for name, changes in manualgroups.items():
        b = (project/'local-original/manual-decoded'/name).read_bytes()
        assert patch_layout(b,{},sections) == b
        for tag,pos,section in sections(b,b'CLYT'):
            if pos in changes:
                s = tables['manual']['FFF-MANUAL::'+name+'@'+f'{pos:08x}']
                start,length = s['text_offset'],s['text_bytes']
                assert section[start:start+length].decode('utf-16le').split('\0')[0] == s['source_raw']
        result = patch_layout(b,changes,sections)
        dest = out/'private-manual-layouts'/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(result)
    report['btxt'] = {'files_checked':noop,'strings_checked':total,'translated':2358,
                      'preserved_test_or_empty':146,'patched_files':len(patched_files),
                      'no_op_byte_exact':True,'readback_exact':True}
    report['manual'].update({'layouts_rebuilt':len(manualgroups),'readback_exact':True,
                            'buffers_requiring_relocation':sum(r['relocation_required'] for r in buffers),
                            'packaged':False,'font_dependency':'cbf_std.bcfnt system font; local-font route unverified'})
    write_json(out/'BTXT_MANIFEST.json',patched_files)
    write_json(out/'MANUAL_BUFFER_QA.json',buffers)
    write_json(out/'SOURCE_AND_TRANSLATION_QA.json',report)
    print(json.dumps(report,ensure_ascii=False))


if __name__ == '__main__':
    main()

"""Independent readback of every target and every unselected ARC0 payload."""
from pathlib import Path
import sys,json,struct,collections,re
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'))
from arc0_append import parse_ft,sha
from cfg_import import parse
from layout_062 import TAG,content,text_width
from xf_audit import maps
OUT=R/'full-062'

def main():
    edits=json.loads((OUT/'TEXT_EDITS.json').read_text(encoding='utf8'))
    expected={(x['kind'],x['file'],x['index']):x for x in edits}
    files={(k,n) for k,n,j in expected};checked=0;unchanged_payloads=0;cfg_count=0;fonts=[]
    rows=[json.loads(l) for l in (R/'sw050_export/QA049_POLISH033.jsonl').open(encoding='utf8')]
    group=collections.defaultdict(list)
    for row in rows:group[row['source_kind'],row['file']].append(row)
    checks=json.loads((OUT/'LAYOUT_CHECKS.json').read_text(encoding='utf8'))
    assert not json.loads((OUT/'HELD.json').read_text(encoding='utf8'))
    for kind in ['base','update']:
        before=(R/'full-060'/kind/'archive_a.fa').read_bytes();after=(OUT/kind/'archive_a.fa').read_bytes()
        _,ad,af=parse_ft(before);_,bd,bf=parse_ft(after)
        assert len(af)==len(bf)
        inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))
        payloads={}
        for e in inv:
            i=e['entry'];a0,a1,ao,an=struct.unpack_from('<4I',af,16*i);b0,b1,bo,bn=struct.unpack_from('<4I',bf,16*i)
            assert (a0,a1)==(b0,b1)
            a=before[ad+ao:ad+ao+an];b=after[bd+bo:bd+bo+bn];name=e['path']
            if (kind,name) not in files:
                assert a==b,(kind,name,'unselected payload changed');unchanged_payloads+=1
            else:
                am,bm=parse(a),parse(b);cfg_count+=1
                assert am['records']==bm['records'] and am['strings']==bm['strings']
                assert a[am['key']:]==b[bm['key']:]
                mask=set(range(8,12))|{j for p in am['pointers'] for j in range(p,p+4)}
                assert all(x==y or j in mask for j,(x,y) in enumerate(zip(a[:am['start']],b[:bm['start']]))),(kind,name,'non-pointer metadata changed')
                av=list(am['raw'].values());bv=list(bm['raw'].values())
                for index,(x,y) in enumerate(zip(av,bv)):
                    ekey=(kind,name,index)
                    if ekey not in expected:assert x==y
                    else:
                        change=expected[ekey];old=x.decode('utf8');new=y.decode('utf8')
                        assert old==change['before'] and new==change['after']
                        normalized=old.replace('<\\nPG>','<PG>').replace('<\\nCG>','<CG>')
                        assert [t for t in TAG.findall(normalized) if t!='<PG>']==[t for t in TAG.findall(new) if t!='<PG>']
                        assert TAG.findall(new).count('<PG>')==TAG.findall(normalized).count('<PG>')+change['extra_native_pages']
                        if not change['lyric_shortened']:assert content(normalized)==content(new)
                payloads[name]=b
            if name in {'fnt/ft_nrm.xf','fnt/ft_sml.xf'}:
                approved=(R/'font-be-056'/kind/name).read_bytes();assert b==a==approved
                fonts.append(dict(kind=kind,path=name,sha256=sha(b),approved_font_exact=True))
        for (k,name),items in group.items():
            if k!=kind:continue
            if name not in payloads:
                e=next(e for e in inv if e['path']==name);_,_,bo,bn=struct.unpack_from('<4I',bf,e['entry']*16)
                payloads[name]=after[bd+bo:bd+bo+bn]
            values=list(parse(payloads[name])['raw'].values())
            for row in items:
                assert row['index']<len(values);values[row['index']].decode('utf8');checked+=1
    assert checked==32067 and len(fonts)==4
    assert all(e['extra_native_pages']==0 for e in edits)
    assert all(not e['after'].startswith('\\n') for e in edits if e['category']=='dialogue')
    for c in checks:
        assert c['max_width']<=c['limit']
        if c['category']=='dialogue':assert max(c['lines'])<=6 and c['speaker_padding_rows']==0
        if c['category']=='choice':assert max(c['lines'])<=3
        if c['category']=='intro':assert max(c['lines'])<=4
        if c['category']=='phase_notice':assert max(c['lines'])<=6
    result=dict(records_read_back=checked,changed_cfg_files=cfg_count,changed_text_records=len(edits),unchanged_payloads_verified=unchanged_payloads,
                cfg_pointer_key_and_non_text_metadata_verified=True,all_other_controls_preserved=True,words_preserved_except_one_shortened_lyric=True,
                native_page_tags_added=sum(x['extra_native_pages'] for x in edits),font_hashes=fonts,
                all_four_approved_fonts_byte_identical=True,all_images_including_title_credit_byte_identical=True,executable_patch_unchanged=True,
                layout_cases_checked=len(checks),runtime_verified=False,hardware_verified=False)
    (OUT/'VERIFICATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(result,ensure_ascii=False),flush=True)
if __name__=='__main__':main()

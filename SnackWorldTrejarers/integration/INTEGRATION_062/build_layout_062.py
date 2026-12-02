"""Cumulative CP060 -> CP062, native font metrics and strictly typed CFG edits."""
from pathlib import Path
import sys,json,struct,collections,re
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'))
from cfg_import import parse,rebuild,sha
from arc0_append import parse_ft,replace
from xf_audit import maps
from layout_062 import reflow,policy
OUT=R/'full-062';OUT.mkdir(exist_ok=True)

def main():
    rows=[json.loads(l) for l in (R/'sw050_export/QA049_POLISH033.jsonl').open(encoding='utf8')]
    groups=collections.defaultdict(list)
    for row in rows:groups[row['source_kind'],row['file']].append(row)
    edits=[];checks=[];held=[];arcreports=[];excluded=[]
    protected={x['id'] for x in json.loads((R/'full-060/VERIFY_TEXT.json').read_text(encoding='utf8'))['preserved_development_placeholders']}
    for kind in ['base','update']:
        fontmaps={name:maps((R/'font-be-056'/kind/'fnt'/f'{name}.xf').read_bytes())['maps']['large_unicode'] for name in ['ft_nrm','ft_sml']}
        arc=(R/'full-060'/kind/'archive_a.fa').read_bytes();_,data,ft=parse_ft(arc)
        inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))
        for e in inv:
            _,_,off,n=struct.unpack_from('<4I',ft,e['entry']*16)
            e.update(offset=data+off,bytes=n,sha256=sha(arc[data+off:data+off+n]))
        byname={e['path']:e for e in inv};targets={}
        for (k,name),items in groups.items():
            if k!=kind:continue
            e=byname[name];b=arc[e['offset']:e['offset']+e['bytes']];m=parse(b);values=list(m['raw'].items());target=dict(m['raw'])
            for row in items:
                off,raw=values[row['index']];old=raw.decode('utf8');p=policy(dict(row,vi=old))
                if p is None:continue
                if row['id'] in protected or '<IF_HERO>' in old:
                    excluded.append(dict(id=row['id'],reason='retained development placeholder' if row['id'] in protected else 'conditional inline markup retained'));continue
                # This lyric cannot fit two native subtitle rows at the
                # approved font size. Retain its meaning with a shorter line.
                adjusted=old
                if '/movie/' in name and row['index']==5 and old=='Thế giới là miền hoang dã trải dài vô tận, đang thử thách lòng can đảm của bạn.':
                    adjusted='Thế giới hoang dã rộng vô tận, đang thử thách lòng can đảm của bạn.'
                try:new,rep=reflow(adjusted,row,fontmaps[p[3]])
                except ValueError as error:
                    held.append(dict(id=row['id'],text=old,reason=str(error),category=p[0]));continue
                if rep and rep.get('held'):
                    held.append(dict(id=row['id'],text=old,reason=rep['held'],category=p[0]));continue
                if rep:checks.append(dict(id=row['id'],**rep))
                if new!=old:
                    target[off]=new.encode('utf8')
                    edits.append(dict(id=row['id'],kind=kind,file=name,index=row['index'],before=old,after=new,lyric_shortened=adjusted!=old,**rep))
            if target!=m['raw']:
                after=rebuild(b,m,target);am=parse(after)
                assert list(am['raw'].values())==list(target.values())
                assert after[am['key']:]==b[m['key']:]
                p=OUT/'cfg'/kind/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(after)
                targets[name]=after
        # Do not ship a partial build when a selected line still exceeds bounds.
        (OUT/'HELD.json').write_text(json.dumps(held,ensure_ascii=False,indent=2),encoding='utf8')
        if held:continue
        out,changed=replace(arc,inv,targets);dest=OUT/kind/'archive_a.fa';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(out)
        assert sha(dest.read_bytes())==sha(out)
        rep=dict(kind=kind,parent_sha256=sha(arc),sha256=sha(out),all_selected_and_unselected_payloads_verified=True,changes=changed)
        (OUT/f'{kind}_ARC0.json').write_text(json.dumps(rep,ensure_ascii=False,indent=2),encoding='utf8');arcreports.append(rep)
        print(kind,len(changed),'verified payloads',flush=True)
    (OUT/'TEXT_EDITS.json').write_text(json.dumps(edits,ensure_ascii=False,indent=2),encoding='utf8')
    (OUT/'LAYOUT_CHECKS.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf8')
    (OUT/'EXCLUDED.json').write_text(json.dumps(excluded,ensure_ascii=False,indent=2),encoding='utf8')
    summary=dict(checkpoint='CP062',parent='CP060',records=32067,layout_checked=len(checks),changed_records=len(edits),by_category=dict(collections.Counter(x['category'] for x in edits)),
                 extra_native_pages=sum(x.get('extra_native_pages',0) for x in edits),source_malformed_tags_repaired=[x['id'] for x in edits if x.get('source_tag_repair')],held=len(held),archives_built=len(arcreports),
                 font_family='Be Vietnam Pro SemiBold',approved_fonts_byte_identical=True,native_line_height=16,dialogue_speaker_padding_rows=0,executable_unchanged=True,runtime_verified=False)
    (OUT/'BUILD_REPORT.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(summary,ensure_ascii=False),flush=True)
    if held:raise SystemExit('Resolve HELD.json before packaging')
if __name__=='__main__':main()

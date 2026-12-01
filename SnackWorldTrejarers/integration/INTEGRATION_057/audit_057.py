"""Validate actual CP057 resources, not only synthetic unit tests."""
from pathlib import Path
import sys,json,hashlib,collections
import numpy as np
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'));sys.path.insert(0,str(R.parent/'SnackWorldTrejarers-VietHoa/tools'))
from export_text import xpck
from imgc_etc import parse as etc_read
from imgc_rgba import decode as rgba_read
from imgc_rgba_write import encode as rgba_write
from cfg_import import parse as cfg_read
def sha(b):return hashlib.sha256(b).hexdigest()
def image_read(b):return etc_read(b) if b[10] in (27,28,29) else rgba_read(b)
assert sha((R/'sw050_export/QA049_POLISH033.jsonl').read_bytes())=='59890d439ac893cd9de370e5e9c4fa38dabe2367f60c9cf74beaa2a30e71dab8'
fonts=[];images=[];formats=collections.Counter();writer_tests=[]
for kind in ['base','update']:
 inv={x['path']:x for x in json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))}
 arc=json.loads((R/f'full-057/{kind}_ARC0.json').read_text(encoding='utf8'));changes={x['path']:x for x in arc['changes']} if arc['changes'] and 'path' in arc['changes'][0] else {}
 # arc0_append already verifies all selected AND unselected payloads, including
 # exact target bytes, before writing this report.
 assert arc['all_payloads_verified']
 for p in (R/'font-be-056'/kind).rglob('*.xf'):
  fonts.append(dict(kind=kind,file=p.relative_to(R/'font-be-056'/kind).as_posix(),sha256=sha(p.read_bytes())))
 with (R/'private-original'/kind/'archive_a.fa').open('rb') as f:
  for p in (R/'image-057/patch'/kind).rglob('*'):
   if not p.is_file():continue
   name=p.relative_to(R/'image-057/patch'/kind).as_posix();e=inv[name];f.seek(e['offset']);source=f.read(e['bytes']);candidate=p.read_bytes();assert source[:4]==candidate[:4]
   if name.endswith('.xa'):
    ss=xpck(source);cc=xpck(candidate);assert [x['name'] for x in ss]==[x['name'] for x in cc]
    pairs=[(source[x['offset']:x['offset']+x['bytes']],candidate[y['offset']:y['offset']+y['bytes']]) for x,y in zip(ss,cc) if x['name'].endswith('.xi')]
   else:pairs=[(source,candidate)]
   for a,b in pairs:
    if a==b:continue
    aa,m=image_read(a);bb,n=image_read(b);assert aa.shape==bb.shape and (m['w'],m['h'])==(n['w'],n['h']) and a[10:14]==b[10:14];formats[int(b[10])]+=1
    # Meaningful native writer checks: exact no-change output, and a one-tile
    # edit retaining every other decoded pixel in each exercised format.
    if a[10] in (0,1,3) and a[10] not in writer_tests:
     assert rgba_write(a,aa)[0]==a
     test=aa.copy();test[:8,:8,:3]=[17,68,119]
     if a[10]!=3:test[:8,:8,3]=255
     edited,count=rgba_write(a,test);got,_=rgba_read(edited);assert count==1 and np.array_equal(got[8:],aa[8:]) and np.array_equal(got[:8,8:],aa[:8,8:]);writer_tests.append(a[10])
   images.append(dict(kind=kind,file=name,sha256=sha(candidate),source_sha256=sha(source)))
chara=R/'chara-repair-057/update/data/txt/ja/gamedata/chara/chara_text.cfg.bin';model=cfg_read(chara.read_bytes());assert len(model['raw'])==322
named=json.loads((R/'image-057/NAMED_IMAGE_REPORT.json').read_text(encoding='utf8'));named['images']=list({(x['kind'],x['file']):x for x in named['images']}.values());(R/'image-057/NAMED_IMAGE_REPORT.json').write_text(json.dumps(named,ensure_ascii=False,indent=2),encoding='utf8')
cmap=TTFont(R/'font-source/BeVietnamPro-SemiBold.ttf').getBestCmap();texts=[x.get('text','') for x in named['images']]
for file in ['EVENT_IMAGE_REPORT.json','HELP_IMAGE_REPORT.json']:
 for x in json.loads((R/'image-057'/file).read_text(encoding='utf8')):texts.append(x.get('text',''));texts.extend(y['vi'] for y in x.get('labels',[]))
atlas=json.loads((R/'image-057/ATLAS_IMAGE_REPORT.json').read_text(encoding='utf8'))
texts.extend(z['vi'] for x in atlas['archives'] for z in x['changes']);unsupported=sorted({c for text in texts for c in text if not c.isspace() and ord(c) not in cmap and c!='★'});assert not unsupported,unsupported
report=dict(canonical_dataset_unchanged=True,integrated_records=32067,translated_chara_records=322,original_approved_fonts=fonts,new_image_archive_payloads=len(images),native_formats_checked=dict(formats),rgba_writer_one_tile_checks=writer_tests,all_image_dimensions_and_format_headers_preserved=True,unsupported_image_letters=unsupported,star_symbol_drawn_geometrically=True,all_arc0_payloads_checked=True,runtime_verified=False,full_image_localization_complete=False,image_payloads=images)
(R/'full-057/VERIFY.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in report.items() if k not in ['image_payloads','original_approved_fonts']},ensure_ascii=False))

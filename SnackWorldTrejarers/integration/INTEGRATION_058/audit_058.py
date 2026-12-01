"""Read back the built archives, all new images and contextual name edits."""
from pathlib import Path
import json,sys,struct,re,collections
import numpy as np
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parent;OUT=R/'full-058';sys.path[:0]=[str(R/'tools-real'),str(R.parent/'SnackWorldTrejarers-VietHoa/tools')]
from arc0_append import parse_ft,sha
from export_text import xpck
from cfg_import import parse as cfg_read
from imgc_etc import parse as etc_read
from imgc_rgba import decode as rgba_read
def image_read(b):return etc_read(b) if b[10] in (27,28,29) else rgba_read(b)
assert sha((R/'sw050_export/QA049_POLISH033.jsonl').read_bytes())=='59890d439ac893cd9de370e5e9c4fa38dabe2367f60c9cf74beaa2a30e71dab8'
names=json.loads((R/'image-058/BOSS_NAME_TEXT_REPORT.json').read_text(encoding='utf8'));assert names['changed_records']==92 and names['cfg_files']==19
fonts=[];images=[];formats=collections.Counter();built_names=[]
for kind in ['base','update']:
 inv={e['path']:e for e in json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))};arc=(OUT/kind/'archive_a.fa').read_bytes();_,data,ft=parse_ft(arc);report=json.loads((OUT/f'{kind}_ARC0.json').read_text(encoding='utf8'));assert sha(arc)==report['sha256'] and report['all_payloads_verified']
 def payload(name):
  e=inv[name];_,_,off,length=struct.unpack_from('<4I',ft,e['entry']*16);return arc[data+off:data+off+length]
 for p in (R/'font-be-056'/kind).rglob('*.xf'):
  name=p.relative_to(R/'font-be-056'/kind).as_posix();expected=p.read_bytes();assert payload(name)==expected;fonts.append(dict(kind=kind,file=name,sha256=sha(expected),actual_archive_byte_identical=True))
 for item in names['files']:
  if item['kind']!=kind:continue
  b=payload(item['file']);assert sha(b)==item['candidate_sha256'];m=cfg_read(b);values=list(m['raw'].values())
  rows=[x for x in names['changes'] if x['source_kind']==kind and x['file']==item['file']]
  for x in rows:
   assert values[x['index']].decode('utf8')==x['vi'];assert re.findall('<[^<>]*>',x['before'])==re.findall('<[^<>]*>',x['vi']);built_names.append(x['id'])
 with (R/'private-original'/kind/'archive_a.fa').open('rb') as handle:
  for p in (R/'image-058/patch'/kind).rglob('*'):
   if not p.is_file():continue
   name=p.relative_to(R/'image-058/patch'/kind).as_posix();candidate=p.read_bytes();assert payload(name)==candidate;e=inv[name];handle.seek(e['offset']);original=handle.read(e['bytes'])
   if name.endswith('.xa'):
    ss=xpck(original);cc=xpck(candidate);assert [x['name'] for x in ss]==[x['name'] for x in cc];pairs=[(original[x['offset']:x['offset']+x['bytes']],candidate[y['offset']:y['offset']+y['bytes']]) for x,y in zip(ss,cc) if x['name'].endswith('.xi')]
   else:pairs=[(original,candidate)]
   for a,b in pairs:
    if a==b:continue
    aa,m=image_read(a);bb,n=image_read(b);assert aa.shape==bb.shape and (m['w'],m['h'])==(n['w'],n['h']) and a[10:14]==b[10:14];formats[int(b[10])]+=1
   images.append(dict(kind=kind,file=name,sha256=sha(candidate),actual_archive_byte_identical=True))
assert len(built_names)==92 and len(set(built_names))==92
texts=[x['vi'] for x in names['changes']]
boss=json.loads((R/'image-058/BOSS_REPORT.json').read_text(encoding='utf8'));assert len(boss)==32;texts += [x['text'] for x in boss]
menu=json.loads((R/'image-058/MENU_REPORT.json').read_text(encoding='utf8'));texts += [c['vi'] for x in menu['files'] for c in x['changes']]
for x in json.loads((R/'image-058/MENU_EDGE_REPORT.json').read_text(encoding='utf8')):texts += [c['vi'] for c in x['changes']]
for x in json.loads((R/'image-058/BANNER_REPORT.json').read_text(encoding='utf8')):texts+=x['names'];assert sha((R/'image-058/patch'/x['kind']/x['file']).read_bytes())==x['candidate_sha256']
cmap=TTFont(R/'font-source/BeVietnamPro-SemiBold.ttf').getBestCmap();missing=sorted({c for t in texts for c in t if not c.isspace() and ord(c) not in cmap});assert not missing,missing
result=dict(canonical_dataset_unchanged=True,contextual_boss_names_read_back_from_built_archives=92,boss_name_cfg_files=19,approved_game_fonts_byte_identical=fonts,new_image_archive_payloads=len(images),changed_image_members_by_native_format=dict(formats),image_dimensions_formats_and_member_names_preserved=True,rendered_letters_supported_by_approved_face=True,source_and_repaired_name_resources_inherited_from_CP057=True,all_arc0_selected_and_unselected_payloads_verified=True,runtime_verified=False,full_image_localization_complete=False,image_payloads=images)
(OUT/'VERIFY.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ['image_payloads','approved_game_fonts_byte_identical']},ensure_ascii=False),flush=True)

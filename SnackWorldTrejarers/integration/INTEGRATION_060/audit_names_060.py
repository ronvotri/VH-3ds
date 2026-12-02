"""Read back the user-selected English boss names from both built archives."""
from pathlib import Path
import collections,json,re,struct,sys
import numpy as np
R=Path(__file__).resolve().parent
sys.path[:0]=[str(R/'tools-real'),str(R.parent/'SnackWorldTrejarers-VietHoa/tools')]
from cfg_import import parse as cfg_read,sha,require
from arc0_append import parse_ft
from imgc_etc import parse as image_read

OUT=R/'full-060'
CANON=R/'sw050_export/QA049_POLISH033.jsonl'
require(sha(CANON.read_bytes())=='59890d439ac893cd9de370e5e9c4fa38dabe2367f60c9cf74beaa2a30e71dab8','canonical source changed')
rows=[json.loads(l) for l in CANON.open(encoding='utf8')]
report=json.loads((R/'image-060/BOSS_NAME_TEXT_REPORT.json').read_text(encoding='utf8'))
photos=json.loads((R/'image-059/BOSS_REPORT.json').read_text(encoding='utf8'))
require(len(photos)==32,'expected 32 gallery boss labels')
require(next(x['text'] for x in photos if x['file'].endswith('mv_photo128.xi'))=='Majin Drake','user-selected photo name drift')
ov={x['id']:x['vi'] for x in report['changes']}
plain=lambda s:re.sub(r'\s+',' ',re.sub('<[^<>]*>','',s).replace('\\n',' ')).strip()
def named(name,s):return bool(re.search(r'(?<!\w)'+re.escape(name)+r'(?!\w)',plain(s),re.I))
matrix=[]
for photo in sorted(photos,key=lambda x:x['file']):
 name=photo['text'];matching=[x for x in rows if named(name,x['source'])]
 missing=[x['id'] for x in matching if not named(name,ov.get(x['id'],x['vi']))]
 require(not missing,f'English boss name missing: {name}: {missing}')
 matrix.append(dict(name=name,photo=photo['file'],matching_source_records=len(matching),target_records=sum(named(name,ov.get(x['id'],x['vi'])) for x in rows),missing=missing))
require(not any(named('Mechawyrm',ov.get(x['id'],x['vi'])) for x in rows),'Mechawyrm alias still visible')
require(not any(re.search(r'\bGoDIVAs?\b',ov.get(x['id'],x['vi']),re.I) for x in rows),'GoDIVA alias still visible')
require(not any('The The ' in v for v in ov.values()),'duplicated article')
fonts=[];checked=[];images=[]
for kind in ['base','update']:
 inv={x['path']:x for x in json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))}
 arc=(OUT/kind/'archive_a.fa').read_bytes();_,data,ft=parse_ft(arc)
 arc_report=json.loads((OUT/f'{kind}_ARC0.json').read_text(encoding='utf8'))
 require(sha(arc)==arc_report['sha256'] and arc_report['all_payloads_verified'],'ARC0 digest/readback failure')
 def payload(name):
  e=inv[name];_,_,off,length=struct.unpack_from('<4I',ft,e['entry']*16)
  return arc[data+off:data+off+length]
 for f in (R/'font-be-056'/kind).rglob('*.xf'):
  name=f.relative_to(R/'font-be-056'/kind).as_posix()
  require(payload(name)==f.read_bytes(),'approved font changed: '+name)
  fonts.append(dict(kind=kind,file=name,sha256=sha(f.read_bytes())))
 for item in report['files']:
  if item['kind']!=kind:continue
  b=payload(item['file']);require(sha(b)==item['candidate_sha256'],'CFG digest failure')
  values=list(cfg_read(b)['raw'].values())
  for row in report['changes']:
   if row['source_kind']!=kind or row['file']!=item['file']:continue
   require(values[row['index']].decode('utf8')==row['vi'],'name readback failure')
   require(re.findall('<[^<>]*>',row['before'])==re.findall('<[^<>]*>',row['vi']),'control tags changed')
   # Name substitutions cannot alter line/page markers or timing arguments.
   require(row['before'].count('\\n')==row['vi'].count('\\n'),'literal linebreak changed')
   checked.append(row['id'])
 for photo in photos:
  if photo['kind']!=kind:continue
  b=payload(photo['file']);require(sha(b)==photo['candidate_sha256'],'photo not installed')
  a,m=image_read(b);require((m['w'],m['h'])==(256,256),'photo dimensions changed')
  images.append(dict(kind=kind,file=photo['file'],name=photo['text'],sha256=sha(b)))
require(len(fonts)==4,'expected four unchanged game fonts')
require(len(checked)==len(set(checked))==report['changed_records'],'name record count drift')
result=dict(canonical_dataset_unchanged=True,records_read_back=len(checked),cfg_files=len(report['files']),boss_name_matrix=matrix,approved_fonts_byte_identical=fonts,boss_photos_read_back=images,all_selected_unselected_arc0_payloads_checked=True,dialogue_control_tags_and_linebreaks_unchanged=True,runtime_verified=False,full_image_localization_complete=False)
(OUT/'VERIFY_NAMES.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
(R/'image-060/BOSS_NAME_MATRIX.json').write_text(json.dumps(matrix,ensure_ascii=False,indent=2),encoding='utf8')
print('Verified',len(checked),'name records;',len(images),'photos; 4 unchanged fonts; no exact-name mismatches',flush=True)

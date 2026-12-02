from pathlib import Path
import sys,json
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'))
from cfg_import import parse,sha
from arc0_append import replace
OUT=R/'full-060';OUT.mkdir(exist_ok=True);prior=json.loads((R/'full-056/REPORT.json').read_text(encoding='utf8'));name='data/txt/ja/gamedata/chara/chara_text.cfg.bin';repair=json.loads((R/'chara-repair-057/REPORT.json').read_text(encoding='utf8'))
for kind in ['base','update']:
 targets={}
 for row in prior['details']:
  if row['source_kind']!=kind or row['status']!='verified':continue
  b=(R/'full-056/cfg'/kind/row['file']).read_bytes();assert sha(b)==row['candidate_sha256'];parse(b);targets[row['file']]=b
 if kind=='update':
  b=(R/'chara-repair-057/update'/name).read_bytes();assert sha(b)==repair['candidate_sha256'];parse(b);targets[name]=b
 for row in json.loads((R/'image-060/BOSS_NAME_TEXT_REPORT.json').read_text(encoding='utf8'))['files']:
  if row['kind']!=kind:continue
  p=R/'image-060/cfg'/kind/row['file'];b=p.read_bytes();assert sha(b)==row['candidate_sha256'];parse(b);targets[row['file']]=b
 for root,pattern in [(R/'font-be-056'/kind,'*.xf'),(R/'ui-fix-056'/kind,'*.xa'),(R/'ui-extra-056'/kind,'*.xa'),(R/'image-057/patch'/kind,'*'),(R/'image-058/patch'/kind,'*'),(R/'image-059/patch'/kind,'*'),(R/'image-060/patch'/kind,'*')]:
  for p in root.rglob(pattern):
   if p.is_file():targets[p.relative_to(root).as_posix()]=p.read_bytes()
 source=(R/'private-original'/kind/'archive_a.fa').read_bytes();inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'));candidate,changes=replace(source,inv,targets);p=OUT/kind/'archive_a.fa';p.parent.mkdir(exist_ok=True);p.write_bytes(candidate);assert sha(p.read_bytes())==sha(candidate)
 (OUT/f'{kind}_ARC0.json').write_text(json.dumps(dict(sha256=sha(candidate),all_payloads_verified=True,changes=changes),ensure_ascii=False,indent=2),encoding='utf8');print(kind,len(changes),'changed payloads verified',flush=True)
names=json.loads((R/'image-060/BOSS_NAME_TEXT_REPORT.json').read_text(encoding='utf8'))
extra=sum((x['vi']!=x['source'])-(x['before']!=x['source']) for x in names['changes'])
report=dict(source_records=32067,integrated_records=32067,cfg_files=1868,changed_strings=prior['changed']+repair['changed']+extra,source_repair=repair,fonts_reused_from='font-be-056; no glyph changes',boss_name_consistency_records=names['changed_records'],boss_name_consistency_cfg_files=names['cfg_files'],all_images_complete=False,all_selected_unselected_payloads_checked=True,runtime_verified=False)
(OUT/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in report.items() if k!='source_repair'}))

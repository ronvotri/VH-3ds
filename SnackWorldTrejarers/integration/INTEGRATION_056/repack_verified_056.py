from pathlib import Path
import json,sys
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'))
from cfg_import import sha,parse
from arc0_append import replace
OUT=R/'full-056';report=json.loads((OUT/'REPORT.json').read_text(encoding='utf8'))
for kind in ['base','update']:
 targets={}
 for row in report['details']:
  if row['source_kind']!=kind or row['status']!='verified':continue
  p=OUT/'cfg'/kind/row['file'];b=p.read_bytes();assert sha(b)==row['candidate_sha256'];parse(b);targets[row['file']]=b
 for root,pattern in [(R/'font-be-056'/kind,'*.xf'),(R/'ui-fix-056'/kind,'*.xa'),(R/'ui-extra-056'/kind,'*.xa')]:
  for p in root.rglob(pattern):
   rel=p.relative_to(root).as_posix();assert rel not in targets;targets[rel]=p.read_bytes()
 source=(R/'private-original'/kind/'archive_a.fa').read_bytes();inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))
 candidate,changes=replace(source,inv,targets);p=OUT/kind/'archive_a.fa';p.write_bytes(candidate);assert sha(p.read_bytes())==sha(candidate)
 (OUT/f'{kind}_ARC0.json').write_text(json.dumps(dict(sha256=sha(candidate),all_payloads_verified=True,changes=changes),ensure_ascii=False,indent=2),encoding='utf8');print(kind,len(changes),'payloads replaced; every archive entry read back',flush=True)
report['font']='Approved Be Vietnam Pro glyphs retained exactly; missing punctuation and symbols appended only';report['ui_manual_archives']=len(json.loads((R/'ui-fix-056/REPORT.json').read_text(encoding='utf8')));extra=json.loads((R/'ui-extra-056/REPORT.json').read_text(encoding='utf8'));report['ui_extra_archives']=len(extra['archives']);report['ui_extra_labels']=sum(len(x['changes']) for x in extra['archives']);(OUT/'REPORT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')

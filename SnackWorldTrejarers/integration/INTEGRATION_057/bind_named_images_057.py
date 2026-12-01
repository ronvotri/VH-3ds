from pathlib import Path
import json,sys,collections,zlib
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'))
from cfg_import import parse,u32
from repair_chara_057 import repair
rows=[json.loads(s) for s in (R/'sw050_export/QA049_POLISH033.jsonl').read_text(encoding='utf8').splitlines()];groups=collections.defaultdict(list)
for x in rows:groups[x['source_kind'],x['file']].append(x)
names=collections.defaultdict(list)
for (kind,file),g in groups.items():
 b=(R/'private-original'/kind/'extracted'/file).read_bytes()
 if kind=='update' and file.endswith('/chara_text.cfg.bin'):b,_=repair(b)
 m=parse(b);by={x['pool_offset']:x for x in g}
 for x in g:
  if x.get('label_hash'):names[int(x['label_hash'],16)].append(dict(source_kind=kind,file=file,variant=x.get('variant',0),source=x['source'],vi=x['vi']))
 for tag,v,n in m['records'].values():
  if tag==0x2240ea93 and n in (14,15) and v+20 in m['pointers']:
   off=m['pointers'][v+20];x=by[off];names[u32(b,v)].append(dict(source_kind=kind,file=file,variant=u32(b,v+4),source=x['source'],vi=x['vi']))
output={};missing=[]
for kind in ['base','update']:
 inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))
 for e in inv:
  if '/mini_name/' not in e['path'] and '/telop_skill/' not in e['path']:continue
  stem=Path(e['path']).stem.removeprefix('mini_name_');tries=['name_'+stem,'name_'+stem.lower(),'NAME_'+stem,stem+'_name'];found=[]
  for key in tries:
   h=zlib.crc32(key.encode())
   if h in names:found=names[h];break
  if found:
   preferred=[x for x in found if x['source_kind']=='update'] or found;preferred=sorted(preferred,key=lambda x:x['variant']);output[kind+'::'+e['path']]=dict(key=key,choices=preferred)
  else:missing.append(dict(source_kind=kind,file=e['path']))
(R/'image-057/NAME_ASSET_BINDINGS.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf8');(R/'image-057/NAME_ASSET_UNBOUND.json').write_text(json.dumps(missing,ensure_ascii=False,indent=2),encoding='utf8');print('bound',len(output),'missing',len(missing));print('missing sample',missing[:15])

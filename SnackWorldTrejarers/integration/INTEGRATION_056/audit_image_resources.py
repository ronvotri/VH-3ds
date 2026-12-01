"""Catalog unique image resources and decode UI atlases for OCR/manual audit."""
from pathlib import Path
import sys,json,hashlib,collections
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'));sys.path.insert(0,str(R.parent/'SnackWorldTrejarers-VietHoa/tools'))
from export_text import xpck
from imgc_etc import parse
from imgc_rgb5551 import decode_xi
from imgc_rgba import decode as decode_rgba
OUT=R/'image-audit-056';OUT.mkdir(exist_ok=True);entries=[];unique={};errors=[]
for kind in ['base','update']:
 inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))
 with (R/'private-original'/kind/'archive_a.fa').open('rb') as f:
  for e in inv:
   if not (e['path'].endswith('.xi') or e['path'].startswith('data/menu/') and e['path'].endswith('.xa')):continue
   f.seek(e['offset']);b=f.read(e['bytes'])
   members=[dict(name='',offset=0,bytes=len(b))] if b[:4]==b'IMGC' else [x for x in xpck(b) if x['name'].endswith('.xi')]
   for m in members:
    v=b[m['offset']:m['offset']+m['bytes']];h=hashlib.sha256(v).hexdigest();entry=dict(source_kind=kind,file=e['path'],member=m['name'],sha256=h,bytes=len(v));entries.append(entry)
    if h in unique:continue
    p=OUT/'raw'/f'{h}.xi';p.parent.mkdir(exist_ok=True);p.write_bytes(v);unique[h]=dict(sha256=h,first=entry,format=v[10],bit_depth=v[13],width=int.from_bytes(v[16:18],'little'),height=int.from_bytes(v[18:20],'little'))
(OUT/'CATALOG.json').write_text(json.dumps(dict(entries=entries,unique=list(unique.values())),ensure_ascii=False,indent=2),encoding='utf8')
print('catalog',len(entries),'unique',len(unique),flush=True)
for idx,(h,item) in enumerate(unique.items()):
 e=item['first'];name=e['file']
 # Item/character icons are cataloged; prioritize screen text, menu atlases, tutorials and telops.
 priority=True  # Include mini-name strips and icons too; filenames do not prove absence of text.
 try:
  b=(OUT/'raw'/f'{h}.xi').read_bytes()
  existing=OUT/'png'/f'{h}.png'
  if existing.exists():item.update(status='decoded_for_text_audit',png=str(existing));continue
  if b[10] in (27,28,29):a,m=parse(b);image=Image.fromarray(a[:m['h'],:m['w']])
  elif b[10] in (0,1,3):a,m=decode_rgba(b);image=Image.fromarray(a[:m['h'],:m['w']])
  elif b[10]==2:
   a,m=decode_xi(b);image=Image.fromarray(np.stack([((a>>11)&31)*255//31,((a>>6)&31)*255//31,((a>>1)&31)*255//31,(a&1)*255],axis=-1).astype('uint8'))
  else:raise ValueError('unsupported pixel format '+str(b[10]))
  p=OUT/'png'/f'{h}.png';p.parent.mkdir(exist_ok=True);image.save(p);item.update(status='decoded_for_text_audit',png=str(p))
 except Exception as exc:item.update(status='decode_blocked',reason=str(exc));errors.append(item)
 if idx%100==0:print('decoded progress',idx,flush=True)
(OUT/'AUDIT.json').write_text(json.dumps(dict(resource_references=len(entries),unique_images=len(unique),counts=dict(collections.Counter(x['status'] for x in unique.values())),images=list(unique.values()),errors=errors),ensure_ascii=False,indent=2),encoding='utf8');print('done',dict(collections.Counter(x['status'] for x in unique.values())),flush=True)

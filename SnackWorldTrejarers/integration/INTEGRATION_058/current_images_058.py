"""Resolve effective update overrides and audit actual patched menu images."""
from pathlib import Path
import json,sys,hashlib,re,collections,time,unicodedata
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parent;OUT=R/'image-058';OUT.mkdir(exist_ok=True);(OUT/'png').mkdir(exist_ok=True)
sys.path[:0]=[str(R/'tools-real'),str(R.parent/'SnackWorldTrejarers-VietHoa/tools'),str(R.parent/'Xenoblade3D-Switch-KiemTra-20261123/ocr-deps')]
from export_text import xpck
from imgc_etc import parse
from imgc_rgba import decode
from rapidocr_onnxruntime import RapidOCR
def sha(b):return hashlib.sha256(b).hexdigest()
original=json.loads((R/'image-audit-056/CATALOG.json').read_text(encoding='utf8'))['entries'];up={a['path'] for a in json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat/update_arc0_inventory.json').read_text(encoding='utf8'))};effective=[a for a in original if (a['source_kind']=='update' or a['file'] not in up) and a['file'].startswith('data/menu/') and not any(s in a['file'] for s in ['/mini_name/','/telop_skill/','/ev_pic/'])]
catalog=[];blobs={}
for a in effective:
 kind,name,member=a['source_kind'],a['file'],a['member'];candidate=None
 for root in ['ui-fix-056','ui-extra-056','image-057/patch','image-058/patch']:
  p=R/root/kind/name
  if p.is_file():candidate=p
 if candidate:
  key=str(candidate)
  if key not in blobs:blobs[key]=candidate.read_bytes()
  b=blobs[key]
  if member:
   item=next(x for x in xpck(b) if x['name']==member);b=b[item['offset']:item['offset']+item['bytes']]
  digest=sha(b);p=OUT/'png'/(digest+'.png')
  if not p.exists() and b[10] in (0,1,3,27,28,29):
   data,m=parse(b) if b[10] in (27,28,29) else decode(b);Image.fromarray(data[:m['h'],:m['w']]).save(p)
 else:digest=a['sha256'];p=R/'image-audit-056/png'/(digest+'.png')
 if not p.exists():continue
 catalog.append(dict(a,sha256=digest,png=str(p),changed=digest!=a['sha256']))
(OUT/'CATALOG.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf8')
en=json.loads((R/'image-audit-056/OCR.json').read_text(encoding='utf8'));en={h:a['strings'] for h,a in en.items()}
for a in json.loads((R/'image-audit-056/PATCHED_OCR.json').read_text(encoding='utf8')):en[a['sha256']]=a['strings']
ja={h:a['strings'] for h,a in json.loads((R/'image-057/JAPANESE_OCR.json').read_text(encoding='utf8')).items()}
cachefile=OUT/'OCR.json';cache=json.loads(cachefile.read_text(encoding='utf8')) if cachefile.exists() else {};engines={};start=time.time();unique={a['sha256']:a for a in catalog}
for i,(h,a) in enumerate(unique.items()):
 record=cache.setdefault(h,{})
 for lang,known in [('en',en),('ja',ja)]:
  if lang in record:continue
  if h in known:record[lang]=known[h];continue
  if lang not in engines:engines[lang]=RapidOCR(**({'rec_model_path':str(R/'ocr-japan/japan_PP-OCRv4_rec_mobile.onnx')} if lang=='ja' else {}),intra_op_num_threads=4,inter_op_num_threads=1)
  im=Image.open(a['png']).convert('RGBA');flat=Image.new('RGBA',im.size,(65,65,65,255));flat.alpha_composite(im);scale=3 if max(im.size)<=1024 else 2
  result,_=engines[lang](np.array(flat.convert('RGB').resize((im.width*scale,im.height*scale))),text_score=.5);record[lang]=[dict(text=text,confidence=round(float(score),4),box=[[round(float(v)/scale,2) for v in pt] for pt in box]) for box,text,score in result or []]
 if i%20==0:cachefile.write_text(json.dumps(cache,ensure_ascii=False,indent=2),encoding='utf8');print(i,'/',len(unique),'seconds',round(time.time()-start),flush=True)
cachefile.write_text(json.dumps(cache,ensure_ascii=False,indent=2),encoding='utf8');print('Current effective menu image references',len(catalog),'unique',len(unique),flush=True)

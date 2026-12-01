from pathlib import Path
import sys,json,hashlib
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'));sys.path.insert(0,str(R.parent/'SnackWorldTrejarers-VietHoa/tools'));sys.path.insert(0,str(R.parent/'Xenoblade3D-Switch-KiemTra-20261123/ocr-deps'))
from export_text import xpck
from imgc_etc import parse
from rapidocr_onnxruntime import RapidOCR
OUT=R/'image-audit-056';engine=RapidOCR(intra_op_num_threads=4,inter_op_num_threads=1);results=[];cache={}
prior=OUT/'PATCHED_OCR.json'
if prior.exists():cache={x['sha256']:x['strings'] for x in json.loads(prior.read_text(encoding='utf8'))}
for root in [R/'ui-fix-056',R/'ui-extra-056']:
 for kind in ['base','update']:
  for path in (root/kind).rglob('*.xa'):
   b=path.read_bytes()
   for e in xpck(b):
    if not e['name'].endswith('.xi'):continue
    v=b[e['offset']:e['offset']+e['bytes']];h=hashlib.sha256(v).hexdigest();item=dict(source_kind=kind,file=path.relative_to(root/kind).as_posix(),member=e['name'],sha256=h)
    if h in cache:results.append(dict(item,strings=cache[h]));continue
    if v[10] not in (27,28,29):continue
    a,m=parse(v);im=Image.fromarray(a[:m['h'],:m['w']]);flat=Image.new('RGBA',im.size,(70,70,70,255));flat.alpha_composite(im);flat=flat.convert('RGB');scale=2 if max(im.size)<=1024 else 1
    found,_=engine(np.asarray(flat.resize((im.width*scale,im.height*scale))));strings=[dict(box=[[round(float(z)/scale,2) for z in p] for p in box],text=text,confidence=round(float(score),4)) for box,text,score in found or []];cache[h]=strings;results.append(dict(item,strings=strings))
   if len(results)%25<5:print('patched UI images audited',len(results),flush=True)
   (OUT/'PATCHED_OCR.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
print('Patched UI references',len(results),'unique',len(cache),flush=True)

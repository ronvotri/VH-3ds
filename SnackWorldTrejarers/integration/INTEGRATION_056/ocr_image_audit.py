from pathlib import Path
import sys,json,time,re
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'Xenoblade3D-Switch-KiemTra-20261123/ocr-deps'))
from rapidocr_onnxruntime import RapidOCR
OUT=R/'image-audit-056';audit=json.loads((OUT/'AUDIT.json').read_text(encoding='utf8'));engine=RapidOCR(intra_op_num_threads=4,inter_op_num_threads=1)
cachefile=OUT/'OCR.json';cache=json.loads(cachefile.read_text(encoding='utf8')) if cachefile.exists() else {};start=time.time()
items=[x for x in audit['images'] if x['status']=='decoded_for_text_audit']
for idx,item in enumerate(items):
 h=item['sha256']
 if h in cache:continue
 im=Image.open(item['png']).convert('RGBA');flat=Image.new('RGBA',im.size,(70,70,70,255));flat.alpha_composite(im);flat=flat.convert('RGB');scale=2 if max(im.size)<=1024 else 1
 result,_=engine(np.asarray(flat.resize((im.width*scale,im.height*scale))))
 cache[h]=dict(first=item['first'],strings=[dict(box=[[round(float(v)/scale,2) for v in p] for p in box],text=text,confidence=round(float(score),4)) for box,text,score in result or []],visual_review_required=True)
 if idx%20==0:
  cachefile.write_text(json.dumps(cache,ensure_ascii=False,indent=2),encoding='utf8');print(idx,'/',len(items),'seconds',round(time.time()-start),flush=True)
cachefile.write_text(json.dumps(cache,ensure_ascii=False,indent=2),encoding='utf8');print('OCR finished',len(cache),'images',flush=True)

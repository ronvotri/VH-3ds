from pathlib import Path
import sys,json,collections,time
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'Xenoblade3D-Switch-KiemTra-20261123/ocr-deps'))
from rapidocr_onnxruntime import RapidOCR
A=R/'image-audit-056';OUT=R/'image-057';OUT.mkdir(exist_ok=True);cat=json.loads((A/'CATALOG.json').read_text(encoding='utf8'))['entries'];up={x['path'] for x in json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat/update_arc0_inventory.json').read_text(encoding='utf8'))};queue={x['sha256'] for x in [json.loads(l) for l in (R/'full-056/IMAGES_REQUIRING_REVIEW.jsonl').read_text(encoding='utf8').splitlines()]}
selected={}
for x in cat:
 if x['source_kind']=='base' and x['file'] in up:continue
 priority=x['member'] or any(s in x['file'] for s in ['/mini_name/','/telop_skill/','/help/','/battle_telop/','/telop_result/','/ev_pic/','/img_fp_banner/','/telop_nfc/','/telop_plus_ultra/']) or x['sha256'] in queue
 if priority and (A/'png'/f"{x['sha256']}.png").exists():selected.setdefault(x['sha256'],dict(first=x,references=[]))['references'].append(x)
cachefile=OUT/'JAPANESE_OCR.json';cache=json.loads(cachefile.read_text(encoding='utf8')) if cachefile.exists() else {};engine=RapidOCR(rec_model_path=str(R/'ocr-japan/japan_PP-OCRv4_rec_mobile.onnx'),intra_op_num_threads=4,inter_op_num_threads=1);start=time.time()
for idx,(h,item) in enumerate(selected.items()):
 if h in cache:continue
 im=Image.open(A/'png'/f'{h}.png').convert('RGBA');flat=Image.new('RGBA',im.size,(60,60,60,255));flat.alpha_composite(im);scale=3 if max(im.size)<=1024 else 2
 result,_=engine(np.asarray(flat.convert('RGB').resize((im.width*scale,im.height*scale))),text_score=.45)
 cache[h]=dict(item,strings=[dict(text=s,confidence=round(float(c),4),box=[[round(float(v)/scale,2) for v in p] for p in box]) for box,s,c in result or []])
 if idx%20==0:cachefile.write_text(json.dumps(cache,ensure_ascii=False,indent=2),encoding='utf8');print(idx,'/',len(selected),'seconds',round(time.time()-start),flush=True)
cachefile.write_text(json.dumps(cache,ensure_ascii=False,indent=2),encoding='utf8');(OUT/'JAPANESE_SELECTION.json').write_text(json.dumps(list(selected.values()),ensure_ascii=False,indent=2),encoding='utf8');print('Done',len(cache),flush=True)

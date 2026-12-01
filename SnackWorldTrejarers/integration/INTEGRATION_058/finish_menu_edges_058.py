"""Finish neighboring and angled menu captions with explicit native masks."""
from pathlib import Path
import json,sys,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;OUT=R/'image-058';sys.path[:0]=[str(R/'tools-real'),str(R.parent/'SnackWorldTrejarers-VietHoa/tools'),str(R.parent/'Xenoblade3D-Switch-KiemTra-20261123/ocr-deps')]
from export_text import xpck
from imgc_etc import parse,encode
from build_font_candidate import xpck_rebuild,sha
import cv2
FONT=R/'font-source/BeVietnamPro-SemiBold.ttf';regions=json.loads((OUT/'MENU_JA_REGIONS.json').read_text(encoding='utf8'))
JOBS={159:('Cùng săn báu vật!',(135,73,375,102)),173:('Số khổng lồ',(662,366,893,410)),167:('Phòng chiến đấu',None),168:('Hạ toàn bộ quái vật!',None)}
def lettering(size,text):
 w,h=size;s=4;out=Image.new('RGBA',(w*s,h*s));d=ImageDraw.Draw(out)
 for fs in range(min(28,h-3),6,-1):
  f=ImageFont.truetype(str(FONT),fs*s);b=d.textbbox((0,0),text,font=f,stroke_width=s)
  if b[2]-b[0]<(w-3)*s and b[3]-b[1]<(h-2)*s:break
 else:raise ValueError(text)
 d.text(((w*s-b[2]+b[0])/2-b[0],(h*s-b[3]+b[1])/2-b[1]),text,font=f,fill='#fff0ce',stroke_fill='#251309',stroke_width=s);return out.resize((w,h),Image.Resampling.LANCZOS)
groups={}
for index,(vi,rect) in JOBS.items():
 item=regions[index];groups.setdefault((item['source_kind'],item['file']),[]).append((index,item,vi,rect))
report=[]
for (kind,name),jobs in groups.items():
 inv={x['path']:x for x in json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))};e=inv[name]
 with (R/'private-original'/kind/'archive_a.fa').open('rb') as f:f.seek(e['offset']);parent=f.read(e['bytes'])
 for root in ['ui-fix-056','ui-extra-056','image-057/patch','image-058/patch']:
  p=R/root/kind/name
  if p.exists():parent=p.read_bytes()
 members=xpck(parent);replacements={};details=[]
 for i,entry in enumerate(members):
  selected=[j for j in jobs if j[1]['member']==entry['name']]
  if not selected:continue
  b=parent[entry['offset']:entry['offset']+entry['bytes']];a,m=parse(b);assert m['alpha'];im=Image.fromarray(a)
  for index,item,vi,rect in selected:
   if rect:
    x,y,x1,y1=rect;im.paste((0,0,0,0),rect);im.alpha_composite(lettering((x1-x,y1-y),vi),(x,y))
   else:
    quad=np.array(item['ocr']['box'],np.float32);(cx,cy),(w,h),angle=cv2.minAreaRect(quad)
    if h>w:w,h=h,w;angle+=90
    w,h=math.ceil(w)+8,math.ceil(h)+8;theta=np.deg2rad(angle);u=np.array([np.cos(theta),np.sin(theta)]);v=np.array([-u[1],u[0]]);c=np.array([cx,cy]);q=np.array([c-u*w/2-v*h/2,c+u*w/2-v*h/2,c+u*w/2+v*h/2,c-u*w/2+v*h/2],np.float32);mask=np.zeros(a.shape[:2],np.uint8);cv2.fillConvexPoly(mask,np.round(q).astype(np.int32),255);arr=np.array(im);arr[mask>0]=0;im=Image.fromarray(arr);matrix=cv2.getPerspectiveTransform(np.array([[0,0],[w,0],[w,h],[0,h]],np.float32),q);tile=np.array(lettering((w,h),vi));layer=cv2.warpPerspective(tile,matrix,im.size,flags=cv2.INTER_CUBIC);im.alpha_composite(Image.fromarray(layer))
   details.append(dict(index=index,vi=vi,member=entry['name'],rect=rect,angled_native_label=rect is None))
  result,_=encode(b,np.array(im));got,after=parse(result);assert (after['w'],after['h'])==(m['w'],m['h']);replacements[i]=result;v=OUT/'edge-previews'/kind/Path(name).name/(entry['name']+'.png');v.parent.mkdir(parents=True,exist_ok=True);Image.fromarray(got).save(v)
 result=xpck_rebuild(parent,replacements);p=OUT/'patch'/kind/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(result);report.append(dict(kind=kind,file=name,parent_sha256=sha(parent),candidate_sha256=sha(result),changes=details))
(OUT/'MENU_EDGE_REPORT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print('Explicit edge/angled captions',sum(len(x['changes']) for x in report),flush=True)

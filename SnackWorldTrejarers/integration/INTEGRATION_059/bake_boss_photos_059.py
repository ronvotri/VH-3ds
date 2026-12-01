"""Localize flattened boss-name stickers in gallery thumbnails.
Keep native frames, photographic area and white lower panel dimensions.
Approved game XF fonts are never touched. Names reuse canonical noun records.
"""
from pathlib import Path
import json,sys,re,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;OUT=R/'image-059';sys.path[:0]=[str(R/'tools-real'),str(R.parent/'Xenoblade3D-Switch-KiemTra-20261123/ocr-deps')]
from imgc_etc import parse,encode
from imgc_rgba import decode
from imgc_rgba_write import encode as encode_rgba
import cv2
rows=[json.loads(l) for l in (R/'sw050_export/QA049_POLISH033.jsonl').open(encoding='utf8')]
base={x['index']:x for x in rows if x['source_kind']=='base' and x['file'].endswith('/chara/chara_text.cfg.bin')}
update={x['index']:x for x in rows if x['source_kind']=='update' and x['file'].endswith('/chara/chara_text.cfg.bin')}
# Photo number -> matching noun index, old sticker bounds. Bounds reviewed on
# the 256px source pictures, including tilted outlines and small title prefixes.
P={101:(245,(0,96,168,154)),102:(246,(0,95,170,154)),103:(247,(104,91,256,154)),104:(248,(52,92,256,154)),
105:('The Bandshees',(152,76,256,154)),106:('Donna & Prima',(120,69,256,154)),107:(253,(0,102,158,154)),108:(254,(0,100,116,154)),
109:(268,(130,101,256,154)),110:(269,(150,87,256,154)),111:(256,(0,91,182,154)),112:(258,(0,87,180,154)),
113:(263,(0,82,180,154)),114:(264,(0,101,130,154)),115:(265,(0,82,194,154)),116:(266,(0,82,204,154)),
117:(275,(0,84,184,154)),118:(277,(0,83,185,154)),119:(261,(0,83,182,154)),120:(262,(0,83,202,154)),
121:(272,(102,103,256,154)),122:(273,(0,89,194,154)),123:(259,(0,101,180,154)),124:(260,(94,102,256,154)),
125:(280,(0,83,210,154)),126:(('update',303),(0,82,210,154)),127:(274,(94,103,256,154)),128:('Majin Drake',(65,86,256,154)),
129:(('update',307),(120,101,256,154)),130:(('update',308),(0,87,220,154)),131:(279,(0,87,200,154)),132:(('update',291),(0,83,210,154))}
# Tight covers of complete original tilted stickers, reviewed at native size.
BOUNDS={101:(1,76,145,154),102:(0,69,155,154),103:(110,73,256,154),104:(48,68,256,154),105:(143,70,256,154),106:(112,67,256,154),107:(0,75,176,154),108:(0,76,112,154),109:(108,78,256,154),110:(142,72,256,154),111:(0,64,216,154),112:(0,59,182,154),113:(0,66,182,154),114:(0,92,148,154),115:(0,71,198,154),116:(0,73,218,154),117:(0,71,206,154),118:(0,57,211,154),119:(0,70,204,154),120:(0,68,224,154),121:(80,88,256,154),122:(0,73,256,154),123:(98,81,256,154),124:(96,81,256,154),125:(0,71,256,154),126:(0,68,256,154),127:(0,87,256,154),128:(63,84,256,154),129:(118,69,256,154),130:(0,69,256,154),131:(0,72,234,154),132:(0,72,256,154)}
P={n:(value[0],BOUNDS[n]) for n,value in P.items()}
FONT=R/'font-source/BeVietnamPro-SemiBold.ttf' 
def title(key):
 if isinstance(key,int):return base[key]['vi'],'canonical Base noun index '+str(key)
 if isinstance(key,tuple):return update[key[1]]['vi'],'canonical Update noun index '+str(key[1])
 return key,'reviewed collective/transliterated title; canonical individual names retained'
DETECTIONS=json.loads((R/'image-058/BOSS_TEXT_BOXES.json').read_text(encoding='utf8'))
EXTRA={111:[[(0,66),(218,108),(208,153),(0,110)]],113:[[(0,73),(168,117),(159,154),(0,110)]],112:[[(37,96),(179,127),(169,154),(29,124)]]}
def draw(im,rect,text,num):
 raw=DETECTIONS['mv_photo'+str(num)]+EXTRA.get(num,[]);boxes=[]
 for q in raw:
  a=np.array(q,np.float32);xx0,yy0=a.min(0);xx1,yy1=a.max(0);overlap=max(0,min(xx1,rect[2])-max(xx0,rect[0]))*max(0,min(yy1,rect[3])-max(yy0,rect[1]));area=max(1,(xx1-xx0)*(yy1-yy0))
  if overlap/area>=.65:boxes.append(a)
 assert boxes,num
 (cx,cy),(w,h),angle=cv2.minAreaRect(np.concatenate(boxes))
 if h>w:w,h=h,w;angle+=90
 # Native text-only plaque: follow the same angle as the Japanese sticker.
 # The small pad includes its original thick black/white outline.
 w=int(np.ceil(w))+(48 if num==105 else 22);h=int(np.ceil(h))+22;s=4;tmp=Image.new('RGBA',(w*s,h*s));d=ImageDraw.Draw(tmp)
 for fs in range(20,7,-1):
  f=ImageFont.truetype(str(FONT),fs*s);lines=[];line=''
  for word in text.split():
   test=(line+' '+word).strip()
   if line and f.getlength(test)>(w-30)*s:lines.append(line);line=word
   else:line=test
  if line:lines.append(line)
  bs=[d.textbbox((0,0),z,font=f,stroke_width=s) for z in lines];lh=max(z[3]-z[1] for z in bs)
  if len(lines)<=2 and (lh+s)*len(lines)<=(h-18)*s and max(b[2]-b[0] for b in bs)<=(w-28)*s:break
 else:raise ValueError((text,num))
 panel=Image.new('RGBA',(w*s,h*s));pd=ImageDraw.Draw(panel);pd.rounded_rectangle((0,0,w*s-1,h*s-1),radius=3*s,fill='#25170f',outline='#fff0d0',width=s)
 yy=(h*s-(lh+s)*len(lines))//2
 for line,b in zip(lines,bs):d.text(((w*s-b[2]+b[0])/2-b[0],yy-b[1]),line,font=f,fill='#fff0d0',stroke_width=s,stroke_fill='#100a05');yy+=lh+s
 tile=np.array(tmp.resize((w,h),Image.Resampling.LANCZOS));theta=np.deg2rad(angle);u=np.array([np.cos(theta),np.sin(theta)],np.float32);v=np.array([-u[1],u[0]],np.float32);c=np.array([cx,cy],np.float32);q=np.array([c-u*w/2-v*h/2,c+u*w/2-v*h/2,c+u*w/2+v*h/2,c-u*w/2+v*h/2],np.float32);matrix=cv2.getPerspectiveTransform(np.array([[0,0],[w,0],[w,h],[0,h]],np.float32),q);background=cv2.warpPerspective(np.array(panel.resize((w,h),Image.Resampling.LANCZOS)),matrix,im.size,flags=cv2.INTER_CUBIC)
 # Keep every English letter inside the visible photographic frame even when
 # the source Japanese plaque itself was intentionally cut at the frame edge.
 bb=Image.fromarray(tile[:,:,3]).getbbox();corners=np.array([[[bb[0],bb[1]],[bb[2],bb[1]],[bb[2],bb[3]],[bb[0],bb[3]]]],np.float32);projected=cv2.perspectiveTransform(corners,matrix)[0];lo=projected.min(0);hi=projected.max(0);shift=np.maximum(0,np.array([3,3])-lo)-np.maximum(0,hi-np.array([253,150]));move=np.eye(3);move[:2,2]=shift;foreground=cv2.warpPerspective(tile,move@matrix,im.size,flags=cv2.INTER_CUBIC);layer=Image.fromarray(background);layer.alpha_composite(Image.fromarray(foreground));array=np.array(layer);array[154:]=0;im.alpha_composite(Image.fromarray(array));ys,xs=np.where(array[:,:,3]>0);return fs,(int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1)

report=[]
for kind in ['base','update']:
 inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))
 with (R/'private-original'/kind/'archive_a.fa').open('rb') as f:
  for e in inv:
   m=re.fullmatch(r'data/menu/img_photo/mv_photo(\d+)\.xi',e['path'])
   if not m or int(m[1]) not in P:continue
   num=int(m[1]);key,rect=P[num];text,provenance=title(key);f.seek(e['offset']);b=f.read(e['bytes']);reader,writer=(parse,encode) if b[10] in (27,28,29) else (decode,encode_rgba);a,meta=reader(b);assert (meta['w'],meta['h'])==(256,256);im=Image.fromarray(a);fs,rect=draw(im,rect,text,num);new=np.array(im);x0,y0,x1,y1=rect;outside=np.ones(a.shape[:2],dtype=bool);outside[y0:y1,x0:x1]=False;assert np.array_equal(a[outside],new[outside]);out,tiles=writer(b,new);got,after=reader(out);assert (after['w'],after['h'])==(256,256) and out[10:14]==b[10:14];p=OUT/'patch'/kind/e['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(out);v=OUT/'boss-previews'/kind/(Path(e['path']).stem+'.png');v.parent.mkdir(parents=True,exist_ok=True);Image.fromarray(got).save(v)
   report.append(dict(kind=kind,file=e['path'],text=text,provenance=provenance,rect=rect,raster_size=fs,source_sha256=hashlib.sha256(b).hexdigest(),candidate_sha256=hashlib.sha256(out).hexdigest(),outside_sticker_pixels_preserved_before_native_encoding=True))
(OUT/'BOSS_REPORT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print('Boss photos',len(report),flush=True)

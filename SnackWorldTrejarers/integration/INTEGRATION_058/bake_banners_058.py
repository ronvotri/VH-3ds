"""Localize lottery advertisements and their native 120x128 shop variants.
Keep the original item illustrations, frame dimensions and archive member list.
"""
from pathlib import Path
import json,sys,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;OUT=R/'image-058';sys.path[:0]=[str(R/'tools-real'),str(R.parent/'SnackWorldTrejarers-VietHoa/tools')]
from imgc_etc import parse,encode
from imgc_rgba import decode
from imgc_rgba_write import encode as rgba_write
from export_text import xpck
from build_font_candidate import xpck_rebuild,sha
FONT=R/'font-source/BeVietnamPro-SemiBold.ttf'
NAMES={0:'Crystal Sword',1:'Dark Wand',2:'Clan Metal Bow',3:'Vermilion Shield',4:'Fair Limited Pure Axe',5:'Moonlight Knife',6:'Butamen Sticker'}
def text(im,rect,words,size=16,bg='#25170f',color='#fff2ce'):
 x,y,x1,y1=rect;w,h=x1-x,y1-y;s=4;tmp=Image.new('RGBA',(w*s,h*s),bg);d=ImageDraw.Draw(tmp)
 for fs in range(size,6,-1):
  f=ImageFont.truetype(str(FONT),fs*s);lines=[]
  for para in words.split('\n'):
   line=''
   for word in para.split():
    v=(line+' '+word).strip()
    if line and f.getlength(v)>(w-4)*s:lines.append(line);line=word
    else:line=v
   if line:lines.append(line)
  boxes=[d.textbbox((0,0),z,font=f) for z in lines];lh=max(b[3]-b[1] for b in boxes)
  if lh*len(lines)+s*(len(lines)-1)<=(h-2)*s and max(b[2]-b[0] for b in boxes)<=(w-2)*s:break
 else:raise ValueError(words)
 yy=(h*s-lh*len(lines)-s*(len(lines)-1))//2
 for line,b in zip(lines,boxes):d.text(((w*s-b[2]+b[0])/2-b[0],yy-b[1]),line,font=f,fill=color);yy+=lh+s
 im.alpha_composite(tmp.resize((w,h),Image.Resampling.LANCZOS),(x,y))
def badge(im,rect):
 text(im,rect,'Giải\nA',15,bg='#d8a629',color='#291500')
def wide(im,n):
 assert im.size==(512,128)
 text(im,(78,10,176,64),'Rút xăm',17,bg='#16456a',color='#fff2a0')
 text(im,(78,65,160,100),'Có tại\nHero Mart!',11)
 badge(im,(195,9,251,64));text(im,(346,13,438,65),'Trúng ngay!\nHàng giới hạn\nRút xăm',11)
 text(im,(160,66,440,120),NAMES[n],22)
 return im
def square(im,n):
 assert im.size==(120,128)
 text(im,(0,0,54,26),'Rút xăm',10,bg='#16456a',color='#fff2a0');badge(im,(0,34,42,66));text(im,(0,66,120,96),NAMES[n],14);text(im,(24,96,120,128),'Trúng ngay!\nHàng giới hạn',9)
 return im
def rw(b):return (parse,encode) if b[10] in (27,28,29) else (decode,rgba_write)
report=[]
for kind in ['base','update']:
 inv={x['path']:x for x in json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))}
 with (R/'private-original'/kind/'archive_a.fa').open('rb') as handle:
  for n in NAMES:
   name=f'data/menu/img_fp_banner/img_fp_banner{n:02d}_ja.xi'
   if name not in inv:continue
   e=inv[name];handle.seek(e['offset']);b=handle.read(e['bytes']);reader,writer=rw(b);a,m=reader(b);im=wide(Image.fromarray(a[:m['h'],:m['w']]),n);target=a.copy();target[:m['h'],:m['w']]=np.array(im);candidate,_=writer(b,target);got,after=reader(candidate);assert after['w']==512 and after['h']==128 and b[10:14]==candidate[10:14];p=OUT/'patch'/kind/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(candidate);v=OUT/'banner-previews'/kind/(Path(name).stem+'.png');v.parent.mkdir(parents=True,exist_ok=True);Image.fromarray(got).save(v);report.append(dict(kind=kind,file=name,names=[NAMES[n]],candidate_sha256=sha(candidate),source_sha256=sha(b)))
  name='data/menu/shop_d00.xa'
  if name not in inv:continue
  e=inv[name];handle.seek(e['offset']);source=handle.read(e['bytes']);original=source
  for root in ['ui-fix-056','ui-extra-056','image-057/patch']:
   p=R/root/kind/name
   if p.exists():original=p.read_bytes()
  current=OUT/'patch'/kind/name;parent=current.read_bytes() if current.exists() else original;members=xpck(parent);source_members=xpck(original);i=next(j for j,x in enumerate(members) if x['name']=='002.xi');x=members[i];s=source_members[i];b=parent[x['offset']:x['offset']+x['bytes']];old=original[s['offset']:s['offset']+s['bytes']];reader,writer=rw(b);a,m=reader(b);original_pixels,_=reader(old);im=Image.fromarray(a);grid=[(0,0,0),(120,0,2),(240,0,4),(360,0,6),(0,128,1),(120,128,3),(240,128,5)]
  for x0,y0,n in grid:
   card=Image.fromarray(original_pixels[y0:y0+128,x0:x0+120]);im.paste(square(card,n),(x0,y0))
  candidate,_=writer(b,np.array(im));got,after=reader(candidate);assert (after['w'],after['h'])==(m['w'],m['h']);result=xpck_rebuild(parent,{i:candidate});current.parent.mkdir(parents=True,exist_ok=True);current.write_bytes(result);v=OUT/'banner-previews'/kind/'shop_square_banners.png';v.parent.mkdir(parents=True,exist_ok=True);Image.fromarray(got).save(v);report.append(dict(kind=kind,file=name,member='002.xi',replaced_native_cards=grid,names=list(NAMES.values()),parent_sha256=sha(parent),candidate_sha256=sha(result),source_sha256=sha(source),native_card_size=[120,128]))
(OUT/'BANNER_REPORT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print('Banner payloads',len(report),'native shop cards',sum(len(x.get('replaced_native_cards',[])) for x in report),flush=True)

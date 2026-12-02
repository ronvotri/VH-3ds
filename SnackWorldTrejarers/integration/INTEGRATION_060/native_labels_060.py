"""Native resource compiler for reviewed Vietnamese labels; never writes XF fonts."""
from pathlib import Path
import collections,json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;OUT=R/'image-060'
sys.path[:0]=[str(R/'tools-real'),str(R.parent/'SnackWorldTrejarers-VietHoa/tools')]
from export_text import xpck
from imgc_etc import parse,encode
from imgc_rgba import decode
from imgc_rgba_write import encode as rgba_write
from build_font_candidate import xpck_rebuild,sha
FONT=R/'font-source/BeVietnamPro-SemiBold.ttf'
def read_image(b):return parse(b) if b[10] in (27,28,29) else decode(b)
def write_image(b,a):return (encode if b[10] in (27,28,29) else rgba_write)(b,a)
def label(size,text,maxsize=18,bg=None,fill='#fff2ce',stroke=True):
 w,h=size;s=4
 for fs in range(min(maxsize,h-1),5,-1):
  f=ImageFont.truetype(str(FONT),fs*s);sw=s if stroke and h>=15 else 0
  im=Image.new('RGBA',(w*s,h*s));d=ImageDraw.Draw(im);lines=[]
  for paragraph in text.split('\n'):
   line=''
   for word in paragraph.split():
    t=(line+' '+word).strip()
    if line and f.getlength(t)>(w-4)*s:lines.append(line);line=word
    else:line=t
   if line:lines.append(line)
  if not lines:return Image.new('RGBA',(w,h),bg or (0,0,0,0)),fs
  bs=[d.textbbox((0,0),t,font=f,stroke_width=sw) for t in lines];lh=max(b[3]-b[1] for b in bs);gap=s
  if max(b[2]-b[0] for b in bs)>(w-2)*s or lh*len(lines)+gap*(len(lines)-1)>(h-2)*s:continue
  if bg is not None:d.rectangle((0,0,w*s,h*s),fill=bg)
  yy=(h*s-lh*len(lines)-gap*(len(lines)-1))//2
  for t,b in zip(lines,bs):d.text(((w*s-b[2]+b[0])/2-b[0],yy-b[1]),t,font=f,fill=fill,stroke_width=sw,stroke_fill='#251509');yy+=lh+gap
  return im.resize((w,h),Image.Resampling.LANCZOS),fs
 raise ValueError(('label does not fit',size,text))
def original(kind,name):
 inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))
 e=next((x for x in inv if x['path']==name),None)
 if not e:return None
 with (R/'private-original'/kind/'archive_a.fa').open('rb') as h:h.seek(e['offset']);return h.read(e['bytes'])
def effective(kind,name,include060=False):
 b=original(kind,name)
 if b is None:return None
 for root in ['ui-fix-056','ui-extra-056','image-057/patch','image-058/patch','image-059/patch']+(['image-060/patch'] if include060 else []):
  p=R/root/kind/name
  if p.exists():b=p.read_bytes()
 return b
def save(kind,name,parent,replacements,report):
 result=xpck_rebuild(parent,replacements) if name.endswith('.xa') else replacements[0]
 p=OUT/'patch'/kind/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(result)
 if name.endswith('.xa'):
  a=xpck(parent);b=xpck(result);assert [x['name'] for x in a]==[x['name'] for x in b]
  for i,(x,y) in enumerate(zip(a,b)):
   if i not in replacements:assert parent[x['offset']:x['offset']+x['bytes']]==result[y['offset']:y['offset']+y['bytes']]
 report.append(dict(kind=kind,file=name,parent_sha256=sha(parent),candidate_sha256=sha(result),members_changed=len(replacements)))
def preview(im,name):
 p=OUT/'preview'/name;p.parent.mkdir(parents=True,exist_ok=True);im.save(p)

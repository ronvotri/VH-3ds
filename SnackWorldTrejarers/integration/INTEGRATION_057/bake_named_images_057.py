"""Bake static name/skill strips from verified name-ID bindings.
Native image dimensions/format are retained; game XF files are never written.
"""
from pathlib import Path
import json,sys,re,math,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'))
from imgc_etc import parse,encode
OUT=R/'image-057';bindings=json.loads((OUT/'NAME_ASSET_BINDINGS.json').read_text(encoding='utf8'))
MANUAL={
 'mini_name_eb000110':'Genie C','mini_name_ec005200b':'Antony','mini_name_cv003210d':'Emily','mini_name_cv003210a':'Hinano','mini_name_cv003210b':'Honoka','mini_name_cv003210c':'Nozomi','mini_name_cv002200a':'Peter Pancake','mini_name_gm001600':'Jarappy','mini_name_ec012100a':'Kyabeta',
 'mini_name_cp000120c':'Thắng tuyệt đối','mini_name_cp002930b':'Cô vợ trẻ','mini_name_cp002710a':'Cô bé điệu đà','mini_name_cp001100b':'Ông chú táo','mini_name_cp000120e':'Cậu bé hiền lành','mini_name_cp001100a':'Ông chú mê táo','mini_name_cp000110a':'Cậu bé chăm chỉ','mini_name_eb000510':"The 'Ire Bird",'mini_name_ec014400a':'Chàng sói','mini_name_cp000100a':'Cậu bé nghịch ngợm','mini_name_cp000120d':'Hiroshi tối thượng','mini_name_cp000120b':'Hoàng đế tối thượng','mini_name_cp000120a':'Nhóc có tên dài','Sp_ec000610_01':'Death Becomes You','mini_name_ec003350':'Coka','mini_name_cv000500a':'Vinegar đẹp trai',
 **{'mini_name_ec001300'+c:'Penguin Paladin '+c.upper() for c in 'abcde'}
}
FONT=R/'font-source/BeVietnamPro-SemiBold.ttf'
def plain(s):return re.sub(r'\[([^/\]]+)/[^\]]+\]',r'\1',re.sub('<[^>]*>','',s)).replace('\\n',' ').strip()
def wrap(s,font,width):
 result=[];line=''
 for word in s.split():
  candidate=(line+' '+word).strip()
  if line and font.getlength(candidate.replace('★','  '))>width:result.append(line);line=word
  else:line=candidate
 if line:result.append(line)
 return result
def draw_name(size,text,is_mini):
 w,h=size;scale=4;image=Image.new('RGBA',(w*scale,h*scale));d=ImageDraw.Draw(image)
 for fs in range(min(18,h-3),6,-1):
  f=ImageFont.truetype(str(FONT),fs*scale);lines=wrap(text,f,(w-12)*scale);boxes=[d.textbbox((0,0),line.replace('★','  '),font=f,stroke_width=scale) for line in lines];lh=max((b[3]-b[1] for b in boxes),default=0)
  if len(lines)<=2 and max((b[2]-b[0] for b in boxes),default=0)<=(w-10)*scale and len(lines)*lh+(len(lines)-1)*scale<=(h-3)*scale:break
 else:raise ValueError('name cannot fit: '+text)
 total=len(lines)*lh+(len(lines)-1)*scale;top=(h*scale-total)//2
 if is_mini:
  bandh=min(h*scale-2*scale,total+4*scale);yy=(h*scale-bandh)//2;d.polygon([(2*scale,yy+bandh//2),(8*scale,yy),(w*scale-8*scale,yy),(w*scale-2*scale,yy+bandh//2),(w*scale-8*scale,yy+bandh),(8*scale,yy+bandh)],fill='#251006')
 for i,(line,b) in enumerate(zip(lines,boxes)):
  xx=(w*scale-(b[2]-b[0]))/2-b[0];yy=top+i*(lh+scale)-b[1];fill='#ffffff' if is_mini else '#ffce39'
  d.text((xx,yy),line.replace('★','  '),font=f,fill=fill,stroke_fill='#180a02',stroke_width=scale if is_mini else 2*scale)
  # Two canonical names contain a star absent from the approved OFL face.
  # Draw that geometric symbol explicitly, rather than rasterizing a tofu box
  # or changing the approved typeface for any letters.
  for pos,ch in enumerate(line):
   if ch!='★':continue
   cx=xx+f.getlength(line[:pos].replace('★','  '))+f.getlength(' ');cy=top+i*(lh+scale)+lh/2;radius=min(fs*scale*.38,lh*.48)
   points=[(cx+math.sin(j*math.pi/5)*radius*(1 if j%2==0 else .42),cy-math.cos(j*math.pi/5)*radius*(1 if j%2==0 else .42)) for j in range(10)]
   d.polygon(points,fill=fill,outline='#180a02',width=scale)
 return image.resize((w,h),Image.Resampling.LANCZOS)
symbols_only='--repair-symbols' in sys.argv
report=json.loads((OUT/'NAMED_IMAGE_REPORT.json').read_text(encoding='utf8'))['images'] if symbols_only else [];unresolved=[]
for kind in ['base','update']:
 inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))
 with (R/'private-original'/kind/'archive_a.fa').open('rb') as f:
  for e in inv:
   name=e['path']
   if not name.endswith('.xi') or not any(x in name for x in ['/mini_name/','/telop_skill/']):continue
   stem=Path(name).stem;binding=bindings.get(kind+'::'+name)
   if stem=='mini_name_sys_unknown':
    if not symbols_only:report.append(dict(kind=kind,file=name,status='preserved_unknown_marker'))
    continue
   if stem in MANUAL:text=MANUAL[stem];provenance='visually reviewed alias/translation'
   elif binding:text=plain(binding['choices'][0]['vi']);provenance='exact CRC name-ID binding to canonical dataset'
   else:unresolved.append(dict(kind=kind,file=name));continue
   if symbols_only and '★' not in text:continue
   if not text or re.search('[ぁ-ヿ一-龯]',text):unresolved.append(dict(kind=kind,file=name,text=text));continue
   f.seek(e['offset']);source=f.read(e['bytes']);old,m=parse(source)
   if m['w']<64:report.append(dict(kind=kind,file=name,status='preserved_nontext_effect'));continue
   rendered=draw_name((m['w'],m['h']),text,'/mini_name/' in name);array=old.copy();array[:m['h'],:m['w']]=np.array(rendered);candidate,tiles=encode(source,array);got,after=parse(candidate);assert (after['w'],after['h'],after['alpha'])==(m['w'],m['h'],m['alpha'])
   p=OUT/'patch'/kind/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(candidate);assert p.read_bytes()==candidate;preview=OUT/'named-previews'/kind/Path(name).name;preview.parent.mkdir(parents=True,exist_ok=True);Image.fromarray(got[:m['h'],:m['w']]).save(preview.with_suffix('.png'))
   report=[row for row in report if (row['kind'],row['file'])!=(kind,name)]
   report.append(dict(kind=kind,file=name,status='localized',text=text,provenance=provenance,source_sha256=hashlib.sha256(source).hexdigest(),candidate_sha256=hashlib.sha256(candidate).hexdigest(),changed_tiles=tiles,geometric_star_fallback='★' in text))
(OUT/'NAMED_IMAGE_REPORT.json').write_text(json.dumps(dict(images=report,unresolved=unresolved,fonts_unchanged=True),ensure_ascii=False,indent=2),encoding='utf8');print('Localized',sum(x['status']=='localized' for x in report),'unresolved',len(unresolved),flush=True)

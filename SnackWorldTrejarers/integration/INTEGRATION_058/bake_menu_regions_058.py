"""Apply visually reviewed menu translations inside native image/UV bounds.
Read CP057, retain every unrelated XPCK member/tile, never write an XF font.
"""
from pathlib import Path
import json,sys,struct,math,collections
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;OUT=R/'image-058';sys.path[:0]=[str(R/'tools-real'),str(R.parent/'SnackWorldTrejarers-VietHoa/tools')]
from export_text import xpck
from imgc_etc import parse,encode
from imgc_rgba import decode
from imgc_rgba_write import encode as rgba_write
from imgc_rgb5551 import raw_l5
from build_font_candidate import xpck_rebuild,sha
from menu_plan_058 import PLAN
FONT=R/'font-source/BeVietnamPro-SemiBold.ttf'
OVERRIDE={143:(77,16,408,78),145:(110,172,244,204),148:(82,16,426,98),187:(266,230,360,256)}
SHORT={'Điểm cần':'Điểm','Số lượng cần':'SL cần','Chiêu Ma Vương':'Ma Vương','Nhấn giữ':'Giữ','Phong ấn':'Khóa','Tên thật':'Tên','Điều kiện tìm đội':'Điều kiện','Phần thưởng chính':'Thưởng chính','Cường hóa xong!!':'Cường hóa xong!','Vượt giới hạn!!':'Vượt giới hạn!','Đổi hiển thị':'Đổi','Đã mở nhiệm vụ đặc biệt!':'Nhiệm vụ đặc biệt!','Thiết bị đọc/ghi di động':'Thiết bị đọc/ghi','Đọc Jara và Snack':'Đọc Jara/Snack','Đăng ký Jara và Snack!':'Đăng ký Jara/Snack!','Jara Power 1':'Jara P1','Jara Power 3':'Jara P3','Ma vương hủy diệt! Aldante giáng thế!!':'Aldante giáng thế!!','Vượt giới hạn! Thử thách Dragon Knight!!':'Thử thách Dragon Knight!'}
SHORT.update({'Thưởng xu hướng':'Thưởng mốt','Drink/Cologne':'Tiêu hao','Bốc xăm một lượt':'Rút xăm','Phần thưởng chính':'Thưởng','Chọn Jara để trang bị!':'Chọn Jara trang bị','Thương hiệu nổi bật':'Hiệu nổi bật'})
regions=json.loads((OUT/'MENU_JA_REGIONS.json').read_text(encoding='utf8'));groups=collections.defaultdict(list)
for index,target in PLAN.items():
 a=regions[index];assert a['index']==index;groups[(a['source_kind'],a['file'])].append(dict(a,target=target.replace(' ♪','!')))
def uv_rects(b,members):
 rects=set()
 for e in members:
  if not e['name'].endswith('.pvb'):continue
  v=b[e['offset']:e['offset']+e['bytes']]
  if v[:4]!=b'XPVB':continue
  off,stride=struct.unpack_from('<HH',v,8)
  if stride!=20:continue
  vs=list(struct.iter_unpack('<5f',raw_l5(v[off:])))
  for j in range(0,len(vs)-3,4):
   g=vs[j:j+4];q=(min(z[3] for z in g),min(z[4] for z in g),max(z[3] for z in g),max(z[4] for z in g))
   if all(math.isfinite(z) and z==round(z) and 0<=z<=4096 for z in q) and q[0]<q[2] and q[1]<q[3]:rects.add(tuple(map(int,q)))
 return rects
def render(size,text,maxsize):
 w,h=size;s=4;vertical=h>max(25,w*2.4)
 if vertical:w,h=h,w
 for phrase in dict.fromkeys([text,SHORT.get(text,text)]):
  for fs in range(min(maxsize,h-2),6,-1):
   f=ImageFont.truetype(str(FONT),fs*s);tmp=Image.new('RGBA',(w*s,h*s));d=ImageDraw.Draw(tmp);lines=[];line='';stroke=s if h>=18 else 0;gap=s if h>=24 else 0
   for word in phrase.split():
    test=(line+' '+word).strip()
    if line and f.getlength(test)>(w-4)*s:lines.append(line);line=word
    else:line=test
   if line:lines.append(line)
   if not lines:continue
   bs=[d.textbbox((0,0),line,font=f,stroke_width=stroke) for line in lines];lh=max(b[3]-b[1] for b in bs)
   if len(lines)>2 or lh*len(lines)+gap*(len(lines)-1)>(h-1)*s or max(b[2]-b[0] for b in bs)>(w-2)*s:continue
   yy=(h*s-lh*len(lines)-gap*(len(lines)-1))//2
   for line,b in zip(lines,bs):d.text(((w*s-b[2]+b[0])/2-b[0],yy-b[1]),line,font=f,fill='#fff2ce',stroke_fill='#251309',stroke_width=stroke);yy+=lh+gap
   tmp=tmp.resize((w,h),Image.Resampling.LANCZOS)
   if vertical:tmp=tmp.transpose(Image.Transpose.ROTATE_90)
   return tmp,phrase,fs
 return None
report=[];skipped=[]
for (kind,name),items in groups.items():
 inv={x['path']:x for x in json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))};e=inv[name]
 with (R/'private-original'/kind/'archive_a.fa').open('rb') as handle:handle.seek(e['offset']);source=handle.read(e['bytes'])
 parent=source
 for root in ['ui-fix-056','ui-extra-056','image-057/patch']:
  p=R/root/kind/name
  if p.exists():parent=p.read_bytes()
 members=xpck(parent) if name.endswith('.xa') else [dict(name='',offset=0,bytes=len(parent))];rects=uv_rects(parent,members) if name.endswith('.xa') else set();replacements={};details=[]
 for i,memb in enumerate(members):
  selected=[a for a in items if a['member']==memb['name']]
  if not selected:continue
  b=parent[memb['offset']:memb['offset']+memb['bytes']];assert all(a['sha256']==sha(b) for a in selected),'CP057 image drift';reader,writer=(parse,encode) if b[10] in (27,28,29) else (decode,rgba_write);a,m=reader(b);im=Image.fromarray(a);used=[]
  for item in selected:
   points=item['ocr']['box'];xs=[z[0] for z in points];ys=[z[1] for z in points];ink=(min(xs),min(ys),max(xs),max(ys));area=max(1,(ink[2]-ink[0])*(ink[3]-ink[1]));qs=[q for q in rects if q[0]<=ink[0]+2 and q[1]<=ink[1]+2 and q[2]>=ink[2]-2 and q[3]>=ink[3]-2 and q[2]<=m['w'] and q[3]<=m['h'] and (q[2]-q[0])*(q[3]-q[1])<area*9]
   q=min(qs,key=lambda z:(z[2]-z[0])*(z[3]-z[1])) if qs else (max(0,math.floor(ink[0])-3),max(0,math.floor(ink[1])-3),min(m['w'],math.ceil(ink[2])+3),min(m['h'],math.ceil(ink[3])+3))
   # A large UV rectangle can contain both icon artwork and its caption. Only
   # repaint the ink region in that case; never erase the entire quest icon.
   if (q[2]-q[0])*(q[3]-q[1])>area*2.5:
    q=(max(q[0],math.floor(ink[0])-3),max(q[1],math.floor(ink[1])-3),min(q[2],math.ceil(ink[2])+3),min(q[3],math.ceil(ink[3])+3))
   if item['index'] in OVERRIDE:q=OVERRIDE[item['index']]
   else:
    # Adjacent captions can share a generous atlas UV cell. Split at the
    # midpoint between reviewed ink centers, retaining both translated labels.
    q=list(q);cx=(ink[0]+ink[2])/2;cy=(ink[1]+ink[3])/2
    for other in selected:
     if other is item or other['target']==item['target']:continue
     ox=[p[0] for p in other['ocr']['box']];oy=[p[1] for p in other['ocr']['box']];ob=(min(ox),min(oy),max(ox),max(oy));ocx=(ob[0]+ob[2])/2;ocy=(ob[1]+ob[3])/2
     if not(q[0]<ob[2] and q[2]>ob[0] and q[1]<ob[3] and q[3]>ob[1]):continue
     if abs(cy-ocy)>abs(cx-ocx)*.5:
      cut=(cy+ocy)/2
      if cy<ocy:q[3]=min(q[3],math.floor(cut))
      else:q[1]=max(q[1],math.ceil(cut))
     elif abs(cx-ocx)>1:
      cut=(cx+ocx)/2
      if cx<ocx:q[2]=min(q[2],math.floor(cut))
      else:q[0]=max(q[0],math.ceil(cut))
    q=tuple(q)
   if q[2]<=q[0] or q[3]<=q[1]:skipped.append(dict(index=item['index'],file=name,target=item['target'],reason='invalid partition; explicit review needed'));continue
   if any(q[0]<v[2] and q[2]>v[0] and q[1]<v[3] and q[3]>v[1] for v in used):skipped.append(dict(index=item['index'],file=name,text=item['ocr']['text'],target=item['target'],reason='overlapping reviewed region; inspect parent UV cell'));continue
   x0,y0,x1,y1=q;rendered=render((x1-x0,y1-y0),item['target'],max(10,min(24,round(ink[3]-ink[1])+2)))
   if rendered is None:skipped.append(dict(index=item['index'],file=name,text=item['ocr']['text'],target=item['target'],rect=q,reason='does not fit at >=7 native pixels'));continue
   layer,actual,fs=rendered;roi=a[y0:y1,x0:x1]
   if np.mean(roi[:,:,3]==0)>.12:bg=(0,0,0,0)
   else:
    # White lettering often outnumbers any one shade of a gradient button.
    # Estimate its colored background, excluding bright ink and dark outlines.
    flat=roi.reshape(-1,4);rgb=flat[:,:3].astype(np.int16);valid=(flat[:,3]>200)&(rgb.max(1)>45)&~((rgb.min(1)>210)&(rgb.max(1)-rgb.min(1)<40));choices=flat[valid]
    if len(choices):
     bins=(choices[:,:3]//16).astype(np.uint8);dominant=collections.Counter(map(tuple,bins.tolist())).most_common(1)[0][0];cluster=choices[np.all(bins==dominant,axis=1)];mean=cluster[:,:3].mean(0).round().astype(int);bg=(*map(int,mean),255)
    else:bg=(37,23,15,255)
   im.paste(bg,q);im.alpha_composite(layer,(x0,y0));used.append(q);details.append(dict(index=item['index'],member=memb['name'],source=item['ocr']['text'],vi=actual,requested=item['target'],rect=q,native_raster_size=fs,source_image_sha256=sha(b)))
  if used:
   new=np.array(im);c,tiles=writer(b,new);got,after=reader(c);assert (after['w'],after['h'])==(m['w'],m['h']) and c[10:14]==b[10:14];replacements[i]=c;v=OUT/'menu-previews'/kind/Path(name).name/(memb['name']+'.png' if memb['name'] else 'image.png');v.parent.mkdir(parents=True,exist_ok=True);Image.fromarray(got[:m['h'],:m['w']]).save(v)
 if replacements:
  result=xpck_rebuild(parent,replacements) if name.endswith('.xa') else replacements[0];p=OUT/'patch'/kind/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(result);report.append(dict(kind=kind,file=name,source_sha256=sha(source),parent_sha256=sha(parent),candidate_sha256=sha(result),changes=details))
(OUT/'MENU_REPORT.json').write_text(json.dumps(dict(files=report,skipped=skipped,approved_xf_fonts_unchanged=True,runtime_verified=False),ensure_ascii=False,indent=2),encoding='utf8');print('Menu payloads',len(report),'labels',sum(len(x['changes']) for x in report),'pending/overlap',len(skipped),flush=True)

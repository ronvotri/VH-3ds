"""Reviewed help illustration annotations. Coordinates are native pixels.

Only explicit text rectangles are replaced. Keep screenshots, control glyphs,
arrows, frame dimensions and IMGC format. XF font assets are never written.
"""
from pathlib import Path
import json,sys,hashlib,collections
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'))
from imgc_etc import parse,encode
from imgc_rgba import decode
from imgc_rgba_write import encode as encode_rgba
OUT=R/'image-057';FONT=R/'font-source/BeVietnamPro-SemiBold.ttf'
# (rectangle, Vietnamese text, size ceiling, background). None = transparent
# text-only annotation; 'sample' = dominant flat callout background.
P={
 'hlp_2060_002':[
  ((108,54,159,69),'Báo hiệu',10,'sample'),((69,69,160,111),'Báo vị trí cho\nngười chơi khác',11,'sample'),
  ((358,54,445,79),'Bản đồ quanh đây',11,'sample'),((358,91,446,109),'Giao tiếp',12,'sample'),((358,114,446,140),'Thu/phóng bản đồ',11,'sample'),((358,147,446,172),'Tua nhanh hội thoại',11,'sample')],
 'hlp_2070_001':[
  ((308,52,410,77),'Tấn công',12,'sample'),((308,81,410,100),'Jara Skill',12,'sample'),((336,116,438,140),'Giữ để tích lực',12,'sample'),((308,153,370,172),'Đỡ',12,'sample')],
 'hlp_2060_001':[
  ((95,49,263,76),'JP: dùng cho đòn đánh và Jara Skill',10,'sample'),((95,78,180,105),'Thanh kinh nghiệm',10,'sample'),((146,149,265,170),'HP: về 0 sẽ bất tỉnh',11,'sample')],
 'hlp_2070_002':[
  ((282,53,439,81),'Mục tiêu của địch',13,'sample'),((300,98,349,122),'Giữ +',11,'sample'),((375,93,448,126),'Đổi mục tiêu',11,'sample'),((300,146,349,169),'Giữ +',11,'sample'),((375,140,438,171),'Khiêu khích',11,'sample')],
 'hlp_2070_003':[
  ((370,56,444,83),'Xoay',12,'sample'),((370,99,445,125),'Đặt lại góc nhìn',11,'sample'),((370,143,445,169),'Đổi mức phóng',11,'sample')],
 'hlp_2060_003':[((82,85,192,113),'Mục tiêu nhiệm vụ',12,'sample')],
 'hlp_2100_001':[
  ((102,89,223,113),'Cologne: hỗ trợ',11,'sample'),((315,88,450,115),'Heal Drink: hồi HP',11,'sample'),((319,161,449,192),'Nạp năng lượng để hồi lượt',11,None)],
 'hlp_2160_002':[
  ((74,47,257,77),'Thanh Snack: thời gian triệu hồi',11,'sample'),((151,113,239,134),'HP của Snack',11,'sample'),((348,48,444,73),'Special Skill',12,'sample')],
 'hlp_2090_001':[((332,53,416,75),'Jara Break',12,'sample')],
 'hlp_2110_002':[((299,47,445,104),'Bất tỉnh trong chơi mạng?\nBạn sẽ hóa thành hồn ma!',13,None)],
 'hlp_2110_001':[
  ((96,46,223,99),'Nếu bạn bất tỉnh...\nHãy chờ đồng đội cứu!',12,None),((264,40,455,83),'Cứu đồng đội:\nđược tăng sức mạnh!',12,'#204053'),((199,158,240,185),'Nhấn\nliên tục',9,'sample'),((393,158,443,185),'Nhấn giữ',10,'sample')],
 'hlp_2150_001':[((176,167,316,184),'Khi lấy nét chuẩn, nhấn',10,'sample')],
 'hlp_2150_002':[
  ((340,48,442,75),'Có cơ hội chụp',11,'sample'),((340,77,442,96),'Quái vật thường',11,'sample'),((340,98,442,131),'Quái vật không thể chụp',11,'sample')],
 'hlp_2040_001':[((264,155,392,176),'Người giao nhiệm vụ phụ',10,'sample')],
 'hlp_0060_001':[((178,152,304,187),'Thiết bị đọc/ghi di động\ncho LEVEL5 TOUCH',11,'sample')],
 'hlp_0070_002':[((178,152,304,187),'Thiết bị đọc/ghi di động\ncho LEVEL5 TOUCH',11,'sample'),((316,47,430,81),'Nạp Mana!',17,None)],
 'hlp_0070_002_n':[((222,46,288,78),'Chạm!',16,None),((327,146,441,180),'Nạp Mana!',17,None)],
 'hlp_0060_001_n':[((223,46,290,78),'Chạm!',16,None)],
}

def paint(im,rect,text,size,bg):
 x0,y0,x1,y1=rect;w=x1-x0;h=y1-y0;assert 0<=x0<x1<=im.width and 0<=y0<y1<=im.height
 if bg=='sample':
  pixels=list(im.crop(rect).getdata());opaque=[p for p in pixels if p[3]>230];assert opaque
  bg=collections.Counter(opaque).most_common(1)[0][0]
 if bg is None:
  # Flattened labels over opaque screenshots need background reconstruction;
  # clearing alpha would punch a rectangular hole into the illustration.
  a=np.array(im);region=a[y0:y1,x0:x1];opaque=np.mean(region[:,:,3]>230)
  if opaque>.7:
   sys.path.insert(0,str(R.parent/'Xenoblade3D-Switch-KiemTra-20261123/ocr-deps'))
   import cv2
   mask=np.zeros(a.shape[:2],dtype=np.uint8);mask[y0:y1,x0:x1]=255
   rebuilt=cv2.inpaint(a[:,:,:3],mask,3,cv2.INPAINT_TELEA);a[y0:y1,x0:x1,:3]=rebuilt[y0:y1,x0:x1];im.paste(Image.fromarray(a))
  else:im.paste((0,0,0,0),rect)
 else:im.paste(bg,rect)
 s=4;tmp=Image.new('RGBA',(w*s,h*s));d=ImageDraw.Draw(tmp);stroke=0 if bg is not None else s
 for fs in range(size,6,-1):
  f=ImageFont.truetype(str(FONT),fs*s);lines=[]
  for paragraph in text.split('\n'):
   line=''
   for word in paragraph.split():
    test=(line+' '+word).strip()
    if line and f.getlength(test)>(w-2)*s:lines.append(line);line=word
    else:line=test
   if line:lines.append(line)
  boxes=[d.textbbox((0,0),t,font=f,stroke_width=stroke) for t in lines];lh=max(b[3]-b[1] for b in boxes)
  if len(lines)*(lh+s)<=h*s and max(b[2]-b[0] for b in boxes)<=(w-2)*s:break
 else:raise ValueError(('cannot fit',text,rect))
 yy=(h*s-len(lines)*(lh+s))//2
 for line,b in zip(lines,boxes):
  d.text(((w*s-b[2]+b[0])/2-b[0],yy-b[1]),line,font=f,fill='#fff1ca' if bg is None or bg=='#204053' else '#251508',stroke_width=stroke,stroke_fill='#241106');yy+=lh+s
 im.alpha_composite(tmp.resize((w,h),Image.Resampling.LANCZOS),(x0,y0))
 return fs

def main():
 report=[]
 for kind in ['base','update']:
  inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))
  with (R/'private-original'/kind/'archive_a.fa').open('rb') as handle:
   for e in inv:
    name=e['path'];stem=Path(name).stem
    if not name.startswith('data/menu/help/') or stem not in P:continue
    handle.seek(e['offset']);source=handle.read(e['bytes']);reader,writer=(parse,encode) if source[10] in (27,28,29) else (decode,encode_rgba);a,m=reader(source);im=Image.fromarray(a);details=[]
    for rect,text,size,bg in P[stem]:details.append(dict(rect=rect,vi=text,raster_size=paint(im,rect,text,size,bg)))
    candidate,tiles=writer(source,np.array(im));got,mm=reader(candidate);assert (mm['w'],mm['h'])==(m['w'],m['h']) and candidate[10:14]==source[10:14]
    p=OUT/'patch'/kind/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(candidate);preview=OUT/'help-previews'/kind/(stem+'.png');preview.parent.mkdir(parents=True,exist_ok=True);Image.fromarray(got[:m['h'],:m['w']]).save(preview)
    report.append(dict(kind=kind,file=name,labels=details,source_sha256=hashlib.sha256(source).hexdigest(),candidate_sha256=hashlib.sha256(candidate).hexdigest(),changed_tiles=tiles))
 (OUT/'HELP_IMAGE_REPORT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print('Help images',len(report),'annotation blocks',sum(len(x['labels']) for x in report))
if __name__=='__main__':main()

from pathlib import Path
import sys,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'));sys.path.insert(0,str(R.parent/'SnackWorldTrejarers-VietHoa/tools'))
from imgc_etc import parse,encode
from build_font_candidate import xpck_rebuild
from export_text import xpck
TTF=R.parent/'Xenoblade3D-Switch-KiemTra-20261123/font-source/NotoSans-SemiBold.ttf'
OUT=R/'ui-fix-056';OUT.mkdir(exist_ok=True)
def text(im,rect,s,fill='#ffcc3c',stroke='#351707',size=12,clear=True):
 x0,y0,x1,y1=rect;w=x1-x0;h=y1-y0
 if clear:im.paste((0,0,0,0),rect)
 if not s:return
 scale=4;tmp=Image.new('RGBA',(w*scale,h*scale));d=ImageDraw.Draw(tmp)
 while True:
  f=ImageFont.truetype(str(TTF),size*scale);box=d.textbbox((0,0),s,font=f,stroke_width=scale)
  if box[2]-box[0]<=w*scale and box[3]-box[1]<=h*scale:break
  size-=1;assert size>=5,s
 d.text(((w*scale-(box[2]-box[0]))/2-box[0],(h*scale-(box[3]-box[1]))/2-box[1]),s,font=f,fill=fill,stroke_width=scale,stroke_fill=stroke)
 tmp=tmp.resize((w,h),Image.Resampling.LANCZOS);im.alpha_composite(tmp,(x0,y0))

# Actual UV rectangles decoded from XPVB vertices, rather than guessed atlas bounds.
chara=[((108,840,220,856),'Ngoại hình'),((110,858,168,880),'Chiều cao'),((170,858,228,880),'Thể hình'),((0,882,144,902),'Tạo nhân vật'),((146,882,226,902),'Kiểu mặt'),((228,882,302,902),'Dáng mắt'),((298,882,390,902),'Màu sắc'),((0,904,144,924),'Ngoại hình'),((146,904,226,924),'Tên'),((228,904,308,922),'Nam'),((311,904,391,924),'Dáng mắt'),((0,926,68,946),'Giới tính'),((70,926,138,946),'Vóc dáng'),((146,926,226,946),'Giới tính'),((228,924,308,942),'Nữ'),((0,948,68,968),'Giọng'),((70,948,144,968),'Kiểu tóc'),((146,948,226,968),'Giọng'),((228,944,308,964),'Vóc dáng'),((0,970,74,990),'Kiểu mặt'),((76,970,144,990),'Đặc điểm'),((146,970,226,994),'Bắt đầu'),((228,966,308,986),'Kiểu tóc'),((100,994,132,1004),''),((154,1002,202,1024),'Thấp'),((204,1002,252,1024),'Cao')]
specs={
 ('title_u00.xa','002.xi'):[((57,131,180,144),'Việt hóa bởi Votri Valley','#ffffff','#102640',8)],
 ('title_d00.xa','000.xi'):[((380,88,503,112),'Chơi mới','#006d6c','#ffffff',15),((380,120,503,146),'Tiếp tục','#006d6c','#ffffff',15),((380,156,503,182),'Chơi mới','#ffc72e','#180900',15),((380,189,503,215),'Tiếp tục','#ffc72e','#180900',15)],
 ('chara_make_d00.xa','001.xi'):[(r,s,'#ffc72e','#3d1609',12) for r,s in chara],
 ('chara_make_u00.xa','000.xi'):[((0,0,143,22),'Tùy chỉnh','#ffc72e','#301507',14),((0,23,120,45),'Đổi diện mạo','#ffc72e','#301507',13)],
 ('fp_save_d00.xa','001.xi'):[((0,0,88,19),'Nhật ký','#ffffff','#183b60',12),((0,20,48,40),'Nhật ký','#ffc72e','#331604',11)],
 ('m_cmn_d00.xa','000.xi'):[((184,0,228,24),'Quay lại','#ffffff','#411c1a',10),((228,0,272,24),'Chọn','#ffffff','#411c1a',11),((184,24,228,48),'Thoát','#ffffff','#411c1a',11),((228,48,272,72),'Tiếp','#ffffff','#411c1a',11),((272,48,340,72),'Bỏ qua','#ffffff','#411c1a',11)],
}
# Further UI atlas labels, inspected in the decoded source atlas. Keep text in
# its original sprite cell; dynamic font files are not modified by this script.
common=specs[('m_cmn_d00.xa','000.xi')]
for rect,label in [
 ((48,0,108,24),'Nghe'),((110,0,180,24),'Cảnh'),((272,0,340,24),'Bỏ'),
 ((48,24,108,48),'Màu'),((110,24,180,48),'Trang sau'),((228,24,272,48),'Đồng ý'),((272,24,340,48),'Tự điền'),
 ((48,48,108,72),'Thao tác'),((110,48,180,72),'Làm mới'),((48,72,108,96),'Sắp xếp'),((110,72,180,96),'Bỏ'),((228,72,272,96),'Phát'),((272,72,340,96),'Tải về'),
 ((48,96,122,120),'Bộ Jara'),((48,120,122,144),'Chỉ số'),((228,96,272,120),'Trang bị'),((48,144,122,168),'Tạm dừng'),((228,120,272,144),'Xem'),((48,168,122,192),'Mặc định'),((228,144,272,168),'Thao tác'),((228,168,272,192),'Mua'),((48,192,122,216),'Đổi hết')]:
 common.append((rect,label,'#ffffff','#411c1a',10))
for n,label in enumerate(['Cũ nhất','Tên','Độ hiếm','Loại','Phòng thủ','Màu','Buster','Được rèn','Được chế','Độ bền','Thương hiệu','Cấp','Gắn kết','Bạn bè','Bộ','Số lượng','Kiểu','Loài']):
 y=n*14;common.append(((340,y,392,y+12),label,'#ffffff','#203024',8))
common.append(((392,0,448,12),'Mới nhất','#ffffff','#203024',8))
specs[('title_d00.xa','001.xi')]=[((0,0,136,32),'Nội dung thêm','#ffffff','#141d29',16),((0,34,136,66),'Nội dung thêm','#10d4a1','#ffffff',16),((0,68,136,100),'Nội dung thêm','#4fb7f1','#d9efff',16)]
specs[('fp_save_u00.xa','001.xi')]=[((168,32,256,56),'Địa điểm','#ffffff','#346419',13),((168,56,256,80),'Thời gian','#ffffff','#845321',13),((168,80,256,104),'Ngày lưu','#ffffff','#845321',13),((0,98,32,112),'Nhật ký','#ffffff','#35210b',7),((476,20,512,40),'Danh hiệu','#ffffff','#845321',7)]
specs[('title_dlc_d00.xa','002.xi')]=[((0,0,108,24),'Tải về','#ffffff','#198ecf',12),((108,0,174,24),'Mua','#ffffff','#eb8611',12),((0,206,188,230),'Nhập mã DLC','#ffca34','#301100',14),((0,232,188,256),'Mua DLC','#ffca34','#301100',14)]
reports=[]
for kind in ['base','update']:
 inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))
 with (R/'private-original'/kind/'archive_a.fa').open('rb') as f:
  for e in inv:
   name=Path(e['path']).name
   if not any(key[0]==name for key in specs) or not e['path'].startswith('data/menu/'):continue
   f.seek(e['offset']);b=f.read(e['bytes']);replacement={};changes=[]
   for i,x in enumerate(xpck(b)):
    entries=specs.get((name,x['name']))
    if not entries:continue
    xi=b[x['offset']:x['offset']+x['bytes']];a,m=parse(xi);im=Image.fromarray(a)
    for rect,s,fill,stroke,size in entries:text(im,rect,s,fill,stroke,size)
    updated,nt=encode(xi,np.array(im));replacement[i]=updated
    decoded,_=parse(updated);preview=OUT/'previews'/kind/name;preview.mkdir(parents=True,exist_ok=True);Image.fromarray(decoded).save(preview/Path(x['name']).with_suffix('.png'))
    changes.append(dict(member=x['name'],changed_tiles=nt,labels=[v[1] for v in entries]))
   if replacement:
    candidate=xpck_rebuild(b,replacement);p=OUT/kind/e['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(candidate);reports.append(dict(source_kind=kind,file=e['path'],changes=changes))
(OUT/'REPORT.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf8');print('UI archives',len(reports))

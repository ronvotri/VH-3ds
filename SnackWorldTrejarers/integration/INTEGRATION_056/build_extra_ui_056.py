"""Conservative exact-label OCR-assisted atlas patcher; emits review evidence.
Only known dictionary words with >=.85 OCR confidence and a tight native UV
rectangle are patched. Standalone ink boxes require >=.94 confidence.
Japanese/unrecognized text is left in the review queue.
"""
from pathlib import Path
import sys,json,math,struct,re
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'));sys.path.insert(0,str(R.parent/'SnackWorldTrejarers-VietHoa/tools'))
from export_text import xpck
from imgc_etc import parse,encode
from imgc_rgb5551 import raw_l5
from build_font_candidate import xpck_rebuild,sha
OUT=R/'ui-extra-056';OUT.mkdir(exist_ok=True);catalog=json.loads((R/'image-audit-056/CATALOG.json').read_text(encoding='utf8'));ocr=json.loads((R/'image-audit-056/OCR.json').read_text(encoding='utf8'))
D={'options':'Tùy chọn','help':'Hướng dẫn','diary':'Nhật ký','my menu':'Cá nhân','movies':'Phim','trade':'Trao đổi','book':'Sổ tay','loading':'Đang tải','world map':'Bản đồ','position':'Vị trí','players':'Người chơi','guests':'Khách','yes':'Có','no':'Không','cancel':'Hủy','ok!':'Đồng ý','left':'Trái','right':'Phải','rotate':'Xoay','zoom in':'Phóng to','zoom out':'Thu nhỏ','life points':'Sinh lực','quest received!':'Đã nhận nhiệm vụ!','quest cleared!':'Hoàn thành nhiệm vụ!','congratulations!!':'Xin chúc mừng!!','record book':'Sổ ghi chép','recordbook':'Sổ ghi chép','my profile':'Hồ sơ','my ranking':'Xếp hạng','friends list':'Bạn bè','block list':'Danh sách chặn','normal':'Thường','inverse':'Đảo chiều','slow':'Chậm','med':'Vừa','fast':'Nhanh','rank':'Hạng','passwords':'Mật mã','delivery':'Bưu phẩm','notifications':'Thông báo','traits':'Đặc tính','medals':'Huy chương','permits':'Giấy phép','points':'Điểm','beauty':'Nhan sắc','charm':'Duyên dáng','luck':'May mắn','complete':'Hoàn tất','master':'Bậc thầy','people':'Nhân vật','head':'Đầu','body':'Thân','other':'Khác','bond':'Gắn kết','armory':'Kho đồ','recorded':'Đã ghi nhận','outfitter':'Tiệm đồ','mart':'Cửa hàng','bar':'Quán rượu','smith':'Thợ rèn','inn':'Nhà trọ','oracle':'Tiên tri','hotel':'Khách sạn','mall':'Khu mua sắm','flea fair':'Chợ trời','dojo':'Võ đường','menu':'Menu','quest':'Nhiệm vụ','back':'Quay lại','close':'Đóng','accept':'Chọn','attack':'Tấn công','defense':'Phòng thủ','equipment':'Trang bị','items':'Vật phẩm','status':'Trạng thái','save':'Lưu','load':'Tải','name':'Tên','level':'Cấp','owned':'Đã có','world':'Thế giới','battle':'Chiến đấu','style':'Phong cách','search':'Tìm kiếm','set':'Bộ','get!':'Nhận được!'}
FONT=R.parent/'Xenoblade3D-Switch-KiemTra-20261123/font-source/NotoSans-SemiBold.ttf'
D['questreceived!']='Đã nhận nhiệm vụ!'
D['new']='Mới'
D.update({'goal':'Mục tiêu','permit received!':'Đã nhận giấy phép!','continue':'Tiếp tục','story':'Cốt truyện','latest fashion':'Thời trang mới','brand':'Thương hiệu','colour':'Màu'})
review=R/'image-audit-056/PATCHED_OCR.json'
reviewed={(x['source_kind'],x['file'],x['member']):x['strings'] for x in json.loads(review.read_text(encoding='utf8'))} if review.exists() else {}
def uv_rects(b,members):
 rects=set()
 for x in members:
  if not x['name'].endswith('.pvb'):continue
  v=b[x['offset']:x['offset']+x['bytes']]
  if v[:4]!=b'XPVB':continue
  offset,stride=struct.unpack_from('<HH',v,8)
  if stride!=20:continue
  raw=raw_l5(v[offset:]);vs=[struct.unpack_from('<5f',raw,i) for i in range(0,len(raw),20)]
  for i in range(0,len(vs)-3,4):
   g=vs[i:i+4];u=[p[3] for p in g];t=[p[4] for p in g];q=(min(u),min(t),max(u),max(t))
   if all(math.isfinite(z) and z==round(z) and 0<=z<=4096 for z in q) and q[0]<q[2] and q[1]<q[3]:rects.add(tuple(map(int,q)))
 return rects
def paint(im,rect,s,color):
 x0,y0,x1,y1=rect;w=x1-x0;h=y1-y0;tmp=Image.new('RGBA',(w*4,h*4));d=ImageDraw.Draw(tmp);size=min(16,h-2)
 while size>=6:
  f=ImageFont.truetype(str(FONT),size*4);bb=d.textbbox((0,0),s,font=f,stroke_width=4)
  if bb[2]-bb[0]<=(w-2)*4 and bb[3]-bb[1]<=(h-2)*4:break
  size-=1
 if size<6:raise ValueError('translated label would be too small')
 im.paste((0,0,0,0),rect)
 d.text(((w*4-bb[2]+bb[0])/2-bb[0],(h*4-bb[3]+bb[1])/2-bb[1]),s,font=f,fill=color,stroke_fill='#29190b',stroke_width=4);im.alpha_composite(tmp.resize((w,h),Image.Resampling.LANCZOS),(x0,y0))
reports=[];skipped=[]
for kind in ['base','update']:
 inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'));refs={(x['file'],x['member']):x['sha256'] for x in catalog['entries'] if x['source_kind']==kind}
 with (R/'private-original'/kind/'archive_a.fa').open('rb') as f:
  for e in inv:
   name=e['path']
   if not name.startswith('data/menu/') or not name.endswith('.xa') or '/s_skin_' in name or (R/'ui-fix-056'/kind/name).exists():continue
   f.seek(e['offset']);b=f.read(e['bytes']);members=xpck(b);rects=uv_rects(b,members);replacements={};changes=[]
   for i,x in enumerate(members):
    digest=refs.get((name,x['name']));det=ocr.get(digest,{}).get('strings',[])+reviewed.get((kind,name,x['name']),[])
    if name.endswith('fp_config_d00.xa'):
     det=[dict(d,text='Inverse') if d['text'].strip().lower() in ('mverse','nverse') else d for d in det]
    candidates=[d for d in det if d['confidence']>=.85 and re.sub(r'\s+',' ',d['text']).strip().lower() in D]
    if not candidates:continue
    xi=b[x['offset']:x['offset']+x['bytes']]
    if xi[10] not in (27,28,29):continue
    arr,m=parse(xi);im=Image.fromarray(arr);used=[]
    for d in candidates:
     s=d['text'];target=D[re.sub(r'\s+',' ',s).strip().lower()];xs=[p[0] for p in d['box']];ys=[p[1] for p in d['box']];box=(min(xs),min(ys),max(xs),max(ys));area=max(1,(box[2]-box[0])*(box[3]-box[1]))
     possible=[q for q in rects if q[0]<=box[0]+1 and q[1]<=box[1]+1 and q[2]>=box[2]-1 and q[3]>=box[3]-1 and (q[2]-q[0])*(q[3]-q[1])<=area*2.8 and q[2]<=m['w'] and q[3]<=m['h']]
     if not possible and d['confidence']>=.94 and box[2]-box[0]<=220 and box[3]-box[1]<=40:
      # High-confidence standalone label: remain inside its original detected
      # ink bounds, rather than clearing a larger button/background UV cell.
      possible=[(max(0,int(math.floor(box[0]))-1),max(0,int(math.floor(box[1]))-1),min(m['w'],int(math.ceil(box[2]))+1),min(m['h'],int(math.ceil(box[3]))+1))]
     if not possible:continue
     q=min(possible,key=lambda q:(q[2]-q[0])*(q[3]-q[1]))
     if any(q[0]<a[2] and q[2]>a[0] and q[1]<a[3] and q[3]>a[1] for a in used):continue
     colors=arr[q[1]:q[3],q[0]:q[2],:3];bright=colors.max(axis=2);mask=bright>160;color='#ffffff'
     if np.any(mask):
      mean=colors[mask].mean(axis=0)
      if mean[0]>mean[2]*1.25 and mean[1]>mean[2]*1.2:color='#ffcb36'
     try:paint(im,q,target,color)
     except ValueError as ex:skipped.append(dict(file=name,member=x['name'],text=s,reason=str(ex)));continue
     used.append(q);changes.append(dict(member=x['name'],source=s,vi=target,confidence=d['confidence'],uv=list(q)))
    if used:
     candidate,n=encode(xi,np.array(im));replacements[i]=candidate;decoded,_=parse(candidate);p=OUT/'previews'/kind/Path(name).name;p.mkdir(parents=True,exist_ok=True);Image.fromarray(decoded).save(p/Path(x['name']).with_suffix('.png'))
   if replacements:
    candidate=xpck_rebuild(b,replacements);p=OUT/kind/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(candidate);reports.append(dict(source_kind=kind,file=name,sha256=sha(candidate),changes=changes))
(OUT/'REPORT.json').write_text(json.dumps(dict(archives=reports,skipped=skipped,runtime_verified=False),ensure_ascii=False,indent=2),encoding='utf8');print('Additional UI archives',len(reports),'labels',sum(len(x['changes']) for x in reports),flush=True)

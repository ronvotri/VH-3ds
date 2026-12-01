"""Add exact, high-confidence labels to unchanged native transparent UV cells.
Read the latest CP056 archive so no approved text/image changes are overwritten.
Reject opaque art cells, changed CP056 cells, overlaps, and labels too small to fit.
"""
from pathlib import Path
import sys,json,re,unicodedata,struct,math,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'));sys.path.insert(0,str(R.parent/'SnackWorldTrejarers-VietHoa/tools'))
from export_text import xpck
from imgc_etc import parse,encode
from imgc_rgb5551 import raw_l5
from build_font_candidate import xpck_rebuild
FONT=R/'font-source/BeVietnamPro-SemiBold.ttf';OUT=R/'image-057'
def norm(s):return re.sub(r'\s+','',unicodedata.normalize('NFKC',s)).lower()
D={norm(k):v for k,v in json.loads((OUT/'EXISTING_JA_VI.json').read_text(encoding='utf8')).items() if len(v)<65}
D.update({norm(k):v for k,v in {
 'メインメニュー':'Menu chính','プロフィール':'Hồ sơ','メニュー':'Menu','コミュニケーション':'Giao tiếp','モンスター選択':'Chọn quái vật','ステータス':'Trạng thái','フレンド':'Bạn bè','設定':'Cài đặt','せってい':'Cài đặt','セーブ中':'Đang lưu','封印':'Phong ấn','チャージ':'Tích lực','順番を決めろ!':'Chọn thứ tự!','トレード!':'Trao đổi!','今回のお宝':'Kho báu lần này','宝箱':'Rương báu','エスケープ':'Truy đuổi','ルーレット':'Vòng quay','スナックジャンボ':'Snack Jumbo','お宝部屋':'Phòng kho báu','バトル部屋':'Phòng chiến đấu',
 'Target':'Mục tiêu','Change':'Đổi','Select':'Chọn','Confirm':'Xác nhận','Finish':'Hoàn tất','Join':'Tham gia','Recruit':'Tìm đồng đội','Ready':'Sẵn sàng','Saving':'Đang lưu','Connecting':'Đang kết nối','Connected':'Đã kết nối','Exit':'Thoát','Next':'Tiếp','Previous':'Trước','Confirm?':'Xác nhận?','Clear!':'Hoàn thành!','Victory':'Chiến thắng','Defeat':'Thất bại','Reward':'Phần thưởng','Rewards':'Phần thưởng','Time':'Thời gian','Total':'Tổng','Result':'Kết quả','Results':'Kết quả','Points':'Điểm','Current':'Hiện tại','Skip':'Bỏ qua','Auto':'Tự động','Manual':'Thủ công','Quantity':'Số lượng','Buy':'Mua','Sell':'Bán','Use':'Dùng','Equip':'Trang bị','Unequip':'Tháo','Sort':'Sắp xếp','Filter':'Lọc','Details':'Chi tiết','Description':'Mô tả','Location':'Địa điểm','Friend':'Bạn bè','Friends':'Bạn bè','Online':'Trực tuyến','Local':'Cục bộ','Start':'Bắt đầu','New Game':'Chơi mới','Continue':'Tiếp tục','Back':'Quay lại','Close':'Đóng','Accept':'Chọn','Camera':'Máy ảnh','Chat':'Trò chuyện','Options':'Tùy chọn','Diary':'Nhật ký','Gender':'Giới tính','Male':'Nam','Female':'Nữ','Voice':'Giọng','Appearance':'Ngoại hình','Name':'Tên','Help':'Hướng dẫn','Status':'Trạng thái','Equipment':'Trang bị','Attack':'Tấn công','Defense':'Phòng thủ','Level':'Cấp','Quest':'Nhiệm vụ','Cancel':'Hủy','Yes':'Có','No':'Không',
 }.items()})
catalog=json.loads((R/'image-audit-056/CATALOG.json').read_text(encoding='utf8'))['entries'];jocr=json.loads((OUT/'JAPANESE_OCR.json').read_text(encoding='utf8'));eocr=json.loads((R/'image-audit-056/OCR.json').read_text(encoding='utf8'))
def uv_rects(b,members):
 result=set()
 for x in members:
  if not x['name'].endswith('.pvb'):continue
  v=b[x['offset']:x['offset']+x['bytes']]
  if v[:4]!=b'XPVB':continue
  off,stride=struct.unpack_from('<HH',v,8)
  if stride!=20:continue
  raw=raw_l5(v[off:]);vs=list(struct.iter_unpack('<5f',raw))
  for i in range(0,len(vs)-3,4):
   g=vs[i:i+4];q=(min(z[3] for z in g),min(z[4] for z in g),max(z[3] for z in g),max(z[4] for z in g))
   if all(math.isfinite(z) and z==round(z) and 0<=z<=4096 for z in q) and q[0]<q[2] and q[1]<q[3]:result.add(tuple(map(int,q)))
 return result
def paint(im,q,text,color):
 x,y,x1,y1=q;w,h=x1-x,y1-y;s=4;tmp=Image.new('RGBA',(w*s,h*s));d=ImageDraw.Draw(tmp)
 for fs in range(min(23,h-2),7,-1):
  f=ImageFont.truetype(str(FONT),fs*s);b=d.textbbox((0,0),text,font=f,stroke_width=s)
  if b[2]-b[0]<=(w-3)*s and b[3]-b[1]<=(h-2)*s:break
 else:return None
 d.text(((w*s-b[2]+b[0])/2-b[0],(h*s-b[3]+b[1])/2-b[1]),text,font=f,fill=color,stroke_fill='#29160b',stroke_width=s);im.paste((0,0,0,0),q);im.alpha_composite(tmp.resize((w,h),Image.Resampling.LANCZOS),(x,y));return fs
report=[];rejected=[]
for kind in ['base','update']:
 inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'));refs={(a['file'],a['member']):a['sha256'] for a in catalog if a['source_kind']==kind}
 with (R/'private-original'/kind/'archive_a.fa').open('rb') as handle:
  for e in inv:
   name=e['path']
   if not name.startswith('data/menu/') or not name.endswith('.xa') or any(z in name for z in ['/s_skin_','keyboard','/ev_pic/']):continue
   handle.seek(e['offset']);source=handle.read(e['bytes']);latest=source
   for root in ['ui-fix-056','ui-extra-056','image-057/patch']:
    p=R/root/kind/name
    if p.is_file():latest=p.read_bytes()
   srcmembers=xpck(source);members=xpck(latest);assert [x['name'] for x in srcmembers]==[x['name'] for x in members];rects=uv_rects(latest,members);replacements={};details=[]
   for i,(s,x) in enumerate(zip(srcmembers,members)):
    digest=refs.get((name,x['name']));detections=jocr.get(digest,{}).get('strings',[])+eocr.get(digest,{}).get('strings',[])
    candidates=[z for z in detections if z['confidence']>=.91 and norm(z['text']) in D and norm(z['text'])!=norm(D[norm(z['text'])])]
    if not candidates or not x['name'].endswith('.xi'):continue
    xi=latest[x['offset']:x['offset']+x['bytes']];sx=source[s['offset']:s['offset']+s['bytes']]
    if xi[10] not in (27,28,29):continue
    a,m=parse(xi);old,_=parse(sx);im=Image.fromarray(a);used=[]
    for z in candidates:
     xs=[p[0] for p in z['box']];ys=[p[1] for p in z['box']];box=(min(xs),min(ys),max(xs),max(ys));area=max(1,(box[2]-box[0])*(box[3]-box[1]));qs=[q for q in rects if q[0]<=box[0]+1 and q[1]<=box[1]+1 and q[2]>=box[2]-1 and q[3]>=box[3]-1 and (q[2]-q[0])*(q[3]-q[1])<=area*3 and q[2]<=m['w'] and q[3]<=m['h'] and q[3]-q[1]<=90]
     if not qs:continue
     q=min(qs,key=lambda t:(t[2]-t[0])*(t[3]-t[1]));x0,y0,x1,y1=q
     if not np.array_equal(a[y0:y1,x0:x1],old[y0:y1,x0:x1]):continue
     if any(x0<b[2] and x1>b[0] and y0<b[3] and y1>b[1] for b in used):continue
     if np.mean(a[y0:y1,x0:x1,3]==0)<.12:continue
     text=D[norm(z['text'])]
     if re.search('[ぁ-ヿ一-龯<>]',text):continue
     fs=paint(im,q,text,'#fff2ca')
     if fs is None:rejected.append(dict(kind=kind,file=name,member=x['name'],source=z['text'],vi=text,reason='does not fit at >=8 pixels'));continue
     used.append(q);details.append(dict(member=x['name'],source=z['text'],vi=text,rect=q,size=fs,confidence=z['confidence']))
    if used:
     c,tiles=encode(xi,np.array(im));decoded,mm=parse(c);assert (mm['w'],mm['h'])==(m['w'],m['h']);replacements[i]=c;preview=OUT/'atlas-previews'/kind/Path(name).name/(x['name']+'.png');preview.parent.mkdir(parents=True,exist_ok=True);Image.fromarray(decoded).save(preview)
   if replacements:
    result=xpck_rebuild(latest,replacements);p=OUT/'patch'/kind/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(result);report.append(dict(kind=kind,file=name,changes=details,source_sha256=hashlib.sha256(source).hexdigest(),candidate_sha256=hashlib.sha256(result).hexdigest()))
(OUT/'ATLAS_IMAGE_REPORT.json').write_text(json.dumps(dict(archives=report,rejected=rejected),ensure_ascii=False,indent=2),encoding='utf8');print('Atlas files',len(report),'labels',sum(len(x['changes']) for x in report),'fit rejections',len(rejected))

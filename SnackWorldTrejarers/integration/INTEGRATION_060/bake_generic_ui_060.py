"""Finish exact, unambiguous English interface labels; leave named mechanics alone."""
import math
from native_labels_060 import *
WORDS={'Back':'Quay lại','Accept':'Chọn','Confirm':'Xác nhận','Cancel':'Hủy','Quit':'Thoát','Next':'Tiếp','Previous':'Trước','Undo':'Hoàn tác','Change':'Đổi','Change!':'Đổi!','Join':'Tham gia','Select':'Chọn','Return':'Quay lại','Timer':'Thời gian','Skip':'Bỏ qua','Complete':'Hoàn thành','End':'Kết thúc','Close':'Đóng','Off':'Tắt','On':'Bật','Normal':'Thường','Easy':'Dễ','Medium':'Vừa','Hard':'Khó','All':'Tất cả','Guest':'Khách','You':'Bạn','Ally':'Đồng minh','Lead':'Dẫn đầu','Help':'Hướng dẫn','Options':'Tùy chọn','Stats':'Chỉ số'}
STATUS={'Poison':'Độc','Dizzy':'Choáng','Stun':'Tê','Paralysis':'Tê liệt','Sleep':'Ngủ','Petrify':'Hóa đá','Germs':'Khuẩn','Blinded':'Mù','Blind':'Mù','Chaos':'Loạn','Farts':'Xì hơi','Spirited':'Hưng phấn','Slimey':'Trơn','Masochistic':'Ưa đau','Fire':'Lửa','Water':'Nước','Wind':'Gió','Ice':'Băng','Shock':'Điện','Light':'Sáng','Dark':'Tối','Resistance':'Kháng'}
WORDS.update(STATUS)
WORDS.update({'Training':'Huấn luyện','Bounty':'Truy nã','Fetch':'Thu thập','Search':'Tìm kiếm','Recon':'Trinh sát','Adventure':'Phiêu lưu','Miracle':'Kỳ tích','To-Do':'Cần làm'})
items=json.loads((OUT/'GENERIC_UI_REVIEW.json').read_text(encoding='utf8'))
groups=collections.defaultdict(list)
for item in items:
 if item['file'] in ['data/menu/battle_u00.xa','data/menu/mini_battle_u00.xa','data/menu/vending_d00.xa']:continue
 groups[(item['kind'],item['file'])].append(item)
old_report=json.loads((OUT/'GENERIC_UI_REPORT.json').read_text(encoding='utf8')) if (OUT/'GENERIC_UI_REPORT.json').exists() else {}
old_sha={(x['kind'],x['file']):x['candidate_sha256'] for x in old_report.get('files',[])}
files=[];labels=[]
for (kind,name),rows in groups.items():
 source=OUT/'generic-source'/kind/name
 live=effective(kind,name,True)
 if not source.exists() or sha(live) not in [sha(source.read_bytes()),old_sha.get((kind,name))]:
  source.parent.mkdir(parents=True,exist_ok=True);source.write_bytes(live)
 b=source.read_bytes();members=xpck(b);repl={}
 for i,m in enumerate(members):
  selected=[x for x in rows if x['member']==m['name']]
  if not selected:continue
  img=b[m['offset']:m['offset']+m['bytes']];a,meta=read_image(img);im=Image.fromarray(a)
  for item in selected:
   xs=[z[0] for z in item['box']];ys=[z[1] for z in item['box']]
   q=(max(0,math.floor(min(xs))-1),max(0,math.floor(min(ys))-1),min(meta['w'],math.ceil(max(xs))+1),min(meta['h'],math.ceil(max(ys))+1));x0,y0,x1,y1=q
   if y1-y0>(x1-x0)*2.4:continue
   text=WORDS[item['word'].strip()]
   try:tile,fs=label((x1-x0,y1-y0),text,18)
   except ValueError:
    text={'Đồng minh':'Đội ta','Dẫn đầu':'Chủ','Thời gian':'T.gian','Thu thập':'Gom','Huấn luyện':'Luyện','Trinh sát':'Trinh sát'}.get(text,text)
    tile,fs=label((x1-x0,y1-y0),text,18)
   im.paste(tile,q);labels.append(dict(kind=kind,file=name,member=m['name'],source=item['word'],rect=q,vi=text,raster_size=fs))
  out,_=write_image(img,np.array(im));got,n=read_image(out);assert got.shape==a.shape and out[10:14]==img[10:14];repl[i]=out;preview(Image.fromarray(got),kind+'/ui-generic/'+Path(name).name+'/'+m['name']+'.png')
 save(kind,name,b,repl,files)
(OUT/'GENERIC_UI_REPORT.json').write_text(json.dumps(dict(files=files,labels=labels),ensure_ascii=False,indent=2),encoding='utf8');print('English interface labels:',len(labels),'payloads:',len(files),flush=True)

"""Fix source-verified menu/HUD captions; retain native sprite planes and keys."""
from native_labels_060 import *
# Container / member / full original letter bounds / caption / font ceiling.
P={
'data/menu/keyboard_d00.xa':{'000.xi':[((212,128,252,145),'Hira',12),((212,146,252,163),'Kata',12),((254,128,318,145),'Hủy',14),((254,146,318,163),'Ngẫu nhiên',11),((254,164,318,181),'Xác nhận',12),((212,236,252,253),'Dấu cách',10)]},
'data/menu/charge_jyara_u00.xa':{'007.xi':[((304,8,364,29),'Sức mạnh',12),((304,49,391,79),'Buster',15)],'006.xi':[((142,176,300,205),'Đọc Jara xong!',17)],'005.xi':[((0,45,31,64),'Mục tiêu',10)]},
'data/menu/s_skin_40_d00.xa':{'001.xi':[((0,228,128,256),'Đổi Mana Drop',13)]},
'data/menu/fp_wiki_u00.xa':{'001.xi':[((37,62,307,115),'SnaPedia là bách khoa toàn thư\ntổng hợp mọi thông tin.',14)]},
'data/menu/home_quest_d00.xa':{'003.xi':[((231,0,256,11),'',9),((230,11,256,22),'',9),((226,30,256,41),'',9),((174,41,231,51),'',9),((195,52,256,65),'Special',10)]},
'data/menu/battle_u00.xa':{
 '004.xi':[((74,0,128,29),'Great P',13),((3,51,53,65),'Chí mạng',10),((8,65,49,76),'Uống',10),((4,76,54,89),'Phát hiện',10),((8,89,46,103),'Bẫy',11),((83,76,120,89),'Hiện!',10),((72,89,128,101),'Không thấy!',8),((73,101,126,114),'Phong ấn',10)],
 '001.xi':[((151,60,195,75),'Khách',11),((150,75,193,88),'Tích lực',9),((150,88,193,100),'Giữ',9),((122,250,198,278),'Hồi sinh!',16),((91,282,134,295),'Báu vật',10),((120,337,161,356),'Chưa tham gia',9),((120,356,169,374),'Thời gian',10),((122,374,164,386),'Tích lực',9),((122,386,166,401),'Giữ',9),((190,414,230,445),'Phá trứng!',10),((193,450,251,466),'Jara Burst',10)],
 '005.xi':[((0,0,53,17),'Giữ',13),((0,18,53,35),'Giữ',13)]},
}
report=[];labels=[]
for name,changes in P.items():
 for kind in ['base','update']:
  b=effective(kind,name)
  if b is None:continue
  members=xpck(b);repl={}
  for i,m in enumerate(members):
   if m['name'] not in changes:continue
   img=b[m['offset']:m['offset']+m['bytes']];a,meta=read_image(img);im=Image.fromarray(a)
   for q,t,fs in changes[m['name']]:
    x0,y0,x1,y1=q
    # Base and Update have different atlas packing. Only reviewed size/format
    # layouts may receive these UV coordinates.
    expected=(128,128) if m['name']=='004.xi' and 'battle_u' in name else (64,64) if m['name']=='005.xi' and 'battle_u' in name else None
    if expected and (meta['w'],meta['h'])!=expected:continue
    if x1>meta['w'] or y1>meta['h']:continue
    if 'battle_u' in name and m['name']=='001.xi' and (meta['w'],meta['h'])!=(256,512):continue
    opts=dict(fill='#b42532' if t=='Xác nhận' else '#251508',stroke=False) if 'keyboard' in name else {}
    tile,size=label((x1-x0,y1-y0),t,fs,**opts);im.paste(tile,q);labels.append(dict(kind=kind,file=name,member=m['name'],rect=q,vi=t,raster_size=size))
   out,_=write_image(img,np.array(im));got,n=read_image(out);assert got.shape==a.shape and out[10:14]==img[10:14];repl[i]=out;preview(Image.fromarray(got),kind+'/ui/'+Path(name).name+'/'+m['name']+'.png')
  if repl:save(kind,name,b,repl,report)
(OUT/'UI_REPORT.json').write_text(json.dumps(dict(files=report,labels=labels),ensure_ascii=False,indent=2),encoding='utf8');print('UI corrections',len(labels))

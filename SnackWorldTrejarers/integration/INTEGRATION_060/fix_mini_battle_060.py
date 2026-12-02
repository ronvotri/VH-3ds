"""Correct the RPS atlas using reviewed PVB XY/UV orientation, not OCR fragments."""
from native_labels_060 import *
name='data/menu/mini_battle_u00.xa';report=[];labels=[]
P=[((40,190,212,222),'Danh sách thưởng',19,False),((0,224,240,256),'Đối thủ xuất hiện!',23,False),
 ((0,258,160,298),'Oẳn',30,False),((0,300,160,340),'tù',30,False),((0,342,160,382),'tì!',30,False),
 ((216,258,256,418),'Hòa!',28,True),((162,258,202,482),'Chọn tay ra!',25,True),
 ((0,384,160,436),'Thắng!',32,False),((0,438,160,490),'Thua...',32,False),
 ((202,488,256,512),'Đang chờ',10,False),((236,148,256,222),'Thưởng chính',12,True),
 ((118,20,166,36),'Bạn',12,False)]
for kind in ['base','update']:
 parent=effective(kind,name)
 if parent is None:continue
 src=original(kind,name);ss=xpck(src);members=xpck(parent);repl={}
 for i,m in enumerate(members):
  if m['name'] not in ['000.xi','001.xi']:continue
  orig=next(x for x in ss if x['name']==m['name']);b=src[orig['offset']:orig['offset']+orig['bytes']];a,meta=read_image(b);im=Image.fromarray(a)
  if m['name']=='000.xi':
   # Pronunciation-only ruby for main-prize label; preserve independent icon.
   im.paste((0,0,0,0),(224,154,234,208))
   for q,t,size,rotated in P:
    x0,y0,x1,y1=q;logical=(y1-y0,x1-x0) if rotated else (x1-x0,y1-y0)
    tile,fs=label(logical,t,size)
    # Original PVB maps logical TL -> atlas TR. Packing therefore rotates CW.
    if rotated:tile=tile.transpose(Image.Transpose.ROTATE_270)
    im.paste(tile,q);labels.append(dict(kind=kind,member=m['name'],rect=q,vi=t,packed_clockwise=rotated,raster_size=fs))
   # The small kana reading of 出現 is explanatory ruby, not another UI action.
   im.paste((0,0,0,0),(118,37,169,52))
  else:
   tile,fs=label((160,90),'Hòa rồi,\nchơi lại!',24);im.paste(tile,(0,0,160,90))
   labels.append(dict(kind=kind,member=m['name'],rect=(0,0,160,90),vi='Hòa rồi, chơi lại!',raster_size=fs))
  out,_=write_image(b,np.array(im));got,after=read_image(out);assert got.shape==a.shape and out[10:14]==b[10:14];repl[i]=out;preview(Image.fromarray(got),kind+'/mini_battle/'+m['name']+'.png')
 save(kind,name,parent,repl,report)
(OUT/'MINI_BATTLE_REPORT.json').write_text(json.dumps(dict(files=report,labels=labels,PVB_orientation_reviewed=True),ensure_ascii=False,indent=2),encoding='utf8')
print('RPS labels corrected:',len(labels))

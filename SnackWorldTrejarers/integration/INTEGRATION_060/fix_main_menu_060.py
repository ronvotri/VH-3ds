"""Localize all normal/highlighted main-menu icon captions, not just OCR hits."""
from native_labels_060 import *
files=[];labels=[]
for kind in ['base','update']:
 for name in ['data/menu/mm_top_ds00_00.xa','data/menu/mm_top_d00.xa','data/menu/rpg_common00.xa','data/menu/vending_d00.xa']:
  b=effective(kind,name)
  if b is None:continue
  repl={}
  for i,m in enumerate(xpck(b)):
   selected='000.xi' if name.endswith('rpg_common00.xa') else '002.xi' if name.endswith('vending_d00.xa') else '001.xi'
   if m['name']!=selected:continue
   v=b[m['offset']:m['offset']+m['bytes']];a,meta=read_image(v);im=Image.fromarray(a);plan=[]
   if name.endswith('vending_d00.xa'):
    assert (meta['w'],meta['h'])==(512,256)
    # Original reads 在庫あり (stock available), not 売り切れ. Preserve meaning.
    plan=[((261,0,335,28),'Thưởng chính',14,None,'#ffdc69'),((171,232,241,256),'Còn hàng!',14,None,'#fff2ce'),((412,222,512,234),'Thời gian',10,None,'#fff2ce'),((376,236,512,256),'Máy bán báu vật',13,None,'#fff2ce')]
   elif name.endswith('rpg_common00.xa'):
    assert (meta['w'],meta['h'])==(256,256)
    plan=[((89,133,123,145),'Hệ',10,None,'#fff2ce'),((226,161,256,174),'C.hóa',9,None,'#fff2ce')]
   else:
    assert (meta['w'],meta['h'])==(512,512)
    names=[('Vật phẩm',0,116),('Trang bị',144,116),('Jara',288,116),('Nhiệm vụ',0,190),('Đăng ký',144,190),('Thành tích',288,190),('Lưu',0,264),('Cài đặt',144,264)]
    for text,x,y in names:
     for highlight in [False,True]:
      xx=x+(72 if highlight else 0);q=(xx,y+50,xx+71,y+73)
      colors=[tuple(p) for p in a[q[1]:q[3],q[0]:q[2]].reshape(-1,4)]
      bg=collections.Counter(colors).most_common(1)[0][0] if highlight else None
      plan.append((q,text,14,bg,'#fff7de' if highlight else '#ffdc69'))
    plan.append(((419,7,469,29),'Quay lại',12,'#197eaa','#fff7de'))
    # The two caption planes are explicitly 188x16 in the original PVB.
    # Clear CP058's oversized background remnants outside those planes too.
    im.paste((0,0,0,0),(0,333,191,373))
    plan.extend([((0,334,188,350),'Xem vật phẩm!',12,None,'#fff7de'),((0,354,188,370),'Đăng ký Jara và Snack!',12,None,'#fff7de')])
   for q,text,size,bg,fill in plan:
    x0,y0,x1,y1=q;tile,fs=label((x1-x0,y1-y0),text,size,bg=bg,fill=fill);im.paste(tile,q);labels.append(dict(kind=kind,file=name,member=m['name'],rect=q,vi=text,raster_size=fs))
   out,_=write_image(v,np.array(im));got,n=read_image(out);assert got.shape==a.shape and out[10:14]==v[10:14];repl[i]=out;preview(Image.fromarray(got),kind+'/main-menu/'+Path(name).name+'/'+m['name']+'.png')
  if repl:save(kind,name,b,repl,files)
(OUT/'MAIN_MENU_REPORT.json').write_text(json.dumps(dict(files=files,labels=labels,normal_and_highlighted_states=True),ensure_ascii=False,indent=2),encoding='utf8');print('Main-menu labels',len(labels))

"""Six final source-reviewed help captions and the NFC illustration label."""
from native_labels_060 import *
P={
'data/menu/help/hlp_0030_002.xi':[((148,82,184,99),'Gobson',10),((148,99,181,114),'Doran',10)],
'data/menu/help/hlp_0010_001.xi':[((312,76,367,94),'Nhiệm vụ',10)],
'data/menu/help/hlp_2180_001.xi':[((331,145,389,163),'Jara Burst',10)],
'data/menu/help/hlp_1080_001.xi':[((290,168,442,220),'Kiểm tra món trao đổi!',16)],
'data/menu/help/hlp_1050_001.xi':[((107,75,142,92),'Trắng',10)],
'data/menu/img/nfc_image02.xi':[((144,96,204,120),'Chạm!',16)],
}
old_report=json.loads((OUT/'FINAL_CAPTION_REPORT.json').read_text(encoding='utf8')) if (OUT/'FINAL_CAPTION_REPORT.json').exists() else {}
old_sha={(x['kind'],x['file']):x['candidate_sha256'] for x in old_report.get('files',[])}
files=[];labels=[]
for name,rows in P.items():
 for kind in ['base','update']:
  p=OUT/'final-caption-source'/kind/name
  live=effective(kind,name,True)
  if live is None:continue
  if not p.exists() or sha(live) not in [sha(p.read_bytes()),old_sha.get((kind,name))]:
   p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(live)
  b=p.read_bytes();a,meta=read_image(b);im=Image.fromarray(a)
  for q,text,size in rows:
   x0,y0,x1,y1=q;bg='#ffffff' if '/nfc_' in name else '#fff0cc';tile,fs=label((x1-x0,y1-y0),text,size,bg=bg,fill='#251508',stroke=False);im.paste(tile,q);labels.append(dict(kind=kind,file=name,rect=q,vi=text,raster_size=fs))
  out,_=write_image(b,np.array(im));got,n=read_image(out);assert got.shape==a.shape and out[10:14]==b[10:14];save(kind,name,b,{0:out},files)
  preview(Image.fromarray(got),kind+'/final/'+Path(name).name+'.png')
(OUT/'FINAL_CAPTION_REPORT.json').write_text(json.dumps(dict(files=files,labels=labels),ensure_ascii=False,indent=2),encoding='utf8');print('Final captions',len(labels))

"""Compile reviewed help captions, keeping native controls, arrows and picture sizes."""
import ast,math
from native_labels_060 import *
from help_plan_060 import P
tree=ast.parse((R/'bake_help_images_057.py').read_text(encoding='utf8'))
old=ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='P' for t in n.targets)))
plan={stem:[(q,t,size,bg) for q,t,size,bg in items] for stem,items in old.items()}
for stem,items in P.items():
 for q,t,size in items:
  if stem=='hlp_2090_001' and t=='Jara Burst':plan[stem]=[x for x in plan.get(stem,[]) if x[1]!='Jara Break']
  plan.setdefault(stem,[]).append((q,t,size,'#fff0cc'))
status=[('Độc','Mất HP dần'),('Choáng','Không thể di chuyển'),('Tê liệt','Không thể di chuyển'),('Ngủ','Ngủ; bị đánh sẽ tỉnh'),('Hóa đá','Dần không thể di chuyển'),('Nhiễm khuẩn','Mất HP dần, lây xung quanh')]
status2=[('Mù','Xung quanh tối đi'),('Hỗn loạn','Tự ý di chuyển'),('Xì hơi','Gây sát thương quanh mình'),('Hưng phấn','Mải mê nhảy múa'),('Trơn trượt','Trượt chân'),('Ưa đau','Nhận đòn sẽ hồi ít HP')]
for col,rows in enumerate([status,status2]):
 for i,(name,effect) in enumerate(rows):
  x=174+149*col;y=44+24*i
  plan.setdefault('hlp_2130_001',[]).extend([((x,y,x+44,y+24),name,9,'#fff0cc'),((x+44,y,x+131,y+24),effect,10,'#fff0cc')])
# The image of all twelve clan insignia contains symbols, not prose. Retain it.
symbol_only={'hlp_1120_001'}
bindings=json.loads((R/'image-058/HELP_BINDINGS.json').read_text(encoding='utf8'))
ocr=json.loads((R/'image-057/JAPANESE_OCR.json').read_text(encoding='utf8'))
ocr_by_file={x['first']['file']:x for x in ocr.values()}
def cover(q,entry):
 # Include original text outlines and adjacent pronunciation ruby. The OCR is
 # used only for geometry; all translations were reviewed against the artwork.
 x0,y0,x1,y1=q;area=(x1-x0)*(y1-y0);candidates=[]
 for row in ocr_by_file.get(entry['file'],{}).get('strings',[]):
  if row['confidence']<.45:continue
  xs=[z[0] for z in row['box']];ys=[z[1] for z in row['box']]
  a,b,c,d=min(xs),min(ys),max(xs),max(ys);inter=max(0,min(x1,c)-max(x0,a))*max(0,min(y1,d)-max(y0,b));other=max(1,(c-a)*(d-b))
  if inter/min(area,other)>.12 and other<area*4:candidates.append((a,b,c,d))
 if not candidates:return q
 return (max(0,min(x0,math.floor(min(z[0] for z in candidates))-3)),max(0,min(y0,math.floor(min(z[1] for z in candidates))-3)),min(512,max(x1,math.ceil(max(z[2] for z in candidates))+3)),min(256,max(y1,math.ceil(max(z[3] for z in candidates))+3)))
only=set(sys.argv[1:]);previous=json.loads((OUT/'HELP_REPORT.json').read_text(encoding='utf8')) if only and (OUT/'HELP_REPORT.json').exists() else {}
report=[];details=[];failed=[]
for entry in bindings:
 kind,name=entry['source_kind'],entry['file'];stem=Path(name).stem
 if only and stem not in only:continue
 if stem not in plan and stem!='hlp_2130_002':continue
 source=effective(kind,name);a,meta=read_image(source);im=Image.fromarray(a)
 if stem=='hlp_2130_002':
  # Replace the tiny Japanese example panels with a readable schematic of the
  # same explanation. Preserve the bottle and armour art; the original's two
  # highlighted resistance values (40/30) remain visible. No invented item stats.
  im=Image.new('RGBA',(512,256));draw=ImageDraw.Draw(im)
  for q in [(52,36,231,174),(250,36,481,139),(250,153,481,235)]:draw.rounded_rectangle(q,7,fill='#153e34',outline='#65db86',width=2)
  srcim=Image.fromarray(a);im.paste(srcim.crop((278,57,309,88)),(257,42));im.paste(srcim.crop((160,109,189,137)),(258,158))
  draw.polygon([(247,85),(239,85),(239,80),(232,90),(239,100),(239,95),(247,95)],fill='#f4d36b')
  schematic=[((60,43,224,69),'Kháng trạng thái',14),((64,77,176,99),'Poison',13),((64,103,176,125),'Paralysis',13),((178,77,223,99),'40',15),((178,103,223,125),'30',15),((62,137,223,166),'Kháng 100: miễn nhiễm',12),((290,42,473,66),'Healing Tonic',14),((260,79,473,130),'Hiệu ứng giải trạng thái\nphụ thuộc từng loại.',13),((292,158,473,181),'Giáp',14),((258,190,473,229),'Tăng kháng để rút ngắn\nthời gian chịu trạng thái bất lợi.',12)]
  for q,text,size in schematic:
   text={'Poison':'Độc','Paralysis':'Tê liệt'}.get(text,text)
   x0,y0,x1,y1=q;tile,fs=label((x1-x0,y1-y0),text,size,bg='#153e34',fill='#fff2ce',stroke=False);im.paste(tile,q);details.append(dict(kind=kind,file=name,rect=q,vi=text,raster_size=fs,schematic_from_verified_help_CFG=True))
 for q,text,size,bg in plan.get(stem,[]):
  if any(q==item[0] and text==item[1] for item in P.get(stem,[])) and stem not in ['hlp_1040_001','hlp_1120_002','hlp_1120_003','hlp_1120_004','hlp_1120_005','hlp_1160_001','hlp_1170_001','hlp_2190_001','hlp_2240_001']:q=cover(q,entry)
  if stem=='hlp_2100_001':text=text.replace('Heal Drink','Healing Tonic')
  x0,y0,x1,y1=q
  assert 0<=x0<x1<=meta['w'] and 0<=y0<y1<=meta['h'],(stem,q)
  if bg=='sample':
   colors=[tuple(p) for p in a[y0:y1,x0:x1].reshape(-1,4) if p[3]>230]
   bg=collections.Counter(colors).most_common(1)[0][0] if colors else '#fff0cc'
  if bg is None:bg='#302117'
  fill='#fff2ce' if bg in ['#302117','#204053'] else '#251508'
  try:tile,fs=label((x1-x0,y1-y0),text,size,bg=bg,fill=fill,stroke=False)
  except ValueError as exc:failed.append(dict(stem=stem,rect=q,text=text,reason=str(exc)));continue
  im.paste(tile,q);details.append(dict(kind=kind,file=name,rect=q,vi=text,raster_size=fs))
 out,_=write_image(source,np.array(im));got,after=read_image(out)
 assert got.shape==a.shape and out[10:14]==source[10:14]
 save(kind,name,source,{0:out},report);preview(Image.fromarray(got),kind+'/help/'+stem+'.png')
if only:
 report=[x for x in previous.get('files',[]) if Path(x['file']).stem not in only]+report
 details=[x for x in previous.get('labels',[]) if Path(x['file']).stem not in only]+details
 failed=[x for x in previous.get('failed',[]) if x['stem'] not in only]+failed
result=dict(files=report,labels=details,failed=failed,symbol_only=sorted(symbol_only),not_yet_planned=sorted({Path(x['file']).stem for x in bindings}-set(plan)-symbol_only-{'hlp_2130_002'}),font_xf_unchanged=True,runtime_verified=False)
(OUT/'HELP_REPORT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print('Help illustrations',len(report),'labels',len(details),'failed',len(failed),'unplanned',result['not_yet_planned'],flush=True)
for f in failed:print(f)

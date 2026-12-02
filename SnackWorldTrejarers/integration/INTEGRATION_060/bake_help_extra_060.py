"""Compile the reviewed residual labels at the actual detected original ink bounds."""
import math
from native_labels_060 import *
from help_extra_plan_060 import P
SNAPSHOT=OUT/'EXTRA_SOURCE_SNAPSHOT.json'
if not SNAPSHOT.exists():
 cat=json.loads((OUT/'CATALOG.json').read_text(encoding='utf8'));ocr=json.loads((OUT/'OCR.json').read_text(encoding='utf8'))
 chosen=[dict(a,ocr=ocr[a['sha256']]['ja']) for a in cat if '/help/' in a['file'] and Path(a['file']).stem in P]
 SNAPSHOT.write_text(json.dumps(chosen,ensure_ascii=False,indent=2),encoding='utf8')
entries=json.loads(SNAPSHOT.read_text(encoding='utf8'));files=[];labels=[]
old_report=json.loads((OUT/'HELP_EXTRA_REPORT.json').read_text(encoding='utf8')) if (OUT/'HELP_EXTRA_REPORT.json').exists() else {}
old_sha={(x['kind'],x['file']):x['candidate_sha256'] for x in old_report.get('files',[])}
for a in entries:
 kind,name=a['source_kind'],a['file'];stem=Path(name).stem
 # Reproducible: always compile from the frozen pre-extra resource, even after
 # further invocations. The original native IMGC is stored once, locally only.
 raw=OUT/'extra-source'/kind/name
 live=effective(kind,name,True)
 if not raw.exists() or sha(live) not in [sha(raw.read_bytes()),old_sha.get((kind,name))]:
  raw.parent.mkdir(parents=True,exist_ok=True);raw.write_bytes(live)
 b=raw.read_bytes();data,meta=read_image(b);im=Image.fromarray(data)
 for index,text in P[stem].items():
  row=a['ocr'][index];xs=[z[0] for z in row['box']];ys=[z[1] for z in row['box']]
  q=(max(0,math.floor(min(xs))-3),max(0,math.floor(min(ys))-3),min(512,math.ceil(max(xs))+3),min(256,math.ceil(max(ys))+3))
  x0,y0,x1,y1=q;tile,fs=label((x1-x0,y1-y0),text,maxsize=18,bg='#fff0cc',fill='#251508',stroke=False)
  im.paste(tile,q);labels.append(dict(kind=kind,file=name,rect=q,source_ocr=row['text'],vi=text,raster_size=fs))
 out,_=write_image(b,np.array(im));got,n=read_image(out);assert got.shape==data.shape and out[10:14]==b[10:14]
 save(kind,name,b,{0:out},files);preview(Image.fromarray(got),kind+'/help/'+stem+'.png')
(OUT/'HELP_EXTRA_REPORT.json').write_text(json.dumps(dict(files=files,labels=labels),ensure_ascii=False,indent=2),encoding='utf8');print('Residual help labels',len(labels),'images',len(files),flush=True)

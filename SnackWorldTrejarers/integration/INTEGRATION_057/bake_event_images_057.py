"""Translate text-only event cards; preserve native frame size and format.

Chapter 1-11 and location names come from the handed-over canonical dataset.
No XF font or illustration asset is changed by this script.
"""
from pathlib import Path
import json,sys,re,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'))
from imgc_etc import parse,encode
from imgc_rgba import decode as rgba_decode
from imgc_rgba_write import encode as rgba_encode
OUT=R/'image-057';FONT=R/'font-source/BeVietnamPro-SemiBold.ttf'
rows=[json.loads(l) for l in (R/'sw050_export/QA049_POLISH033.jsonl').open(encoding='utf8')]
def plain(s):return re.sub(r'\[([^/\]]+)/[^\]]+\]',r'\1',re.sub('<[^>]*>','',s)).replace('\\n',' ')
def norm(s):
 import unicodedata
 return re.sub(r'\s+','',__import__('unicodedata').normalize('NFKC',plain(s)))
dictionary={norm(x['source']):plain(x['vi']) for x in rows if x['source_kind']=='base'}
chapters={int(x['index'])-80:plain(x['vi']) for x in rows if x['source_kind']=='base' and x['file'].endswith('/system_text.cfg.bin') and 81<=x['index']<=91}
chapters.update({12:'Vượt giới hạn! Thử thách Dragon Knight!!',13:'Ma vương hủy diệt! Aldante giáng thế!!'})
locations={1100:'フレンチトースター城下町',1200:'キングオイスターシティ',1300:'ドラゴン少林寺',2000:'邪悪神殿ヘビーテンプラー',2100:'海神洞窟タラバン・ガニアン',2200:'夢幻樹海ミネストフォレスト',2300:'死霊山脈マカロマウンテン',2400:'魔境古墳ピラフビーク',2600:'岩塊坑道ロストビーフ',2700:'灼熱火山グラタニア',2900:'電脳城塞ビネガーパレス',3000:'暗黒魔城デミグラスキャッスル'}
# DLC source strings use localized names established elsewhere in the dataset.
dlc={2500:'Foie Gras Labyrinth',2800:'Shrine of Shishkebob',3500:'Lemonade Lagoon'}
def label(im,rect,text,maxsize=22):
 x,y,w,h=rect;s=4;tmp=Image.new('RGBA',(w*s,h*s));d=ImageDraw.Draw(tmp)
 for size in range(maxsize,9,-1):
  f=ImageFont.truetype(str(FONT),size*s);lines=[];line=''
  for word in text.split():
   test=(line+' '+word).strip()
   if line and f.getlength(test)>(w-12)*s:lines.append(line);line=word
   else:line=test
  if line:lines.append(line)
  boxes=[d.textbbox((0,0),z,font=f,stroke_width=s) for z in lines];lh=max(b[3]-b[1] for b in boxes)
  if len(lines)<=2 and len(lines)*(lh+2*s)<=h*s:break
 else:raise ValueError(text)
 yy=(h*s-len(lines)*(lh+2*s))//2
 for line,b in zip(lines,boxes):
  d.text(((w*s-(b[2]-b[0]))/2-b[0],yy-b[1]),line,font=f,fill='#fff2d9',stroke_fill='#351708',stroke_width=2*s);yy+=lh+2*s
 im.alpha_composite(tmp.resize((w,h),Image.Resampling.LANCZOS),(x,y))
report=[]
for kind in ['base','update']:
 inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))
 with (R/'private-original'/kind/'archive_a.fa').open('rb') as handle:
  for entry in inv:
   name=entry['path'];stem=Path(name).stem
   if not name.startswith('data/menu/ev_pic/') or not name.endswith('.xi'):continue
   handle.seek(entry['offset']);source=handle.read(entry['bytes']);reader,writer=(parse,encode) if source[10] in (27,28,29) else (rgba_decode,rgba_encode);a,m=reader(source);w,h=m['w'],m['h'];im=Image.new('RGBA',(w,h));ch=re.fullmatch(r'ep(\d+)',stem);assert writer(source,a)[1]==0
   if ch:
    number=int(ch[1]);text=chapters[number];label(im,(8,8,w-16,42),f'Chương {number}',22);label(im,(8,53,w-16,h-56),text,22);provenance='canonical system_text chapter title' if number<=11 else 'DLC title translated consistently with canonical dialogue'
   else:
    n=int(re.search(r'ev50_(\d+)_',stem)[1]);text=dictionary[norm(locations[n])] if n in locations else dlc[n];label(im,(8,8,w-16,h-16),text,25);provenance='canonical localized location name'
   changed=a.copy();changed[:h,:w]=np.array(im);candidate,tiles=writer(source,changed);decoded,mm=reader(candidate);assert (mm['w'],mm['h'])==(w,h) and candidate[10:14]==source[10:14]
   p=OUT/'patch'/kind/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(candidate);preview=OUT/'event-previews'/kind/(stem+'.png');preview.parent.mkdir(parents=True,exist_ok=True);Image.fromarray(decoded[:h,:w]).save(preview)
   report.append(dict(kind=kind,file=name,text=text,provenance=provenance,source_sha256=hashlib.sha256(source).hexdigest(),candidate_sha256=hashlib.sha256(candidate).hexdigest(),changed_tiles=tiles))
(OUT/'EVENT_IMAGE_REPORT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print('Event text cards',len(report))

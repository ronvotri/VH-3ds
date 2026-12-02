"""User-requested contextual boss-name consistency overlay.

Canonical translation is immutable. Only reviewed aliases in Vietnamese target
strings are replaced. Japanese source names or exact capitalized English aliases
provide context; ordinary lower-case species words are not globally replaced.
"""
from pathlib import Path
import json,re,sys,collections
R=Path(__file__).resolve().parent;OUT=R/'image-060';OUT.mkdir(exist_ok=True);sys.path.insert(0,str(R/'tools-real'))
from cfg_import import parse,rebuild,sha,require
# Japanese entity / target name / reviewed aliases. Long variant names precede
# their family name; city names containing a personal name are not aliases.
RULES=[
 ('バブリーシスターズ','Donna & Prima',['The GoDIVAs','GoDIVAs','GoDiVAs','GoDIVA']),
 ('マジンガーディアン','Sensational Sentinhell',['Majin Guardian','Sentinhell cực chất']),('ゲッターガーディアン','Supreme Sentinhell',['Getter Guardian','Sentinhell tối thượng']),
 ('メドゥーサ','Madusa',['Medusa']),('ゴルゴーン','Euriley',['Gorgon']),('クラーケン','Krapen',['Kraken']),('レイトーイカ','Coldimari',['Reito Ika']),
 ('セイレーン','The Bandshees',['chị em Siren','Siren Sisters','chị em Bandshee','Bandshees']),
 ('セイ','Ban',['Sei']),('レーン','Shee',['Lane']),('ユウコ','Donna',['Yuko']),('アツコ','Prima',['Atsuko']),
 ('フェニックス','Fearnix',['Phoenix','Phượng Hoàng','Phượng hoàng','phượng hoàng']),('朱雀',"'Ire Bird",['Suzaku','Chu Tước','Chu tước']),
 ('デュラハン','Dullardhan',['Dullahan']),('天狗王','Schnozzle Schemozzle',['Tengu King','vua Tengu','Vua Tengu','Vua Thiên Cẩu','S.Schemozzle']),
 ('ヴァンパイア','VamPIEr',['Vampire']),('ジョーカー','Jokula',['Joker']),('ガーディアン','Sentinhell',['Guardian']),('白銀兵','Silver Sargent',['Silver Soldier','binh sĩ bạc','Binh sĩ bạc']),
 ('ビネゲレス','Maltant Vinegar',['Vinegres']),('ビネガロス','Dark Vinegore',['Vinegaros']),('スカードン','Smörg Åsbord',['Skardon','Scardon','Smörg']),('スカーギラン',"S'more Åsgored",['Skargiran']),
 ('ゾンビキング','Wight Knight',['Zombie King','Vua Thây Ma']),('ネクロード','Necrown Prince',['Necrolord']),('ケルベロス','Curberus',['Cerberus','Kerberos']),
 ('デアファルコン','Falgon',['Dare Falgon','Dare Falcon','Dea Falcon']),('ダークファルク','Dark Falgrim',['Dark Falgon']),
 ('ファイアードラゴン','Infernal Wyrm',['Fire Dragon']),('マシンドレイク','Majin Drake',['Machine Drake','Mechawyrm']),
 ('ギリメカラ','Gnasha',['Girimekhala','Girimekara']),('タイラント','Eliphantom',['Tyrant']),
 ('コスモファルコン','Cosmical, Falgon',['Cosmical Falgon']),
]
def plain(s):return re.sub(r'\[([^/\]]+)/[^\]]+\]',r'\1',s)
def boundary(alias):return r'(?:(?<![\w])|(?<=\\n))'+re.escape(alias)+r'(?![\w])'
rows=[json.loads(l) for l in (R/'sw050_export/QA049_POLISH033.jsonl').open(encoding='utf8')];changes=[];review=[]
for row in rows:
 source=re.sub(r'\s+',' ',re.sub('<[^<>]*>','',plain(row['source'])).replace('\\n',' '));old=row['vi'];new=old;hits=[]
 for jp,target,aliases in RULES:
  # Vampire Hunter and Jokers Wild are intentional title/item words. A source
  # name fragment inside these compounds does not mean that the boss is named.
  if (jp=='ヴァンパイア' and 'ヴァンパイアハンター' in source) or (jp=='ジョーカー' and 'Jokers Wild' in old):continue
  contextual=jp in source or bool(re.search(boundary(target),source,re.I))
  if target=='Donna & Prima' and re.search(r'\bGoDIVAs?\b',source,re.I):contextual=True
  # Guardian variants must not be recast as the base boss after their specific
  # aliases have already been normalized in this same row.
  if jp=='ガーディアン' and any(t in source for t in ['マジンガーディアン','ゲッターガーディアン']):continue
  # Unqualified Guardian refers to the Sentinhell family, including variants.
  # Keep the named item Guardian Stone; it is not a boss-label inconsistency.
  if jp=='ガーディアン' and source=='ガーディアンストーン':continue
  for alias in aliases:
   # English-source dialogue can use a legacy proper name too. Require exact
   # spelling/case in the source rather than a speculative species-word match.
   english_context=bool(re.search(boundary(alias),source)) and alias[0].isupper() and alias not in ['Guardian','Vampire','Joker','Tyrant']
   if not contextual and not english_context:continue
   protected=[m.span() for m in re.finditer(boundary(target),new)]
   n=0
   def substitute(m):
    global n
    if any(a<=m.start() and m.end()<=b for a,b in protected):return m.group()
    n+=1;return target
   revised=re.sub(boundary(alias),substitute,new)
   if n:hits.append(dict(source_name=jp,alias=alias,target=target,count=n));new=revised
 # Exact base-boss mission, not a plural reference to its whole family.
 if source=='ガーディアンを倒す' and new=='Đánh bại Sentinhell':
  new='Đánh bại Stone Sentinhell';hits.append(dict(source_name='ガーディアン',alias='Sentinhell',target='Stone Sentinhell',count=1))
 if row['id']=='base::data/txt/ja/gamedata/ev/ev02_0200_ja.cfg.bin@pool0000057b':
  revised=new.replace('nghe có mùi... mực quá đi!','nghe có mùi... Krapen quá đi!')
  if revised!=new:hits.append(dict(source_name='Krapen',alias='mực',target='Krapen',count=1));new=revised
 if old!=new:
  require(re.findall('<[^<>]*>',old)==re.findall('<[^<>]*>',new),'control tags changed')
  changes.append(dict(id=row['id'],source_kind=row['source_kind'],file=row['file'],index=row['index'],source=row['source'],before=old,vi=new,changes=hits))
grouped=collections.defaultdict(list)
for row in changes:grouped[(row['source_kind'],row['file'])].append(row)
files=[]
for (kind,name),items in grouped.items():
 p=R/'full-056/cfg'/kind/name
 if kind=='update' and name=='data/txt/ja/gamedata/chara/chara_text.cfg.bin':p=R/'chara-repair-057/update'/name
 source=p.read_bytes();model=parse(source);offsets=list(model['raw']);targets=dict(model['raw'])
 for row in items:
  off=offsets[row['index']];require(model['raw'][off].decode('utf8')==row['before'],'previous translation drift: '+row['id']);targets[off]=row['vi'].encode('utf8')
 result=rebuild(source,model,targets);after=parse(result);require(list(after['raw'].values())==list(targets.values()),'target text readback failed');dest=OUT/'cfg'/kind/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(result);require(dest.read_bytes()==result,'written readback failed');files.append(dict(kind=kind,file=name,source_sha256=sha(source),candidate_sha256=sha(result),changed_records=len(items)))
(OUT/'BOSS_NAME_RULES.json').write_text(json.dumps(dict(user_policy='Keep English boss names, normalize contextual aliases throughout text; preserve address/pronouns and approved fonts',rules=[dict(japanese=jp,english=target,aliases=aliases) for jp,target,aliases in RULES],note='Falgon remains the common personal name: human Millennial and dragon Cosmical titles must not be conflated. Photo 128 uses Majin Drake as explicitly selected in the user screenshot; Mechawyrm is an alias to normalize, including item and accolade references.'),ensure_ascii=False,indent=2),encoding='utf8')
(OUT/'BOSS_NAME_TEXT_REPORT.json').write_text(json.dumps(dict(changed_records=len(changes),cfg_files=len(files),changes=changes,files=files,canonical_dataset_unchanged=True,runtime_verified=False),ensure_ascii=False,indent=2),encoding='utf8');print('Boss-name consistency:',len(changes),'records in',len(files),'CFG files',flush=True)

"""Read all 32,067 effective target records from the final Base/Update archives."""
from pathlib import Path
import collections,json,re,struct,sys
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'))
from cfg_import import parse,sha
from arc0_append import parse_ft
OUT=R/'full-060';rows=[json.loads(l) for l in (R/'sw050_export/QA049_POLISH033.jsonl').open(encoding='utf8')]
assert len(rows)==32067
grouped=collections.defaultdict(list)
for row in rows:grouped[(row['source_kind'],row['file'])].append(row)
over=json.loads((R/'image-060/BOSS_NAME_TEXT_REPORT.json').read_text(encoding='utf8'));overfiles={(x['kind'],x['file']):x for x in over['files']}
names={x['id']:x['vi'] for x in over['changes']};checked=0;canonical_differences=[];preserved_japanese=[];unchanged_long_english=[]
for kind in ['base','update']:
 inv={x['path']:x for x in json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))};arc=(OUT/kind/'archive_a.fa').read_bytes();_,data,ft=parse_ft(arc)
 for (k,name),items in grouped.items():
  if k!=kind:continue
  p=R/'full-056/cfg'/kind/name
  if kind=='update' and name=='data/txt/ja/gamedata/chara/chara_text.cfg.bin':p=R/'chara-repair-057/update'/name
  if (kind,name) in overfiles:p=R/'image-060/cfg'/kind/name
  expected=p.read_bytes();entry=inv[name];_,_,off,n=struct.unpack_from('<4I',ft,entry['entry']*16);actual=arc[data+off:data+off+n]
  assert actual==expected,('translated CFG not in built archive',kind,name)
  strings=list(parse(actual)['raw'].values())
  for row in items:
   text=strings[row['index']].decode('utf8');checked+=1;canonical=names.get(row['id'],row['vi'])
   if text!=canonical:canonical_differences.append(dict(id=row['id'],canonical=canonical,effective=text))
   if re.search('[\u3040-\u30ff\u3400-\u9fff]',text):preserved_japanese.append(dict(id=row['id'],text=text))
   if text==row['source'] and len(text)>65 and len(re.findall('[A-Za-z]{2,}',text))>8:unchanged_long_english.append(row['id'])
assert checked==32067 and not unchanged_long_english
# CP056 shortened a small number of interface strings; keep the verified
# integration targets rather than silently restoring the longer handoff wording.
assert len(canonical_differences)<=30,canonical_differences[:5]
result=dict(records_read_back=checked,cfg_files=len(grouped),all_effective_targets_exact=True,prior_UI_polish_differences=canonical_differences,preserved_development_placeholders=preserved_japanese,unchanged_long_english_targets=unchanged_long_english,runtime_verified=False)
(OUT/'VERIFY_TEXT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print('Text readback:',checked,'records;',len(grouped),'CFG;',len(canonical_differences),'prior UI polish exceptions;',len(preserved_japanese),'preserved development strings',flush=True)

"""Hash-guarded full dataset integration with explicit blocked-file reporting."""
from pathlib import Path
import sys,json,re,collections
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'))
from cfg_import import parse,rebuild,import_file,require,sha
from arc0_append import replace
ROWS=R/'sw050_export/QA049_POLISH033.jsonl';OUT=R/'full-056';OUT.mkdir(exist_ok=True)
rows=[json.loads(s) for s in ROWS.read_text(encoding='utf8').splitlines()];groups=collections.defaultdict(list)
ui_fixes={'Chat':'Trò chuyện','Camera':'Góc nhìn','Poison':'Nhiễm độc','Dizzy':'Choáng váng','Paralysis':'Tê liệt','Sleep':'Ngủ','Petrified':'Hóa đá','Blinded':'Mù','Chaos':'Hỗn loạn','Farts':'Xì hơi','Spirited ♪':'Hứng khởi ♪','Slimey':'Nhớt nháp','Germs':'Vi khuẩn','Masochistic':'Khổ dâm','Elegant':'Thanh lịch','Casual':'Đời thường','Cool':'Cá tính','Sporty':'Thể thao','Smart':'Lịch lãm','Natural':'Tự nhiên','Formal':'Trang trọng','Futuristic':'Tương lai','Pop':'Sôi động','Work':'Lao động'}
fixes=[]
for x in rows:
 if x['file'].endswith(('/system_text.cfg.bin','/config_menu_text.cfg.bin')) and x['source']==x['vi'] and x['source'] in ui_fixes:
  fixes.append(dict(id=x['id'],source=x['source'],old_vi=x['vi'],vi=ui_fixes[x['source']],reason='verified untranslated generic UI label'));x['vi']=ui_fixes[x['source']]
(OUT/'UI_TEXT_FIXES.json').write_text(json.dumps(fixes,ensure_ascii=False,indent=2),encoding='utf8')
for x in rows:groups[x['source_kind'],x['file']].append(x)
targets={'base':{},'update':{}};results=[];residual=[]
for (kind,name),g in sorted(groups.items()):
 item=dict(source_kind=kind,file=name,rows=len(g))
 try:
  data=(R/'private-original'/kind/'extracted'/name).read_bytes()
  unchanged,_=import_file(data,[dict(x,vi=x['source']) for x in g]);require(unchanged==data,'no-change roundtrip')
  m=parse(data);t={}
  for x in g:
   old=x['pool_offset'];raw=bytes.fromhex(x['raw_hex']);target=x['vi'].encode('utf8')
   require(sha(data)==x['file_sha256'] and m['raw'][old]==raw and x['source'].encode('utf8')==raw,'source hash/string mismatch')
   require(re.findall(r'<[^<>]*>',x['source'])==re.findall(r'<[^<>]*>',x['vi']),'control tags mismatch: '+x['id'])
   if target!=raw:require(old in m['pointers'].values(),'unreferenced changed string')
   t[old]=target
   if target==raw:residual.append(dict(id=x['id'],source_kind=kind,file=name,source=x['source'],status=x.get('status'),reason='unchanged_translation'))
  require(len(t)==len(m['raw']),'pool coverage');candidate=rebuild(data,m,t)
  p=OUT/'cfg'/kind/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(candidate);require(p.read_bytes()==candidate,'file readback')
  targets[kind][name]=candidate;item.update(status='verified',changed=sum(t[o]!=m['raw'][o] for o in t),source_sha256=sha(data),candidate_sha256=sha(candidate))
 except Exception as exc:item.update(status='blocked',reason=str(exc))
 results.append(item)
summary=dict(dataset_sha256=sha(ROWS.read_bytes()),records=len(rows),files=len(results),counts=dict(collections.Counter(x['status'] for x in results)),changed=sum(x.get('changed',0) for x in results),font='Be Vietnam Pro SemiBold; user approved 2026-12-02; retained byte-for-byte',runtime_verified=False,details=results)
(OUT/'REPORT.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8');(OUT/'UNCHANGED_ROWS.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in residual),encoding='utf8')
for kind in targets:
 for folder,pattern in [(R/'font-be-056'/kind,'*.xf'),(R/'ui-fix-056'/kind,'*.xa')]:
  for p in folder.rglob(pattern):targets[kind][p.relative_to(folder).as_posix()]=p.read_bytes()
 source=(R/'private-original'/kind/'archive_a.fa').read_bytes();inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))
 candidate,changes=replace(source,inv,targets[kind]);dest=OUT/kind/'archive_a.fa';dest.parent.mkdir(exist_ok=True);dest.write_bytes(candidate);require(sha(dest.read_bytes())==sha(candidate),'archive readback')
 (OUT/f'{kind}_ARC0.json').write_text(json.dumps(dict(sha256=sha(candidate),all_payloads_verified=True,changes=changes),ensure_ascii=False,indent=2),encoding='utf8');print(kind,len(changes),'payload changes verified',flush=True)
print(json.dumps({k:v for k,v in summary.items() if k!='details'}));print('BLOCKED',json.dumps([x for x in results if x['status']=='blocked'],ensure_ascii=False))

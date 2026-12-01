from pathlib import Path
import sys,json,collections,re
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'tools-real'))
from cfg_import import parse,rebuild,import_file,sha,require
from arc0_append import replace

rows=[json.loads(s) for s in (R/'sw050_export/QA049_POLISH033.jsonl').read_text(encoding='utf8').splitlines()]
groups=collections.defaultdict(list)
for x in rows:
    f=x['file']
    if '/menu/' in f or '/ev/ev00_' in f or '/ev/ev01_' in f or f.endswith('/system_text.cfg.bin'):
        groups[x['source_kind'],f].append(x)
out=R/'early-test-v4-BeVietnamPro';out.mkdir(exist_ok=True)
targets={'base':{},'update':{}};report=[]
for (kind,name),g in sorted(groups.items()):
    b=(R/'private-original'/kind/'extracted'/name).read_bytes()
    # Validate all previously exported descriptors against the unmodified source.
    original_rows=[dict(x,vi=x['source']) for x in g]
    unchanged,_=import_file(b,original_rows)
    require(unchanged==b,'source roundtrip')
    m=parse(b);t={};changed=0
    for x in g:
        old=x['pool_offset'];v=x['vi'].encode('utf8')
        require(sha(b)==x['file_sha256'] and m['raw'][old]==bytes.fromhex(x['raw_hex']),'source mismatch')
        require(re.findall(r'<[^<>]*>',x['source'])==re.findall(r'<[^<>]*>',x['vi']),'control tag mismatch: '+x['id'])
        if v!=m['raw'][old]:
            require(old in m['pointers'].values(),'unreferenced changed string')
            changed+=1
        t[old]=v
    candidate=rebuild(b,m,t)
    require(len(t)==len(m['raw']),'pool coverage')
    targets[kind][name]=candidate
    report.append(dict(source_kind=kind,file=name,rows=len(g),changed=changed,sha256=sha(candidate)))
for kind in targets:
    for p in (R/'font-be-v5'/kind).rglob('*.xf'):
        targets[kind][p.relative_to(R/'font-be-v5'/kind).as_posix()]=p.read_bytes()
    for p in (R/'ui-fix-v3'/kind).rglob('*.xa'):
        targets[kind][p.relative_to(R/'ui-fix-v3'/kind).as_posix()]=p.read_bytes()
    source=(R/'private-original'/kind/'archive_a.fa').read_bytes()
    inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))
    candidate,changes=replace(source,inv,targets[kind])
    dest=out/kind/'archive_a.fa';dest.parent.mkdir(exist_ok=True);dest.write_bytes(candidate)
    require(sha(dest.read_bytes())==sha(candidate),'archive write readback')
    print(kind,'archive changes',len(changes),flush=True)
summary=dict(files=len(report),rows=sum(x['rows'] for x in report),changed=sum(x['changed'] for x in report),runtime_verified=False,details=report)
(out/'REPORT.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in summary.items() if k!='details'}))

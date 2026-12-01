"""Verified text integration only. No game binary or font writes."""
from pathlib import Path
import argparse, collections, hashlib, importlib.util, json, re, subprocess, sys, tempfile, zipfile
BASE='0ba1ff924b06ca16c7d6b51aebb7f3e6039dc685'
ROOT=Path(__file__).resolve().parent

def load(p): return json.loads(p.read_text(encoding='utf8'))
def jl_bytes(d): return [json.loads(x) for x in d.decode('utf8').splitlines() if x.strip()]
def digest(d): return hashlib.sha256(d).hexdigest()
def text_hash(s): return digest(s.encode('utf8'))
def require(ok,msg):
    if not ok: raise ValueError(msg)
def write_json(p,obj): p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def write_jsonl(p,items):
    with p.open('w',encoding='utf8',newline='\n') as f:
        for x in items:f.write(json.dumps(x,ensure_ascii=False)+'\n')
def get_batch(bid,results,repo):
    p=results/(bid+'.jsonl')
    if p.is_file():return p.read_bytes()
    if repo:
        r=subprocess.run(['git','-C',str(repo),'show',f'{BASE}:Xenoblade3D/results/{bid}.jsonl'],capture_output=True)
        require(r.returncode==0,f'Cannot retrieve pinned {bid}: {r.stderr.decode(errors="replace")}')
        return r.stdout
    return None

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=ROOT/'Xenoblade3D_ChuyenGiao_Cloud_20261129.zip',help='Original source zip or extracted directory')
    parser.add_argument('--results',type=Path,default=ROOT/'results',help='Directory of original CP040 results')
    parser.add_argument('--repo',type=Path,help='Local clone containing the pinned commit; retrieves any missing batches via git show')
    parser.add_argument('--checkpoint',type=Path,default=ROOT/'CHECKPOINT_CLOUD_CP040.json')
    parser.add_argument('--overlay',type=Path,default=ROOT/'FINAL_POLISH_001.jsonl')
    parser.add_argument('--out',type=Path,default=ROOT/'effective_text')
    parser.add_argument('--audit-available',action='store_true',help='Allow incomplete read-only audit; NEVER writes integrated data')
    a=parser.parse_args();cp=load(a.checkpoint)
    require(cp['checkpoint']=='CLOUD_CP040' and cp['total_references']==36876,'Unexpected checkpoint')
    require(len(cp['completed_batches'])==496,'Incorrect batch ledger')
    require(not a.out.exists() or a.audit_available,'Output already exists; choose a new output path')
    with tempfile.TemporaryDirectory() as temp:
        source=a.source
        if source.is_file():
            source=Path(temp)/'source';source.mkdir()
            with zipfile.ZipFile(a.source) as z:
                for n in z.namelist():require((source/n).resolve().is_relative_to(source.resolve()),f'Unsafe ZIP path {n}')
                require(z.testzip() is None,'Source ZIP CRC failed');z.extractall(source)
        hashes=load(source/'SHA256.json');require(len(hashes)==519,'Unexpected source checksum count')
        for p,h in hashes.items():require(digest((source/p).read_bytes())==h,f'Source checksum mismatch: {p}')
        spec=importlib.util.spec_from_file_location('xeno_original_validator',source/'validate_cloud_results.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
        original=v.jl(source/'SOURCE_CURRENT_VI.jsonl');src={x['key']:x for x in original};require(len(src)==len(original)==36876,'Duplicate or missing source keys')
        manifest=load(source/'BATCH_MANIFEST.json');require(len(manifest)==496,'Unexpected manifest size')
        ledger={x['batch_id']:x for x in cp['completed_batches']};require(set(ledger)=={x['batch_id'] for x in manifest},'Ledger/manifest mismatch')
        lockrows=v.jl(source/'REWRITES_LOCKED_9506.jsonl');lock={x['key']:x for x in lockrows};require(len(lock)==len(lockrows)==9506,'Unexpected locked count')
        effective={};orig_status=collections.Counter();effective_status=collections.Counter();batches={};all_keys=set(lock);missing=[]
        for k,r in lock.items():
            s=src[k];require(r['source_vi_sha256']==s['source_vi_sha256']==text_hash(s['source_vi']) and r['before_vi']==s['source_vi'],f'Locked mismatch {k}')
            effective[k]=(r['vi'],'LOCKED','locked')
        overlay=v.jl(a.overlay);ov={x['key']:x for x in overlay};require(len(overlay)==len(ov)==95 and not set(ov)&set(lock),'Overlay count/locked conflict')
        applied=set();declared=set();sources_by_batch={};effective_rows={}
        for m in manifest:
            bid=m['batch_id'];srows=v.jl(source/m['file']);sm={s['key']:s for s in srows};require(len(sm)==len(srows)==m['count'],f'Source key count {bid}')
            require(not set(sm)&all_keys,f'Duplicate or locked source ID in {bid}');all_keys.update(sm);sources_by_batch[bid]=sm
            for k,s in sm.items():
                base=src[k];require(all(s.get(f)==base.get(f) for f in ('kind','source_vi','source_vi_sha256','english_reference','english_sha256')),f'Snapshot mismatch {k}')
            raw=get_batch(bid,a.results,a.repo)
            if raw is None:missing.append(bid);continue
            require(digest(raw)==ledger[bid]['sha256'],f'CP040 result hash mismatch {bid}')
            rs=jl_bytes(raw);keys=[r['key'] for r in rs];require(len(keys)==len(set(keys))==len(sm) and set(keys)==set(sm),f'Batch key mismatch {bid}')
            statuses=collections.Counter(r['status'] for r in rs);require(dict(statuses)==ledger[bid]['by_status'],f'CP040 status mismatch {bid}')
            orig_status.update(statuses);out=[]
            for r in rs:
                k=r['key'];s=sm[k];t=v.check(r,s);current=r;origin='CP040'
                if k in ov:
                    o=ov[k];require(o['batch_id']==bid and text_hash(t)==o['previous_vi_sha256'],f'Overlay stale {k}')
                    current=o['replacement'];require(current['key']==k and current['source_vi_sha256']==r['source_vi_sha256'],f'Overlay key/hash mismatch {k}')
                    n=v.check(current,s);require(text_hash(n)==o['new_vi_sha256'] and v.tags(n)==v.tags(t) and n.count('@')==t.count('@') and re.findall(r'#\d+',n)==re.findall(r'#\d+',t),f'Overlay control/hash mismatch {k}')
                    t=n;origin='FINAL_POLISH_001';applied.add(k)
                effective[k]=(t,current['status'],origin);effective_status[current['status']]+=1;out.append(current)
            batches[bid]=len(rs);effective_rows[bid]=out
        require(all_keys==set(src),'Manifest + locked does not cover source exactly')
        for k,o in ov.items():
            bid=o['batch_id'];require(bid in sources_by_batch and k in sources_by_batch[bid],f'Wrong overlay target {k}')
            if bid in missing:
                # Validate replacement directly against source, but cannot assert previous-row hash until original batch is present.
                s=sources_by_batch[bid][k];require(text_hash(v.check(o['replacement'],s))==o['new_vi_sha256'],f'Unavailable overlay invalid {k}');declared.add(k)
        report={'base_commit':BASE,'source_checksums_verified':len(hashes),'locked_preserved':len(lock),'validated_original_batches':len(batches),'missing_original_batches':missing,'source_key_count':len(all_keys),'available_text_count':len(effective),'applied_overlay_count':len(applied),'source_validated_pending_base_overlay_count':len(declared),'original_status':dict(orig_status),'effective_unlocked_status':dict(effective_status),'font_fit_verified':False,'runtime_verified':False,'image_verified':False,'patch_ready':False}
        if a.audit_available:
            print(json.dumps(report,ensure_ascii=False,indent=2));return
        require(not missing,f'Missing original batches: {missing}. Provide --repo with pinned commit or all originals.')
        require(len(effective)==36876 and len(applied)==95 and len(batches)==496,'Incomplete integration')
        require(dict(orig_status)==cp['by_status'],'Full CP040 status mismatch')
        pending=[k for k,(t,status,origin) in effective.items() if status=='NEEDS_CONTEXT'];require(pending==['bdat:BTL_skilllist:98:rvs_caption'] or set(pending)=={'bdat:BTL_skilllist:98:rvs_caption'},f'Unexpected context queue: {pending}')
        a.out.mkdir(parents=True);(a.out/'results').mkdir()
        for b,rs in effective_rows.items():write_jsonl(a.out/'results'/f'{b}.jsonl',rs)
        output=[]
        for s in original:
            k=s['key'];t,status,origin=effective[k];x={n:s[n] for n in ('key','kind','index','file','path','table','field','source_vi_sha256','english_sha256') if n in s};x.update(vi=t,status=status,origin=origin);output.append(x)
        write_jsonl(a.out/'effective_text.jsonl',output)
        report['needs_context']=pending;report['resolved_total']=36876-len(pending);report['effective_batch_sha256']={b:digest((a.out/'results'/f'{b}.jsonl').read_bytes()) for b in batches}
        write_json(a.out/'VALIDATION_REPORT.json',report);print(json.dumps({k:v for k,v in report.items() if k!='effective_batch_sha256'},ensure_ascii=False,indent=2))

if __name__=='__main__':
    try: main()
    except (ValueError,AssertionError,KeyError,FileNotFoundError,zipfile.BadZipFile) as e:sys.exit(f'FAIL: {e}')

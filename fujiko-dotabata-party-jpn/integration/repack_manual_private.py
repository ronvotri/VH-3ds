"""Repack the translated manual for private QA, never into the Luma game mod.

This closes the archive-writing step only. System-font dependency and the
separate manual CFA installation still require verification.
"""
import argparse,collections,json,struct
from pathlib import Path
from asset_pipeline import sha,jsonout
from formats import darc
from native_repack import patch_darc

def decode_lz10(b):
    assert b[0]==0x10
    n=int.from_bytes(b[1:4],'little');out=bytearray();p=4
    assert 0<n<0x1000000
    while len(out)<n:
        flags=b[p];p+=1
        for bit in range(7,-1,-1):
            if len(out)==n:break
            if flags&(1<<bit):
                a,c=b[p:p+2];p+=2;length=(a>>4)+3;distance=((a&15)<<8|c)+1
                assert distance<=len(out) and len(out)+length<=n
                for _ in range(length):out.append(out[-distance])
            else:out.append(b[p]);p+=1
    return bytes(out)

def encode_lz10(raw):
    assert 0<len(raw)<0x1000000
    out=bytearray(b'\x10'+len(raw).to_bytes(3,'little'));p=0
    index=collections.defaultdict(lambda:collections.deque(maxlen=64))
    while p<len(raw):
        flag_pos=len(out);out.append(0)
        for bit in range(7,-1,-1):
            if p==len(raw):break
            best=0;distance=0;limit=min(18,len(raw)-p)
            if limit>=3:
                for prev in reversed(index[raw[p:p+3]]):
                    dist=p-prev
                    if dist>4096:break
                    length=3
                    while length<limit and raw[prev+length]==raw[p+length]:length+=1
                    if length>best:best=length;distance=dist
                    if best==limit:break
            if best>=3:
                out[flag_pos]|=1<<bit;code=((best-3)<<12)|(distance-1)
                out.extend(code.to_bytes(2,'big'));step=best
            else:out.append(raw[p]);step=1
            for q in range(p,p+step):
                if q+3<=len(raw):index[raw[q:q+3]].append(q)
            p+=step
    result=bytes(out);assert decode_lz10(result)==raw
    return result

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();project=Path(a.project);candidate=Path(a.candidate)
    original=(project/'local-original/manual/Manual.bcma').read_bytes()
    changes={};expected={};rows=[];used=set()
    for name,compressed,_ in darc(original):
        archive=Path(name).stem;raw=decode_lz10(compressed);replacements={}
        for child,old,_ in darc(raw):
            key=archive+'/'+child.removeprefix('./');expected[key]=old
            alternatives=[candidate/'private-manual-layouts'/key,candidate/'private-manual-textures'/key]
            present=[p for p in alternatives if p.is_file()];assert len(present)<=1,key
            if present:
                new=present[0].read_bytes();replacements[child]=new;expected[key]=new;used.add(present[0])
        rebuilt=patch_darc(raw,replacements,darc)
        changes[name]=encode_lz10(rebuilt) if rebuilt!=raw else compressed
        rows.append(dict(archive=name,changed_members=sum(expected[archive+'/'+n.removeprefix('./')]!=b for n,b,_ in darc(raw)),decompressed_bytes=len(rebuilt)))
    supplied={p for folder in ['private-manual-layouts','private-manual-textures']for p in (candidate/folder).rglob('*')if p.is_file()}
    assert used==supplied,'Unconsumed or unknown manual resource'
    result=patch_darc(original,changes,darc);seen={}
    for name,compressed,_ in darc(result):
        for child,b,_ in darc(decode_lz10(compressed)):seen[Path(name).stem+'/'+child.removeprefix('./')]=b
    assert seen==expected and len(seen)==236
    dest=candidate/'private-manual-repacked';dest.mkdir(exist_ok=True)
    (dest/'Manual.bcma').write_bytes(result)
    report=dict(source_sha256=sha(original),result_sha256=sha(result),bytes=len(result),archives=rows,members_readback=len(seen),supplied_resources_consumed=len(used),font_dependency='cbf_std.bcfnt shared system font; private embedding not verified',packaged_in_luma=False,runtime_verified=False,install_cfa_verified=False)
    jsonout(candidate/'MANUAL_REPACK_QA.json',report);print(json.dumps(report,ensure_ascii=False))

if __name__=='__main__':main()

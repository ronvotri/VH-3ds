"""Exact-source repair of invalid optional NOUN_INFO references, then translate.
The absent optional string cannot be reconstructed. Use the same nullable
sentinel as all 616 other Base/Update NOUN_INFO field-2 values. Do not invent it.
The generic CFG parser remains strict and unmodified.
"""
from pathlib import Path
import sys,json,struct,re
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'))
from cfg_import import parse,rebuild,sha,u32,align,require
NAME='data/txt/ja/gamedata/chara/chara_text.cfg.bin'
EXPECTED='f420ad7663093898530e08d88c2db66d01c7220f73cc065a29809beaa59085e1'
FIELDS=[21740,21812,21884,21956,22028,22100,22172]
LABELS=[663007921,1350795815,3381318557,3196969739,552171176,1475233342,3471251332]
def repair(source):
 require(sha(source)==EXPECTED,'unexpected source; refuse repair')
 count,start,size,n=struct.unpack_from('<4I',source);require((count,start,size,n)==(335,23888,3803,323),'unexpected source layout')
 pool=source[start:start+size];require(pool.endswith(b'\0') and len(pool.split(b'\0')[:-1])==322,'unexpected actual pool')
 # Independently verify field positions, node kinds, IDs, null alternatives.
 evidence=[];bad=[]
 for kind in ['base','update']:
  b=(R/'private-original'/kind/'extracted'/NAME).read_bytes();nodes,ps,sz,ns=struct.unpack_from('<4I',b);p=16;nulls=0
  for idx in range(nodes):
   tag=u32(b,p);cnt=b[p+4];v=align(p+5+(cnt+3)//4,4)
   if tag==0x2240ea93:
    require(cnt==15 and ((b[p+5]>>4)&3)==0,'unexpected NOUN_INFO field schema')
    value=u32(b,v+8)
    if value==0xffffffff:nulls+=1
    else:
     require(kind=='update' and value==6487 and value>=sz,'unknown optional reference')
     bad.append((v+8,u32(b,v)))
   p=v+4*cnt
  evidence.append(dict(source_kind=kind,valid_null_optional_fields=nulls))
 require(evidence==[dict(source_kind='base',valid_null_optional_fields=292),dict(source_kind='update',valid_null_optional_fields=324)],'null evidence drift')
 require(bad==list(zip(FIELDS,LABELS)),'invalid node identities drift')
 fixed=bytearray(source);struct.pack_into('<I',fixed,12,322)
 for pos in FIELDS:struct.pack_into('<I',fixed,pos,0xffffffff)
 allowed=set(range(12,16))|{p+i for p in FIELDS for i in range(4)}
 require(all(a==b or i in allowed for i,(a,b) in enumerate(zip(source,fixed))),'unexpected repair byte')
 model=parse(fixed);require(rebuild(fixed,model,model['raw'])==fixed,'repaired no-change roundtrip')
 require(fixed[start:start+size]==pool and fixed[model['key']:]==source[model['key']:],'pool/key changed during repair')
 return bytes(fixed),evidence
if __name__=='__main__':
 source=(R/'private-original/update/extracted'/NAME).read_bytes();fixed,evidence=repair(source);m=parse(fixed)
 rows=[json.loads(s) for s in (R/'sw050_export/QA049_POLISH033.jsonl').read_text(encoding='utf8').splitlines()];rows=[x for x in rows if x['source_kind']=='update' and x['file']==NAME];require(len(rows)==322,'row coverage');targets={}
 for x in rows:
  off=x['pool_offset'];raw=bytes.fromhex(x['raw_hex']);require(x['file_sha256']==EXPECTED and m['raw'][off]==raw and x['source'].encode()==raw,'source row mismatch')
  require(re.findall('<[^<>]*>',x['source'])==re.findall('<[^<>]*>',x['vi']),'control tag mismatch')
  if x['vi'].encode()!=raw:require(off in m['pointers'].values(),'unreferenced changed name')
  targets[off]=x['vi'].encode()
 require(set(targets)==set(m['raw']),'pool coverage');out=rebuild(fixed,m,targets);after=parse(out)
 require(all(out[pos:pos+4]==b'\xff'*4 for pos in FIELDS),'nullable reference changed')
 dest=R/'chara-repair-057/update'/NAME;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(out);require(dest.read_bytes()==out,'write readback')
 report=dict(source_sha256=EXPECTED,repaired_sha256=sha(fixed),candidate_sha256=sha(out),rows=len(rows),changed=sum(x['source']!=x['vi'] for x in rows),header_count_corrected_from=323,header_count_corrected_to=322,optional_fields_replaced_with_valid_null=FIELDS,evidence=evidence,pool_and_key_preserved_during_source_repair=True,missing_optional_text_not_reconstructed=True,all_final_pointers_valid=True,runtime_verified=False)
 (R/'chara-repair-057/REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report))

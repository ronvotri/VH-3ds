"""Append-only ARC0 replacement for the observed uncompressed file table.
Preserves directory/name tables, entry order and every unselected byte.
"""
from pathlib import Path
import struct,hashlib,json,sys

def sha(b):return hashlib.sha256(b).hexdigest()
def parse_ft(b):
 assert b[:4]==b'ARC0';t1,t2,t3,names,data=struct.unpack_from('<5I',b,4);assert 72<=t1<t2<t3<names<data<=len(b)
 header=struct.unpack_from('<I',b,t3)[0];assert header&7==0
 size=header>>3;assert size%16==0 and t3+4+size<=names
 ft=b[t3+4:t3+4+size];assert len(ft)//16==struct.unpack_from('<I',b,28)[0]
 for crc,no,off,length in struct.iter_unpack('<4I',ft):assert data+off+length<=len(b)
 return t3,data,ft

def replace(source,inventory,targets):
 t3,data,ft=parse_ft(source);assert len(inventory)==len(ft)//16;byname={x['path']:x for x in inventory};assert len(byname)==len(inventory) and set(targets)<=set(byname)
 out=bytearray(source);allowed=set();changed=[]
 for name,new in sorted(targets.items()):
  entry=byname[name];i=entry['entry'];crc,no,off,length=struct.unpack_from('<4I',ft,i*16);assert entry['offset']==data+off and entry['bytes']==length and sha(source[data+off:data+off+length])==entry['sha256']
  if new==source[data+off:data+off+length]:continue
  out.extend(bytes((-len(out))%16));new_off=len(out)-data;out.extend(new);field=t3+4+i*16+8;struct.pack_into('<II',out,field,new_off,len(new));allowed.update(range(field,field+8));changed.append({'path':name,'entry':i,'source_sha256':entry['sha256'],'candidate_sha256':sha(new),'source_bytes':length,'candidate_bytes':len(new)})
 assert all(a==b or i in allowed for i,(a,b) in enumerate(zip(source,out)))
 _,_,newft=parse_ft(out)
 for e in inventory:
  crc,no,off,length=struct.unpack_from('<4I',newft,e['entry']*16);assert (crc,no)==struct.unpack_from('<II',ft,e['entry']*16)
  payload=out[data+off:data+off+length];assert bytes(payload)==targets.get(e['path'],source[e['offset']:e['offset']+e['bytes']])
 return bytes(out),changed

if __name__=='__main__':
 root=Path(__file__).resolve().parent.parent;survey=root.parent/'SnackWorldTrejarers-VietHoa/khao_sat';dest=root/'arc0-pilot';dest.mkdir(exist_ok=True);reports=[]
 for kind in ['base','update']:
  source=(root/'private-original'/kind/'archive_a.fa').read_bytes();inv=json.loads((survey/(kind+'_arc0_inventory.json')).read_text(encoding='utf8'));noop,_=replace(source,inv,{});assert noop==source
  targets={}
  for folder in [root/'pilot-real-cfg-v2/experimental'/kind,root/'font-candidate'/kind]:
   for p in folder.rglob('*'):
    if p.is_file():targets[p.relative_to(folder).as_posix()]=p.read_bytes()
  candidate,changes=replace(source,inv,targets);out=dest/kind/'archive_a.fa';out.parent.mkdir(exist_ok=True);out.write_bytes(candidate);assert sha(out.read_bytes())==sha(candidate)
  reports.append({'source_kind':kind,'source_sha256':sha(source),'candidate_sha256':sha(candidate),'source_entries':len(inv),'no_change_byte_identical':True,'all_selected_and_unselected_payloads_verified':True,'only_selected_offset_size_fields_changed_in_original_prefix':True,'compression_algorithm_changed':False,'changes':changes,'runtime_verified':False})
  print(kind,'files',len(changes),'entries verified',len(inv),'size',len(candidate),flush=True)
 (dest/'REPORT.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf8')

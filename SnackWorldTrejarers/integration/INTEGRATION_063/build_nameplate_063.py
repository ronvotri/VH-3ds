"""CP063: minimal, table-preserving nameplate coordinate patch in shared XQ32."""
from pathlib import Path
import sys,struct,json,zlib,hashlib
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'))
from arc0_append import parse_ft,replace
from imgc_rgb5551 import raw_l5
from build_font_candidate import pack_l5
from cfg_import import parse
OUT=R/'full-063';OUT.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()

def patch_script(b):
 h=list(struct.unpack_from('<10H',b,4));fc,fo,jo,jc,io,ic,ao,ac,gc,so=h
 offsets=[fo*4,jo*4,io*4,ao*4,so*4,len(b)]
 compressed=[b[a:z] for a,z in zip(offsets,offsets[1:])]
 tables=[raw_l5(c) for c in compressed]
 fs,js,ins,args,ss=tables;assert len(fs)==fc*24 and len(ins)==ic*12 and len(args)==ac*8
 functions=[]
 for fi,x in enumerate(struct.iter_unpack('<II6hI',fs)):
  name=ss[x[0]:].split(b'\0')[0].decode('utf8')
  if name=='MakeMessageBalloonWin':functions.append((fi,x))
 assert len(functions)==1
 fi,f=functions[0];start,end=f[2:4];changes=[];newargs=bytearray(args)
 for idx in range(start,end):
  a,n,ret,op,zero=struct.unpack_from('<4hI',ins,idx*12)
  vals=[struct.unpack_from('<II',args,(a+j)*8) for j in range(n)]
  target=None
  if (op,ret,vals)==(151,1004,[(4,2018),(3,0x41a00000)]):target=32.0
  if (op,ret,vals)==(151,1005,[(4,1007),(3,0x40c00000)]):target=-6.0
  if target is not None:
   ai=a+1;uses=[j for j in range(ic) if (lambda x:x[0]<=ai<x[0]+x[1])(struct.unpack_from('<2h',ins,12*j))]
   assert uses==[idx],uses
   old=struct.unpack_from('<f',args,ai*8+4)[0];struct.pack_into('<f',newargs,ai*8+4,target)
   changes.append(dict(function=fi,instruction=idx,argument=ai,old=old,new=target))
 assert len(changes)==2
 assert all(a==z or j in {c['argument']*8+4+k for c in changes for k in range(4)} for j,(a,z) in enumerate(zip(args,newargs)))
 compressed[3]=pack_l5(bytes(newargs));out=bytearray(b[:offsets[0]])
 for i,c in enumerate(compressed):
  out.extend(bytes((-len(out))%4));newpos=len(out)//4
  if i==4:struct.pack_into('<H',out,22,newpos)
  # Only arguments grew; the other first four table starts stay fixed.
  elif i<4:assert newpos==[fo,jo,io,ao][i]
  out.extend(c)
 out=bytes(out)
 nh=struct.unpack_from('<10H',out,4);nt=[raw_l5(out[o*4:]) for o in [nh[1],nh[2],nh[4],nh[6],nh[9]]]
 assert all(nt[i]==t for i,t in enumerate(tables) if i!=3) and nt[3]==bytes(newargs)
 assert nh[:9]==tuple(h[:9])
 return out,changes

def main():
 reports=[];verified=0;fontchecks=[];cfg_records=0
 for kind in ['base','update']:
  arc=(R/'full-062'/kind/'archive_a.fa').read_bytes();_,data,ft=parse_ft(arc)
  inv=json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))
  targets={};script_changes=[]
  for e in inv:
   _,_,off,n=struct.unpack_from('<4I',ft,e['entry']*16);b=arc[data+off:data+off+n];e.update(offset=data+off,bytes=n,sha256=sha(b))
   if e['path']=='seq/prog_common_0.03.16.xq':
    candidate,changes=patch_script(b);targets[e['path']]=candidate;script_changes=changes
    dest=OUT/'script'/kind/e['path'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(candidate)
  assert len(targets)==1
  candidate,changed=replace(arc,inv,targets);dest=OUT/kind/'archive_a.fa';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(candidate)
  _,nd,nft=parse_ft(candidate);assert len(nft)==len(ft)
  for e in inv:
   _,_,off,n=struct.unpack_from('<4I',nft,16*e['entry']);new=candidate[nd+off:nd+off+n];old=arc[e['offset']:e['offset']+e['bytes']]
   assert new==targets.get(e['path'],old);verified+=1
   if e['path'].startswith('fnt/') and e['path'].endswith('.xf'):
    assert old==new;fontchecks.append(dict(kind=kind,path=e['path'],sha256=sha(new)))
  rep=dict(kind=kind,parent_sha256=sha(arc),sha256=sha(candidate),all_selected_and_unselected_payloads_verified=True,changes=changed,script_changes=script_changes)
  (OUT/f'{kind}_ARC0.json').write_text(json.dumps(rep,indent=2),encoding='utf8');reports.append(rep)
  print(kind,'one shared script patched; all archive payloads read back',flush=True)
 qa=json.loads((R/'full-062/VERIFICATION.json').read_text(encoding='utf8'))
 qa.update(checkpoint='CP063',parent='CP062',nameplate_top_shift_pixels=-12,nameplate_lower_fallback_shift_pixels=12,shared_scripts_changed=2,script_float_operands_changed=4,all_script_functions_jumps_and_instructions_byte_identical=True,all_other_archive_payloads_byte_identical=True,archive_payloads_read_back=verified,runtime_verified=False,hardware_verified=False)
 (OUT/'VERIFICATION.json').write_text(json.dumps(qa,indent=2),encoding='utf8')
 (OUT/'BUILD_REPORT.json').write_text(json.dumps(dict(checkpoint='CP063',parent='CP062',script_changes=reports,font_unchanged=True,text_unchanged=True,images_unchanged=True,runtime_verified=False),indent=2),encoding='utf8')
 print('Two coordinate operands per shared script; fonts, text, images unchanged',flush=True)
if __name__=='__main__':main()

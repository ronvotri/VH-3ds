"""Read-only Snack World IMGC RGB5551 decoder; rejects other variants."""
from pathlib import Path
import struct,sys,json
import numpy as np
from PIL import Image
from xf_audit import decompress

def raw_l5(b):return decompress(b,struct.unpack_from('<I',b)[0]>>3)[0]
def decode_xi(b):
 assert b[:8]==b'IMGC00\0\0' and b[10]==2 and b[13]==16
 w,h=struct.unpack_from('<HH',b,16);start=struct.unpack_from('<I',b,28)[0];ts1,ts2,ps=struct.unpack_from('<3I',b,52)
 table=raw_l5(b[start:start+ts1]);pixels=raw_l5(b[start+ts2:start+ts2+ps]);assert len(pixels)%128==0
 if table[:2]==b'\x53\x04':prefix=table[:8];ids=struct.unpack_from('<'+'I'*((len(table)-8)//4),table,8);null=0xffffffff
 else:prefix=b'';ids=struct.unpack('<'+'H'*(len(table)//2),table);null=0xffff
 aw=(w+7)//8*8;ah=(h+7)//8*8;assert len(ids)==aw*ah//64
 values=np.frombuffer(pixels,dtype='<u2').reshape(-1,64);canvas=np.zeros((ah,aw),dtype=np.uint16)
 for i,entry in enumerate(ids):
  if entry==null:tile=np.zeros(64,dtype=np.uint16)
  else:assert entry<len(values);tile=values[entry]
  tx=i%(aw//8)*8;ty=i//(aw//8)*8
  for k in range(64):
   x=((k>>1)&1)|((k>>2)&2)|((k>>3)&4);y=(k&1)|((k>>1)&2)|((k>>2)&4);canvas[ty+y,tx+x]=tile[k]
 return canvas,{'w':w,'h':h,'prefix':prefix.hex(),'original_header':b[:72].hex(),'source_bytes':len(b),'tile_count':len(ids)}
if __name__=='__main__':
 root=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(root.parent/'SnackWorldTrejarers-VietHoa/tools'));from export_text import xpck
 out=root/'font-inspection';out.mkdir(exist_ok=True)
 for kind in ['base','update']:
  for name in ['ft_nrm','ft_sml']:
   b=(root/'private-original'/kind/'extracted/fnt'/f'{name}.xf').read_bytes();e=next(x for x in xpck(b) if x['name']=='000.xi');v,meta=decode_xi(b[e['offset']:e['offset']+e['bytes']]);rgba=np.stack([((v>>11)&31)*255//31,((v>>6)&31)*255//31,((v>>1)&31)*255//31,np.full_like(v,255)],axis=-1).astype('uint8');Image.fromarray(rgba,'RGBA').save(out/f'{kind}_{name}_atlas.png');(out/f'{kind}_{name}_meta.json').write_text(json.dumps(meta,indent=2),encoding='utf8');print(kind,name,meta['w'],meta['h'])

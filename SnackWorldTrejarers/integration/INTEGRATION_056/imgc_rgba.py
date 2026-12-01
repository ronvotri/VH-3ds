"""Read-only IMGC RGBA8888, RGBA4444 and RGB888 tile decoder."""
import struct
import numpy as np
from imgc_rgb5551 import raw_l5
def decode(b):
 fmt=b[10];assert b[:8]==b'IMGC00\0\0' and fmt in (0,1,3);depth={0:32,1:16,3:24}[fmt];assert b[13]==depth
 w,h=struct.unpack_from('<HH',b,16);start=struct.unpack_from('<I',b,28)[0];s1,s2,ps=struct.unpack_from('<3I',b,52);t=raw_l5(b[start:start+s1]);p=raw_l5(b[start+s2:start+s2+ps]);prefix=8 if t[:2]==b'\x53\x04' else 0;size=4 if prefix else 2;ids=struct.unpack('<'+('I' if size==4 else 'H')*((len(t)-prefix)//size),t[prefix:]);null=(1<<(size*8))-1
 stride=64*depth//8;assert len(p)%stride==0;aw=(w+7)//8*8;ah=(h+7)//8*8;assert len(ids)==aw*ah//64
 if fmt==0:a=np.frombuffer(p,dtype='uint8').reshape(-1,64,4)[:,:,[3,2,1,0]]
 elif fmt==3:
  rgb=np.frombuffer(p,dtype='uint8').reshape(-1,64,3)[:,:,::-1];a=np.concatenate([rgb,np.full((*rgb.shape[:2],1),255,dtype='uint8')],axis=2)
 else:
  v=np.frombuffer(p,dtype='<u2').reshape(-1,64);a=np.stack([((v>>12)&15)*17,((v>>8)&15)*17,((v>>4)&15)*17,(v&15)*17],axis=-1).astype('uint8')
 out=np.zeros((ah,aw,4),dtype='uint8')
 for pos,i in enumerate(ids):
  if i==null:continue
  assert i<len(a);tx=pos%(aw//8)*8;ty=pos//(aw//8)*8
  for k in range(64):
   x=((k>>1)&1)|((k>>2)&2)|((k>>3)&4);y=(k&1)|((k>>1)&2)|((k>>2)&4);out[ty+y,tx+x]=a[i,k]
 return out,dict(w=w,h=h)

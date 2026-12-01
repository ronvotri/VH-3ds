"""Guarded native RGB(A) IMGC tile editor, retaining all unchanged tiles."""
import struct
import numpy as np
from imgc_rgba import decode
from imgc_rgb5551 import raw_l5
from build_font_candidate import pack_l5
def encode(source,new):
 old,m=decode(source);assert new.dtype==np.uint8 and new.shape==old.shape
 if np.array_equal(new,old):return source,0
 fmt=source[10];stride={0:256,1:128,3:192}[fmt];start=struct.unpack_from('<I',source,28)[0];s1,s2,ps=struct.unpack_from('<3I',source,52)
 assert start==72
 table=raw_l5(source[start:start+s1]);pixels=bytearray(raw_l5(source[start+s2:start+s2+ps]));prefix=table[:8] if table[:2]==b'\x53\x04' else b'';size=4 if prefix else 2;code='I' if prefix else 'H';ids=list(struct.unpack('<'+code*((len(table)-len(prefix))//size),table[len(prefix):]));changed=[];expected=old.copy()
 for pos in range(len(ids)):
  x=pos%(old.shape[1]//8)*8;y=pos//(old.shape[1]//8)*8;tile=new[y:y+8,x:x+8]
  if np.array_equal(tile,old[y:y+8,x:x+8]):continue
  order=np.array([tile[(k&1)|((k>>1)&2)|((k>>2)&4),((k>>1)&1)|((k>>2)&2)|((k>>3)&4)] for k in range(64)],dtype=np.uint8)
  if fmt==0:data=order[:,[3,2,1,0]].tobytes();expected[y:y+8,x:x+8]=tile
  elif fmt==3:
   assert np.all(tile[:,:,3]==255);data=order[:,[2,1,0]].tobytes();expected[y:y+8,x:x+8]=tile
  else:
   q=(order.astype(np.uint16)+8)//17;v=(q[:,0]<<12)|(q[:,1]<<8)|(q[:,2]<<4)|q[:,3];data=v.astype('<u2').tobytes();expected[y:y+8,x:x+8]=((tile.astype(np.uint16)+8)//17*17).astype(np.uint8)
  assert len(data)==stride;ids[pos]=len(pixels)//stride;pixels.extend(data);changed.append(pos)
 null=(1<<(size*8))-1;assert all(0<=i<null for pos,i in enumerate(ids) if pos in changed)
 t=pack_l5(prefix+struct.pack('<'+code*len(ids),*ids));p=pack_l5(bytes(pixels));pad=bytes((-len(t))%4);h=bytearray(source[:72]);struct.pack_into('<3I',h,52,len(t),len(t)+len(pad),len(p));out=bytes(h)+t+pad+p;out+=bytes((-len(out))%4);got,after=decode(out);assert after==m and np.array_equal(got,expected)
 return out,len(changed)

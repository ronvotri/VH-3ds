"""Independent IMGC ETC1/A4 tile reader/writer. Unchanged tile bytes are retained."""
import struct
import numpy as np
from PIL import Image
from imgc_rgb5551 import raw_l5
from build_font_candidate import pack_l5
ORDER=[0,4,1,5,8,12,9,13,2,6,3,7,10,14,11,15]
MOD=[[2,8,-2,-8],[5,17,-5,-17],[9,29,-9,-29],[13,42,-13,-42],[18,60,-18,-60],[24,80,-24,-80],[33,106,-33,-106],[47,183,-47,-183]]
def xy(k):return ((k>>1)&1)|((k>>2)&2)|((k>>3)&4),(k&1)|((k>>1)&2)|((k>>2)&4)
def tile_decode(b,alpha):
 out=np.zeros((8,8,4),dtype='uint8');stride=16 if alpha else 8
 for block in range(4):
  off=block*stride;a=int.from_bytes(b[off:off+8],'little') if alpha else (1<<64)-1;c=int.from_bytes(b[off+stride-8:off+stride],'little')
  l=c&65535;m=c>>16&65535;flags=c>>32&255;rgb=[c>>56&255,c>>48&255,c>>40&255];diff=bool(flags&2);flip=bool(flags&1)
  if diff:
   v=[q>>3 for q in rgb];v2=[x+((q&7)-8 if q&4 else q&7) for x,q in zip(v,rgb)];colors=[[q*8+(q>>2) for q in arr] for arr in [v,v2]]
  else:colors=[[q>>4 for q in rgb],[q&15 for q in rgb]];colors=[[q*17 for q in arr] for arr in colors]
  for k,i in enumerate(ORDER):
   which=1 if i&(2 if flip else 8) else 0;tab=(flags>>2&7) if which else flags>>5&7;modifier=MOD[tab][((m>>i&1)<<1)|(l>>i&1)];x,y=xy(block*16+k)
   out[y,x]=[max(0,min(255,q+modifier)) for q in colors[which]]+[(a>>(4*i)&15)*17]
 return out
def parse(b):
 assert b[:8]==b'IMGC00\0\0' and b[10] in (27,28,29)
 alpha=b[13]==8;w,h=struct.unpack_from('<HH',b,16);start=struct.unpack_from('<I',b,28)[0];s1,s2,ps=struct.unpack_from('<3I',b,52)
 t=raw_l5(b[start:start+s1]);pixels=raw_l5(b[start+s2:start+s2+ps]);prefix=t[:8] if t[:2]==b'\x53\x04' else b'';size=4 if prefix else 2;fmt='I' if prefix else 'H';ids=list(struct.unpack('<'+fmt*((len(t)-len(prefix))//size),t[len(prefix):]));null=(1<<(size*8))-1
 aw=(w+7)//8*8;ah=(h+7)//8*8;assert len(ids)==aw*ah//64;stride=64 if alpha else 32;assert len(pixels)%stride==0;canvas=np.zeros((ah,aw,4),dtype='uint8');cache={}
 for pos,i in enumerate(ids):
  if i==null:continue
  if i not in cache:cache[i]=tile_decode(pixels[i*stride:(i+1)*stride],alpha)
  x=pos%(aw//8)*8;y=pos//(aw//8)*8;canvas[y:y+8,x:x+8]=cache[i]
 return canvas,dict(w=w,h=h,alpha=alpha,prefix=prefix,ids=ids,null=null,pixels=pixels,stride=stride)
def encode_tile(tile,alpha):
 import etcpak
 out=bytearray()
 for block in range(4):
  source=np.zeros((4,4,4),dtype='uint8');a=0
  for k,i in enumerate(ORDER):
   x,y=xy(block*16+k);source[i%4,i//4]=tile[y,x];a|=int((int(tile[y,x,3])+8)//17)<<(4*i)
  if alpha:out.extend(a.to_bytes(8,'little'))
  color=etcpak.compress_etc1_rgb(source.tobytes(),4,4);assert len(color)==8;out.extend(color[::-1])
 return bytes(out)
def encode(b,new):
 old,m=parse(b);assert old.shape==new.shape
 pixels=bytearray(m['pixels']);ids=m['ids'][:];changed=0
 for pos in range(len(ids)):
  x=pos%(old.shape[1]//8)*8;y=pos//(old.shape[1]//8)*8
  if np.array_equal(old[y:y+8,x:x+8],new[y:y+8,x:x+8]):continue
  packed=encode_tile(new[y:y+8,x:x+8],m['alpha']);ids[pos]=len(pixels)//m['stride'];pixels.extend(packed);changed+=1
 size=4 if m['prefix'] else 2;assert max(ids,default=0)<1<<(size*8)
 table=pack_l5(m['prefix']+struct.pack('<'+('I' if size==4 else 'H')*len(ids),*ids));pic=pack_l5(bytes(pixels));pad=bytes((-len(table))%4);header=bytearray(b[:72]);struct.pack_into('<3I',header,52,len(table),len(table)+len(pad),len(pic));out=bytes(header)+table+pad+pic;out+=bytes((-len(out))%4)
 got,after=parse(out);assert after['pixels'][:len(m['pixels'])]==m['pixels']
 for pos in range(len(ids)):
  if ids[pos]==m['ids'][pos]:
   x=pos%(old.shape[1]//8)*8;y=pos//(old.shape[1]//8)*8;assert np.array_equal(got[y:y+8,x:x+8],old[y:y+8,x:x+8])
 return out,changed
if __name__=='__main__':
 from pathlib import Path
 r=Path(__file__).resolve().parent.parent
 for p in (r/'title-inspection').rglob('*.xi'):
  image,m=parse(p.read_bytes());Image.fromarray(image[:m['h'],:m['w']]).save(p.with_suffix('.png'));print(p)

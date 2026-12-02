"""Decode BCLIM for human review; does not modify any game texture."""
from pathlib import Path
import collections, hashlib, json, struct
import numpy as np
from PIL import Image,ImageDraw
import texture2ddecoder

def decode(b):
    t=b[-40:];assert t[:4]==b'CLIM' and t[20:24]==b'imag'
    w,h=struct.unpack_from('<HH',t,28);fmt,n=struct.unpack_from('<II',t,32)
    assert n==len(b)-40 and w and h
    pw=max(8,1<<(w-1).bit_length());ph=max(8,1<<(h-1).bit_length());raw=b[:n]
    if fmt in (10,11):
        im=Image.new('RGBA',(pw,ph));p=0
        for ty in range(0,ph,8):
            for tx in range(0,pw,8):
                for k in range(4):
                    alpha=None
                    if fmt==11:
                        bits=int.from_bytes(raw[p:p+8],'little');p+=8
                        alpha=bytes(((bits>>(4*(x*4+y)))&15)*17 for y in range(4) for x in range(4))
                    tile=Image.frombytes('RGBA',(4,4),texture2ddecoder.decode_etc1(raw[p:p+8][::-1],4,4),'raw','BGRA');p+=8
                    if alpha is not None:tile.putalpha(Image.frombytes('L',(4,4),alpha))
                    im.paste(tile,(tx+4*(k%2),ty+4*(k//2)))
        assert p==n
    else:
        y,x=np.indices((ph,pw));m=np.zeros_like(x)
        for k in range(3):m|=((x>>k)&1)<<(2*k);m|=((y>>k)&1)<<(2*k+1)
        idx=((y//8)*(pw//8)+x//8)*64+m
        if fmt==9:
            a=np.frombuffer(raw,np.uint8).reshape(-1,4)[idx];rgba=a[:,:,[3,2,1,0]]
        elif fmt==6:
            a=np.frombuffer(raw,np.uint8).reshape(-1,3)[idx];rgba=np.concatenate([a[:,:,[2,1,0]],np.full((ph,pw,1),255,np.uint8)],axis=2)
        elif fmt in (5,7,8):
            a=np.frombuffer(raw,'<u2')[idx].astype(np.uint32)
            if fmt==5:r=((a>>11)&31)*255//31;g=((a>>5)&63)*255//63;b1=(a&31)*255//31;al=np.full_like(a,255)
            elif fmt==7:r=((a>>11)&31)*255//31;g=((a>>6)&31)*255//31;b1=((a>>1)&31)*255//31;al=(a&1)*255
            else:r=((a>>12)&15)*17;g=((a>>8)&15)*17;b1=((a>>4)&15)*17;al=(a&15)*17
            rgba=np.stack([r,g,b1,al],axis=2).astype('uint8')
        elif fmt==3:
            a=np.frombuffer(raw,np.uint8).reshape(-1,2)[idx];rgba=np.stack([a[:,:,1]]*3+[a[:,:,0]],axis=2)
        elif fmt in (0,1,2,12,13):
            a=np.frombuffer(raw,np.uint8)
            if fmt in (12,13):a=np.stack([a&15,a>>4],axis=1).reshape(-1)*17
            a=a[idx]
            if fmt==2:l=(a>>4)*17;al=(a&15)*17
            elif fmt in (1,13):l=np.full_like(a,255);al=a
            else:l=a;al=np.full_like(a,255)
            rgba=np.stack([l,l,l,al],axis=2)
        else:raise ValueError('Unknown format '+str(fmt))
        im=Image.fromarray(rgba,'RGBA')
    return im.crop((0,0,w,h)),fmt

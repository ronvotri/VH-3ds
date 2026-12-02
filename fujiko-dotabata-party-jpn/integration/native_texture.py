"""PICA tiled texture I/O. ETC pixel layout follows Ohana3DS TextureCodec.
https://github.com/gdkchan/Ohana3DS-Rebirth/blob/master/Ohana3DS%20Rebirth/Ohana/TextureCodec.cs
Unchanged pixels/blocks are retained on write; no format or resource relocation.
"""
import struct,re
from PIL import Image
import texture2ddecoder,etcpak
def textures(b):
    for m in re.finditer(b'TXOB',b):
        p=m.start()-4
        if struct.unpack_from('<I',b,p)[0]!=0x20000011:continue
        n=p+12+struct.unpack_from('<i',b,p+12)[0]
        name=b[n:b.index(0,n)].decode();h,w=struct.unpack_from('<II',b,p+24)
        fmt=struct.unpack_from('<I',b,p+52)[0];size=struct.unpack_from('<I',b,p+68)[0]
        off=p+72+struct.unpack_from('<i',b,p+72)[0]
        yield dict(name=name,w=w,h=h,fmt=fmt,offset=off,size=size,header=p)
def morton(x,y):return sum(((x>>i)&1)<<(2*i)|((y>>i)&1)<<(2*i+1) for i in range(3))
def decode(data,w,h,fmt):
    im=Image.new('RGBA',(w,h));pixels=im.load()
    if fmt in (12,13):
        p=0
        for ty in range(0,h,8):
            for tx in range(0,w,8):
                for by,bx in [(0,0),(0,4),(4,0),(4,4)]:
                    alpha=int.from_bytes(data[p:p+8],'little') if fmt==13 else (1<<64)-1
                    if fmt==13:p+=8
                    raw=texture2ddecoder.decode_etc1(data[p:p+8][::-1],4,4);p+=8
                    for y in range(4):
                        for x in range(4):
                            q=(y*4+x)*4;blue,g,r,a=raw[q:q+4]
                            pixels[tx+bx+x,ty+by+y]=(r,g,blue,((alpha>>((x*4+y)*4))&15)*17)
        return im
    for y in range(h):
        for x in range(w):
            i=((y//8)*(w//8)+x//8)*64+morton(x,y)
            if fmt==0:a,blue,g,r=data[i*4:i*4+4]
            elif fmt==1:blue,g,r=data[i*3:i*3+3];a=255
            elif fmt in (2,3,4):
                v=struct.unpack_from('<H',data,i*2)[0]
                if fmt==4:r,g,blue,a=(v>>12)*17,((v>>8)&15)*17,((v>>4)&15)*17,(v&15)*17
                elif fmt==3:r,g,blue,a=(v>>11)*255//31,((v>>5)&63)*255//63,(v&31)*255//31,255
                else:r,g,blue,a=(v>>11)*255//31,((v>>6)&31)*255//31,((v>>1)&31)*255//31,(v&1)*255
            elif fmt in (5,6):a,l=data[i*2:i*2+2];r=g=blue=l
            elif fmt in (7,8):r=g=blue=data[i] if fmt==7 else 255;a=255 if fmt==7 else data[i]
            elif fmt==9:v=data[i];r=g=blue=(v>>4)*17;a=(v&15)*17
            elif fmt in (10,11):v=(data[i//2]>>(4*(i%2)))&15;r=g=blue=v*17 if fmt==10 else 255;a=255 if fmt==10 else v*17
            else:raise ValueError(fmt)
            pixels[x,y]=(r,g,blue,a)
    return im
def patch_pixels(data,old,new,fmt):
    assert old.size==new.size;w,h=old.size;out=bytearray(data);changed=0
    if fmt in (12,13):
        p=0
        for ty in range(0,h,8):
            for tx in range(0,w,8):
                for by,bx in [(0,0),(0,4),(4,0),(4,4)]:
                    box=(tx+bx,ty+by,tx+bx+4,ty+by+4);before=old.crop(box);after=new.crop(box)
                    if before.tobytes()!=after.tobytes():
                        if fmt==13:
                            al=sum(((after.getpixel((x,y))[3]+8)//17)<<((x*4+y)*4) for x in range(4) for y in range(4))
                            out[p:p+8]=al.to_bytes(8,'little')
                        color=etcpak.compress_etc1_rgb(after.tobytes(),4,4)
                        q=p+(8 if fmt==13 else 0);out[q:q+8]=color[::-1];changed+=1
                    p+=16 if fmt==13 else 8
        return bytes(out),changed
    for y in range(h):
        for x in range(w):
            if old.getpixel((x,y))==new.getpixel((x,y)):continue
            changed+=1;r,g,b,a=new.getpixel((x,y));i=((y//8)*(w//8)+x//8)*64+morton(x,y)
            if fmt==0:out[i*4:i*4+4]=bytes([a,b,g,r])
            elif fmt==1:out[i*3:i*3+3]=bytes([b,g,r])
            elif fmt in (2,3,4):
                if fmt==4:v=((r+8)//17<<12)|((g+8)//17<<8)|((b+8)//17<<4)|((a+8)//17)
                elif fmt==3:v=(round(r*31/255)<<11)|(round(g*63/255)<<5)|round(b*31/255)
                else:v=(round(r*31/255)<<11)|(round(g*31/255)<<6)|(round(b*31/255)<<1)|(a>=128)
                struct.pack_into('<H',out,i*2,v)
            elif fmt==9:out[i]=((r+8)//17<<4)|((a+8)//17)
            elif fmt in (10,11):
                v=((r if fmt==10 else a)+8)//17;shift=4*(i%2);out[i//2]=(out[i//2]&~(15<<shift))|(v<<shift)
            elif fmt in (7,8):out[i]=r if fmt==7 else a
            elif fmt in (5,6):out[i*2:i*2+2]=bytes([a,r])
            else:raise ValueError(fmt)
    return bytes(out),changed

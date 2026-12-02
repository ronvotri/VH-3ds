"""Read picture texture windows from CLYT material SRT and pic1 coordinates.

Layout interpretation checked against Gericom/EveryFileExplorer's original
pan1.cs, pic1.cs and mat1.cs readers/renderers (3DS/NintendoWare/LYT1).
"""
from pathlib import Path
import struct
from formats import darc,sections


def windows(archive,member,width,height):
    out=[]
    for name,b,_ in darc(archive):
        if not name.endswith('.bclyt'):continue
        parts=list(sections(b,b'CLYT'))
        textures=[];materials=[]
        for tag,pos,s in parts:
            if tag=='txl1':
                n=struct.unpack_from('<H',s,8)[0]
                for i in range(n):
                    off=12+struct.unpack_from('<I',s,12+4*i)[0]
                    textures.append(s[off:s.index(0,off)].decode('ascii'))
            elif tag=='mat1':
                n=struct.unpack_from('<H',s,8)[0]
                offsets=struct.unpack_from('<'+'I'*n,s,12)
                materials=[s[p:offsets[i+1]if i+1<n else len(s)]for i,p in enumerate(offsets)]
        for tag,pos,s in parts:
            if tag!='pic1':continue
            mi=struct.unpack_from('<H',s,92)[0];m=materials[mi]
            flags=struct.unpack_from('<I',m,48)[0]
            maps=flags&3;srts=(flags>>2)&3
            if maps!=1:continue
            ti=struct.unpack_from('<H',m,52)[0]
            if ti>=len(textures)or textures[ti]!=Path(member).name:continue
            assert s[94]==1
            uv=struct.unpack_from('<8f',s,96)
            tx,ty,angle,sx,sy=struct.unpack_from('<5f',m,52+4*maps)if srts else(0,0,0,1,1)
            assert abs(angle)<0.0001,'Rotated texture needs explicit mapping'
            xs=[(uv[i]-.5)*sx+tx+.5 for i in (0,2,4,6)]
            ys=[(uv[i]-.5)*sy+ty+.5 for i in (1,3,5,7)]
            rect=[round(min(xs)*width),round(min(ys)*height),round(max(xs)*width),round(max(ys)*height)]
            # A few authored banners intentionally bias a sample by one pixel.
            # Retain the authored coordinate; do not rewrite the material.
            assert -2<=rect[0]<rect[2]<=width+2 and -2<=rect[1]<rect[3]<=height+2,(member,rect)
            out.append(dict(layout=name,pane=s[12:28].split(b'\0')[0].decode('ascii'),rectangle=rect,
                            pane_size=list(struct.unpack_from('<2f',s,68)),material=mi))
    return out

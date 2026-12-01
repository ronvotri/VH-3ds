"""Add missing punctuation/symbol glyphs without changing any approved glyph."""
from pathlib import Path
import sys,json,struct
import numpy as np
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'))
from build_font_candidate import xpck_parts,xpck_rebuild,pack_l5,encode_xi,sha
from build_font_native_vi import raster
import build_font_native_vi as face
from PIL import ImageFont
from fontTools.ttLib import TTFont
from imgc_rgb5551 import decode_xi,raw_l5
from xf_audit import maps
OUT=R/'font-be-056';OUT.mkdir(exist_ok=True);reports=[]
for kind in ['base','update']:
 donor=(R/'font-be-v5'/kind/'fnt/ft_nrm.xf').read_bytes();dm=maps(donor);_,dp=xpck_parts(donor);da,_=decode_xi(next(p for _,p in dp if p[:4]==b'IMGC'))
 for name in ['ft_nrm','ft_sml']:
  b=(R/'font-be-v5'/kind/'fnt'/f'{name}.xf').read_bytes();before=maps(b);_,parts=xpck_parts(b);fi=next(i for i,(_,p) in enumerate(parts) if p[:6]==b'FNTC01');ii=next(i for i,(_,p) in enumerate(parts) if p[:4]==b'IMGC');fnt=parts[fi][1];xi=parts[ii][1];old,_=decode_xi(xi)
  tables=[];counts=[]
  for i in range(3):
   off,n=struct.unpack_from('<HH',fnt,28+i*4);tables.append(raw_l5(fnt[off*4:]));counts.append(n)
  metrics=list(struct.iter_unpack('<bbBB',tables[0]));cmap={cp:(f,p) for cp,f,p in struct.iter_unpack('<HHI',tables[1])};missing=[ord(c) for c in '—–Åβ♥♡' if ord(c) not in cmap];newh=old.shape[0]+24;atlas=np.ones((newh,old.shape[1]),dtype='uint16');atlas[:old.shape[0]]=old
  for index,cp in enumerate(missing):
   if cp in dm['maps']['large_unicode']:
    adv,c,gx,gy,dx,dy,w,h=dm['maps']['large_unicode'][cp];metric=(dx,dy,w,h);pixels=((da[gy:gy+h,gx:gx+w]>>[11,6,1][c])&31).copy()
   else:
    original_face=face.FONT
    if cp==ord('β'):
     fallback=R.parent/'Xenoblade3D-Switch-KiemTra-20261123/font-source/NotoSans-SemiBold.ttf';assert cp in TTFont(fallback).getBestCmap();face.FONT=ImageFont.truetype(str(fallback),56)
    else:assert cp in TTFont(face.TTF).getBestCmap()
    try:metric,pixels=raster(cp)
    finally:face.FONT=original_face
    adv=max(1,metric[0]+metric[2]+1)
   dx,dy,w,h=metric;assert 0<=dy and dy+h<=24;x=index*24;y=old.shape[0];roi=atlas[y:y+h,x:x+w];roi[:]=(roi&np.uint16(2047))|(pixels<<11)
   if metric not in metrics:metrics.append(metric)
   mi=metrics.index(metric);assert mi<1024;cmap[cp]=((adv<<10)|mi,(x<<4)|(y<<18))
  payloads=[b''.join(struct.pack('<bbBB',*m) for m in metrics),b''.join(struct.pack('<HHI',cp,*v) for cp,v in sorted(cmap.items())),tables[2]];rebuilt=bytearray(fnt[:40])
  for i,p in enumerate(payloads):
   rebuilt.extend(bytes((-len(rebuilt))%4));struct.pack_into('<HH',rebuilt,28+4*i,len(rebuilt)//4,[len(metrics),len(cmap),counts[2]][i]);rebuilt.extend(pack_l5(p))
  rebuilt.extend(bytes((-len(rebuilt))%4));out=xpck_rebuild(b,{fi:bytes(rebuilt),ii:encode_xi(xi,atlas,newh)});after=maps(out)
  assert all(after['maps'][k][cp]==g for k,d in before['maps'].items() for cp,g in d.items());assert np.array_equal(atlas[:old.shape[0]],old)
  p=OUT/kind/'fnt'/f'{name}.xf';p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(out);assert maps(p.read_bytes())==after;reports.append(dict(kind=kind,font=name,approved_sha256=sha(b),candidate_sha256=sha(out),added=missing,all_approved_maps_metrics_pixels_preserved=True))
(OUT/'REPORT.json').write_text(json.dumps(reports,indent=2),encoding='utf8');print('Approved glyphs preserved in all four fonts; missing symbols appended')

"""One complete Be Vietnam Pro face for Latin/Vietnamese, fixed 14px size and baseline.
Uses complete font glyphs rather than drawing detached accent shapes.
Only overshooting uppercase accent space is fitted into the native 16px line.
"""
from pathlib import Path
import struct,json,math,unicodedata as ud
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from build_font_candidate import xpck_parts,xpck_rebuild,pack_l5,encode_xi,sha,preview
from imgc_rgb5551 import decode_xi,raw_l5
from xf_audit import maps,required_vietnamese
R=Path(__file__).resolve().parent.parent
TTF=R/'font-source/BeVietnamPro-SemiBold.ttf'
FONT=ImageFont.truetype(str(TTF),56)
def raster(cp):
 ch=chr(cp);im=Image.new('L',(96,160));ImageDraw.Draw(im).text((8,83),ch,font=FONT,anchor='ls',fill=255)
 top=32+51+FONT.getbbox(ch,anchor='ls')[1]
 base=ud.normalize('NFD',ch)[0];base_top=32+51+FONT.getbbox(base,anchor='ls')[1]
 # Source logical baseline is 12.75px. ASCII and accented bodies use identical placement.
 out=im.crop((0,32,96,96))
 if top<32:
  boundary=max(36,base_top);height=boundary-32
  fitted=im.crop((0,top,96,boundary)).resize((96,height),Image.Resampling.LANCZOS)
  out.paste(fitted,(0,0))
 mask=out.resize((24,16),Image.Resampling.LANCZOS)
 a=(np.asarray(mask).astype('uint16')*31+127)//255;a[a<3]=0
 ys,xs=np.where(a>0)
 if not len(xs):return (0,0,0,0),np.zeros((0,0),dtype='uint16')
 left=int(xs.min());right=int(xs.max())+1;upper=int(ys.min());bottom=int(ys.max())+1
 return (left-2,upper,right-left,bottom-upper),a[upper:bottom,left:right]
def build(b):
 original=maps(b);_,parts=xpck_parts(b);fi=next(i for i,(_,p) in enumerate(parts) if p[:6]==b'FNTC01');ii=next(i for i,(_,p) in enumerate(parts) if p[:4]==b'IMGC')
 fnt=parts[fi][1];xi=parts[ii][1];old,_=decode_xi(xi);tables=[];counts=[]
 for i in range(3):
  off,n=struct.unpack_from('<HH',fnt,28+4*i);tables.append(raw_l5(fnt[off*4:]));counts.append(n)
 metrics=list(struct.iter_unpack('<bbBB',tables[0]));cmap={a:(b,c) for a,b,c in struct.iter_unpack('<HHI',tables[1])}
 cps=sorted(required_vietnamese()|set(range(33,127)));cols=old.shape[1]//24;rows=(len(cps)+cols*3-1)//(cols*3);height=(old.shape[0]+rows*18+7)//8*8
 atlas=np.ones((height,old.shape[1]),dtype='uint16');atlas[:old.shape[0]]=old;records=[]
 for index,cp in enumerate(cps):
  metric,pixels=raster(cp);dx,dy,w,h=metric;assert 0<=dy and dy+h<=16
  channel=index//cols%3;x=index%cols*24;y=old.shape[0]+index//(cols*3)*18
  shift=[11,6,1][channel];roi=atlas[y:y+h,x:x+w];roi[:]=(roi&np.uint16(65535^(31<<shift)))|(pixels<<shift)
  if metric not in metrics:metrics.append(metric)
  mi=metrics.index(metric);adv=max(1,round(FONT.getlength(chr(cp))/4));assert mi<1024 and adv<64
  cmap[cp]=((adv<<10)|mi,channel|(x<<4)|(y<<18));records.append(dict(char=chr(cp),metric=metric,advance=adv))
 payloads=[b''.join(struct.pack('<bbBB',*m) for m in metrics),b''.join(struct.pack('<HHI',cp,*v) for cp,v in sorted(cmap.items())),tables[2]];new=bytearray(fnt[:40])
 for i,p in enumerate(payloads):
  new.extend(bytes((-len(new))%4));struct.pack_into('<HH',new,28+i*4,len(new)//4,[len(metrics),len(cmap),counts[2]][i]);new.extend(pack_l5(p))
 new.extend(bytes((-len(new))%4));out=xpck_rebuild(b,{fi:bytes(new),ii:encode_xi(xi,atlas,height)});after=maps(out)
 assert after['maps']['small_unicode']==original['maps']['small_unicode'];assert all(after['maps']['large_unicode'][cp]==g for cp,g in original['maps']['large_unicode'].items() if cp not in cps)
 assert np.array_equal(atlas[:old.shape[0]],old)
 return out,atlas,after,dict(source_sha256=sha(b),candidate_sha256=sha(out),face='Be Vietnam Pro SemiBold',ttf_sha256=sha(TTF.read_bytes()),size_px=14,baseline_px=12.75,all_replaced_glyphs_within_line=True,manual_accents=False,glyphs=records,runtime_verified=False)
if __name__=='__main__':
 outdir=R/'font-be-v5';outdir.mkdir(exist_ok=True);reports=[]
 for kind in ['base','update']:
  for name in ['ft_nrm','ft_sml']:
   b=(R/'private-original'/kind/'extracted/fnt'/f'{name}.xf').read_bytes();out,atlas,model,report=build(b);dest=outdir/kind/'fnt'/f'{name}.xf';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(out);assert maps(dest.read_bytes())==model
   preview(atlas,model,outdir/f'{kind}_{name}_PREVIEW.png');report.update(source_kind=kind,font=name);reports.append(report)
 (outdir/'REPORT.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf8');print('Four complete Latin/Vietnamese fonts; all glyphs within 16px line')

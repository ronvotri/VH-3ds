"""Guarded FNTC01/XPCK glyph candidate. Independent implementation.
Raster source: user-local Noto Sans SemiBold under SIL Open Font License.
Writes experimental candidates only; does not claim renderer compatibility.
"""
from pathlib import Path
import struct,sys,json,hashlib,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from xf_audit import maps,read_container,required_vietnamese
from imgc_rgb5551 import decode_xi,raw_l5

def sha(b):return hashlib.sha256(b).hexdigest()
def align(n):return (n+3)//4*4
def pack_l5(b):
 out=bytearray(struct.pack('<I',(len(b)<<3)|1))
 for start in range(0,len(b),8):out.append(0);out.extend(b[start:start+8])
 assert raw_l5(bytes(out))==b
 return bytes(out)
def xpck_parts(b):
 assert b[:4]==b'XPCK';fc,fi,ns,ds,fis,nss,dss=struct.unpack_from('<6HI',b,4);n=fc&4095;fi*=4;ds*=4
 out=[]
 for i in range(n):
  p=fi+i*12;_,_,lo,size,hi,shi=struct.unpack_from('<IHHHBB',b,p);start=ds+(lo|(hi<<16))*4;size|=shi<<16;assert ds<=start<=start+size<=len(b);out.append((p,b[start:start+size]))
 return ds,out
def xpck_rebuild(b,replacements):
 ds,parts=xpck_parts(b);out=bytearray(b[:ds]);start=len(out)
 for i,(p,old) in enumerate(parts):
  chunk=replacements.get(i,old);out.extend(bytes((-len(out))%4));offset=(len(out)-start)//4;size=len(chunk);assert offset<1<<24 and size<1<<24
  struct.pack_into('<HHBB',out,p+6,offset&65535,size&65535,offset>>16,size>>16);out.extend(chunk)
 out.extend(bytes((-len(out))%4));struct.pack_into('<I',out,16,(len(out)-ds)//4)
 _,after=xpck_parts(out);assert all(chunk==replacements.get(i,parts[i][1]) for i,(_,chunk) in enumerate(after));return bytes(out)
def encode_xi(source,canvas,height):
 header=bytearray(source[:72]);width=canvas.shape[1];assert canvas.dtype==np.uint16 and canvas.shape[0]%8==0 and width%8==0
 # Keep original table prefix/version; only the complete tile map changes length.
 _,meta=decode_xi(source);prefix=bytes.fromhex(meta['prefix']);assert prefix[:2]==b'\x53\x04'
 tiles=[];ids=[];lookup={}
 for ty in range(0,canvas.shape[0],8):
  for tx in range(0,width,8):
   tile=[]
   for k in range(64):
    x=((k>>1)&1)|((k>>2)&2)|((k>>3)&4);y=(k&1)|((k>>1)&2)|((k>>2)&4);tile.append(int(canvas[ty+y,tx+x]))
   data=struct.pack('<64H',*tile)
   if data not in lookup:lookup[data]=len(tiles);tiles.append(data)
   ids.append(lookup[data])
 table=pack_l5(prefix+struct.pack('<'+'I'*len(ids),*ids));pixels=pack_l5(b''.join(tiles));pad=bytes((-len(table))%4)
 struct.pack_into('<HH',header,16,width,height);struct.pack_into('<3I',header,52,len(table),len(table)+len(pad),len(pixels));out=bytes(header)+table+pad+pixels;out+=bytes((-len(out))%4)
 got,m=decode_xi(out);assert m['w']==width and m['h']==height and np.array_equal(got,canvas);return out

def build(b,ttf):
 original=maps(b);assert original['format']=='FNTC01' and original['archive']=='XPCK';_,parts=xpck_parts(b);font_i=next(i for i,(_,x) in enumerate(parts) if x[:6]==b'FNTC01');image_i=next(i for i,(_,x) in enumerate(parts) if x[:4]==b'IMGC')
 fnt=parts[font_i][1];xi=parts[image_i][1];v,meta=decode_xi(xi);old_canvas=v.copy();primary=original['maps']['large_unicode'];missing=sorted(required_vietnamese()-set(primary));assert all(cp<65536 for cp in missing)
 widths=[];tables=[]
 for i,width in enumerate([4,8,8]):
  off,count=struct.unpack_from('<HH',fnt,28+4*i);off*=4;tables.append(raw_l5(fnt[off:]));widths.append((off,count));assert len(tables[-1])==count*width
 metrics=list(struct.iter_unpack('<bbBB',tables[0]));cmap={a:(b,c) for a,b,c in struct.iter_unpack('<HHI',tables[1])};secondary=tables[2]
 a=primary[ord('A')];baseline=a[5]+a[7];native_height=struct.unpack_from('<H',fnt,12)[0];font_size=native_height
 while ImageFont.truetype(str(ttf),font_size*4).getbbox('A',anchor='ls')[3]-ImageFont.truetype(str(ttf),font_size*4).getbbox('A',anchor='ls')[1]>a[7]*4:font_size-=1
 start_y=v.shape[0]+2;newheight=start_y+native_height+2;newrows=(newheight+7)//8*8;canvas=np.ones((newrows,v.shape[1]),dtype=np.uint16);canvas[:v.shape[0],:]=v
 slots_per_channel=v.shape[1]//(native_height+2);assert len(missing)<=3*slots_per_channel;new_metrics=[]
 for index,cp in enumerate(missing):
  size=font_size
  while True:
   font=ImageFont.truetype(str(ttf),size*4);x0,y0,x1,y1=font.getbbox(chr(cp),anchor='ls');dx=math.floor(x0/4);dy=baseline+math.floor(y0/4);w=math.ceil(x1/4)-dx;h=math.ceil(y1/4)-math.floor(y0/4)
   if w<=native_height and h<=native_height and dy>=0 and dy+h<=native_height:break
   size-=1;assert size>=8,(chr(cp),'cannot fit')
  mask=Image.new('L',(w*4,h*4));d=ImageDraw.Draw(mask);d.text((-dx*4,-math.floor(y0/4)*4),chr(cp),font=font,anchor='ls',fill=255);mask=mask.resize((w,h),Image.Resampling.LANCZOS);assert mask.getbbox()
  values=((np.asarray(mask).astype(np.uint16)*31+127)//255);channel=index//slots_per_channel;x=(index%slots_per_channel)*(native_height+2)+1;y=start_y;shift=[11,6,1][channel]
  roi=canvas[y:y+h,x:x+w];assert not np.any((roi>>shift)&31);roi[:]=(roi&np.uint16(65535^(31<<shift)))|(values<<shift)
  metric=(dx,dy,w,h)
  if metric not in metrics:metrics.append(metric)
  metric_index=metrics.index(metric);advance=max(1,round(font.getlength(chr(cp))/4));assert metric_index<1024 and advance<64
  cmap[cp]=((advance<<10)|metric_index,channel|(x<<4)|(y<<18));new_metrics.append({'codepoint':cp,'char':chr(cp),'advance':advance,'metric':metric,'raster_size':size,'channel':channel,'x':x,'y':y})
 assert np.array_equal(canvas[:old_canvas.shape[0]],old_canvas)
 payloads=[b''.join(struct.pack('<bbBB',*x) for x in metrics),b''.join(struct.pack('<HHI',cp,*fields) for cp,fields in sorted(cmap.items())),secondary];counts=[len(metrics),len(cmap),widths[2][1]];rebuilt=bytearray(fnt[:40])
 for i,payload in enumerate(payloads):
  rebuilt.extend(bytes((-len(rebuilt))%4));assert len(rebuilt)//4<65536;struct.pack_into('<HH',rebuilt,28+4*i,len(rebuilt)//4,counts[i]);rebuilt.extend(pack_l5(payload))
 rebuilt.extend(bytes((-len(rebuilt))%4));image=encode_xi(xi,canvas,newheight);out=xpck_rebuild(b,{font_i:bytes(rebuilt),image_i:image});after=maps(out)
 assert required_vietnamese()<=set(after['maps']['large_unicode'])
 for name,glyphs in original['maps'].items():assert all(after['maps'][name][cp]==g for cp,g in glyphs.items())
 assert after['maps']['small_unicode']==original['maps']['small_unicode']
 return out,{'source_sha256':sha(b),'candidate_sha256':sha(out),'added_primary_codepoints':missing,'all_original_maps_and_metrics_preserved':True,'all_original_atlas_pixels_preserved':True,'secondary_ruby_mapping_preserved':True,'native_line_height':native_height,'new_glyphs':new_metrics,'renderer_verified':False},canvas,after

def preview(canvas,model,path):
 text=['Việt hóa bởi Votri Valley','Ắ Ằ Ẳ Ẵ Ặ Ấ Ầ Ẩ Ẫ Ậ','ấ ầ ẩ ẫ ậ ễ ệ ỗ ộ ỡ ợ ự ỵ'];im=Image.new('RGB',(520,100),'#343434')
 for line,s in enumerate(text):
  x=8;y=5+line*29
  for ch in s:
   if ord(ch) not in model['maps']['large_unicode']:x+=8;continue
   adv,c,gx,gy,dx,dy,w,h=model['maps']['large_unicode'][ord(ch)];shift=[11,6,1][c];mask=Image.fromarray((((canvas[gy:gy+h,gx:gx+w]>>shift)&31)*255//31).astype('uint8'))
   if w and h:im.paste((255,255,255),(x+dx,y+dy,x+dx+w,y+dy+h),mask)
   x+=adv
 im.resize((1040,200),Image.Resampling.NEAREST).save(path)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(description=__doc__)
 for name in ['base','update','ttf','output']:p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();ttf=a.ttf;dest=a.output;dest.mkdir(exist_ok=False);reports=[]
 for kind,source_root in [('base',a.base),('update',a.update)]:
  for name in ['ft_nrm','ft_sml']:
   source=source_root/'fnt'/f'{name}.xf';out,report,canvas,model=build(source.read_bytes(),ttf);target=dest/kind/'fnt'/source.name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(out);assert maps(target.read_bytes())==model;preview(canvas,model,dest/f'{kind}_{name}_PREVIEW.png');report.update(source_kind=kind,font=source.name);reports.append(report);print(kind,name,'added',len(report['added_primary_codepoints']),flush=True)
 (dest/'REPORT.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf8')

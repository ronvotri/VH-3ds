"""Extend each game-local CFNT, preserving all Japanese/icon glyph indices.

Raster font input must be an explicitly supplied, appropriately licensed TTF.
Original proprietary fonts are never bundled with this source tool.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import unicodedata

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from native_repack import align, patch_darc


def read_font(b, sections):
    parts = list(sections(b,b'CFNT'))
    cmap, metrics = {}, {}
    for tag,pos,s in parts:
        if tag == 'CWDH':
            lo,hi,nxt = struct.unpack_from('<HHI',s,8)
            for i in range(lo,hi+1):
                metrics[i] = struct.unpack_from('<bBB',s,16+3*(i-lo))
        elif tag == 'CMAP':
            lo,hi,method = struct.unpack_from('<HHH',s,8)
            if method == 0:
                pairs = [(c,struct.unpack_from('<H',s,20)[0]+c-lo) for c in range(lo,hi+1)]
            elif method == 1:
                pairs = [(c,struct.unpack_from('<H',s,20+2*(c-lo))[0]) for c in range(lo,hi+1)]
            else:
                assert method == 2
                pairs = [struct.unpack_from('<HH',s,22+i*4) for i in range(struct.unpack_from('<H',s,20)[0])]
            for c,i in pairs:
                if i != 65535:
                    assert c not in cmap or cmap[c] == i
                    cmap[c] = i
    assert set(metrics) == set(range(max(metrics)+1))
    tglp = next(s for tag,p,s in parts if tag=='TGLP')
    cw,ch,baseline,mw,sheet_bytes,n,fmt,cols,rows,w,h,offset = struct.unpack_from('<4BI6HI',tglp,8)
    assert fmt == 11 and sheet_bytes == w*h//2
    y,x = np.indices((h,w))
    tiled = ((y//8)*(w//8)+x//8)*64
    for k in range(3):
        tiled |= ((x>>k)&1)<<(2*k)
        tiled |= ((y>>k)&1)<<(2*k+1)
    sheets=[]
    for i in range(n):
        raw=np.frombuffer(b[offset+i*sheet_bytes:offset+(i+1)*sheet_bytes],np.uint8)
        pixels=((raw[tiled//2] >> (4*(tiled%2))) & 15)*17
        sheets.append(Image.fromarray(pixels.astype('uint8'),'L'))
    capacity=cols*rows
    cells={}
    for i in metrics:
        slot=i%capacity
        px=(slot%cols)*(cw+1)+1
        py=(slot//cols)*(ch+1)+1
        cells[i]=sheets[i//capacity].crop((px,py,px+cw,py+ch))
    return dict(parts=parts,cmap=cmap,metrics=metrics,cells=cells,cw=cw,ch=ch,
                baseline=baseline,mw=mw,sheet_bytes=sheet_bytes,n=n,fmt=fmt,
                cols=cols,rows=rows,w=w,h=h,tiled=tiled,capacity=capacity)


def extend_font(b, ttf, wanted, sections, preview, label):
    f=read_font(b,sections)
    supported=TTFont(ttf).getBestCmap()
    cmap=dict(f['cmap']);metrics=dict(f['metrics']);cells=dict(f['cells'])
    vi='àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ'
    required={ord(c)for c in vi+vi.upper()}
    latin={c for c in wanted|required|set(range(32,127)) if c in supported and c<0x3000}
    missing=sorted(c for c in wanted if c not in cmap and c not in latin)
    # Minifont is used for tiny original annotations. Preserve its existing
    # ASCII pixels/metrics; the main and bold fonts use one consistent Latin
    # face for both plain letters and Vietnamese precomposed letters.
    redraw=latin if f['ch']>10 else latin-set(cmap)
    for cp in sorted(latin-set(cmap)):
        cmap[cp]=len(metrics)
        metrics[cmap[cp]]=(0,0,1)
    nominal=24 if f['ch']>10 else 6
    font=ImageFont.truetype(str(ttf),nominal)
    top=min(font.getbbox(chr(c),anchor='ls')[1] for c in redraw)
    bottom=max(font.getbbox(chr(c),anchor='ls')[3] for c in redraw)
    baseline=min(f['baseline'],f['ch']-bottom)
    # Choose a single size and baseline for the whole alphabet, never shrink
    # only accented letters. This prevents "ạ/ọ smaller than a/o" artifacts.
    while baseline+top<0:
        nominal-=1
        font=ImageFont.truetype(str(ttf),nominal)
        top=min(font.getbbox(chr(c),anchor='ls')[1] for c in redraw)
        bottom=max(font.getbbox(chr(c),anchor='ls')[3] for c in redraw)
        baseline=min(f['baseline'],f['ch']-bottom)
    for cp in sorted(redraw):
        ch=chr(cp); bb=font.getbbox(ch,anchor='ls')
        left=max(0,-bb[0])
        assert bb[2]+left<=f['cw'] and baseline+bb[3]<=f['ch'] and baseline+bb[1]>=0,hex(cp)
        cell=Image.new('L',(f['cw'],f['ch']))
        ImageDraw.Draw(cell).text((left,baseline),ch,font=font,anchor='ls',fill=255)
        bbox=cell.getbbox()
        advance=max(1,min(f['cw'],round(font.getlength(ch))))
        # Width determines sampled texture width; the glyph is stored from
        # cell origin, so include its raster bearing exactly once.
        metrics[cmap[cp]]=(0,bbox[2] if bbox else 0,advance)
        cells[cmap[cp]]=cell
    n=math.ceil(len(metrics)/f['capacity'])
    sheets=[Image.new('L',(f['w'],f['h'])) for _ in range(n)]
    for i,cell in cells.items():
        slot=i%f['capacity'];x=(slot%f['cols'])*(f['cw']+1)+1;y=(slot//f['cols'])*(f['ch']+1)+1
        sheets[i//f['capacity']].paste(cell,(x,y))
    payload=bytearray()
    index=f['tiled'].ravel()
    for im in sheets:
        linear=np.empty(f['w']*f['h'],dtype=np.uint8)
        linear[index]=((np.asarray(im,dtype=np.uint16).ravel()+8)//17).astype(np.uint8)
        packed=linear[0::2] | (linear[1::2]<<4)
        payload.extend(packed.tobytes())
    image_pos=128
    tglp=bytearray(b'TGLP'+bytes(image_pos-52-4)+payload)
    struct.pack_into('<I4BI6HI',tglp,4,len(tglp),f['cw'],f['ch'],f['baseline'],f['mw'],
                     f['sheet_bytes'],n,f['fmt'],f['cols'],f['rows'],f['w'],f['h'],image_pos)
    cwdh_pos=52+len(tglp)
    cwdh=bytearray(b'CWDH'+bytes(12)+b''.join(struct.pack('<bBB',*metrics[i])for i in range(len(metrics))))
    cwdh.extend(bytes(align(len(cwdh))-len(cwdh)))
    struct.pack_into('<IHHI',cwdh,4,len(cwdh),0,len(metrics)-1,0)
    cmap_pos=cwdh_pos+len(cwdh)
    mapping=bytearray(b'CMAP'+bytes(16)+struct.pack('<H',len(cmap))+
                      b''.join(struct.pack('<HH',c,i)for c,i in sorted(cmap.items())))
    mapping.extend(bytes(align(len(mapping))-len(mapping)))
    struct.pack_into('<IHHHHI',mapping,4,len(mapping),min(cmap),max(cmap),2,0,0)
    finf=bytearray(b[20:52])
    struct.pack_into('<III',finf,16,60,cwdh_pos+8,cmap_pos+8)
    result=bytearray(b[:20]+finf+tglp+cwdh+mapping)
    struct.pack_into('<I',result,12,len(result))
    struct.pack_into('<H',result,16,4)
    check=read_font(bytes(result),sections)
    assert check['cmap']==cmap and check['metrics']==metrics
    unchanged=0
    for cp,i in f['cmap'].items():
        assert check['cmap'][cp]==i
        if cp not in redraw:
            assert check['cells'][i].tobytes()==f['cells'][i].tobytes(),hex(cp)
            assert metrics[i]==f['metrics'][i]
            unchanged+=1
    assert required<=set(check['cmap'])
    lines=['Việt hóa bởi Votri Valley','Đôrêmon, Nôbita, Xuka, Chaien, Xêkô',
           'Bạn đã hoàn thành một vòng! Chúc mừng!',
           'Ắ Ằ Ẳ Ẵ Ặ Ấ Ầ Ẩ Ẫ Ậ Ớ Ờ Ở Ỡ Ợ Ứ Ừ Ử Ữ Ự',
           'ắ ằ ẳ ẵ ặ ấ ầ ẩ ẫ ậ ớ ờ ở ỡ ợ ứ ừ ử ữ ự',
           'あ ア １ Ａ ★ ♥ →']
    canvas=Image.new('RGB',(950,len(lines)*(f['ch']+8)+12),'#26313d')
    for row,line in enumerate(lines):
        x=8
        for c in line:
            if ord(c)not in cmap:continue
            i=cmap[ord(c)];cell=check['cells'][i]
            canvas.paste('white',(x,8+row*(f['ch']+8)),cell)
            x+=metrics[i][2]
    canvas.save(preview/(label+'-native.png'))
    canvas.resize((1900,canvas.height*2),Image.Resampling.NEAREST).save(preview/(label+'-2x.png'))
    return bytes(result),dict(original_glyphs=len(f['metrics']),glyphs=len(metrics),
        vietnamese_covered=len(required),preserved_original_mappings=len(f['cmap']),
        original_non_latin_pixels_and_metrics_preserved=unchanged,ttf_pixels=nominal,
        raster_baseline=baseline,original_texture_baseline=f['baseline'],
        missing_corpus_characters=[hex(c)for c in missing],sha256=hashlib.sha256(result).hexdigest(),
        input_sha256=hashlib.sha256(b).hexdigest(),bytes=len(result),sheets=n,
        nfc_input_required=True,runtime_verified=False)


def main():
    ap=argparse.ArgumentParser()
    for key in ('project','candidate','ttf','license'):
        ap.add_argument('--'+key,type=Path,required=True)
    a=ap.parse_args()
    from formats import darc,sections
    wanted=set()
    for name in ('MAIN_WITH_METADATA.jsonl','MANUAL_WITH_METADATA.jsonl'):
        for l in (a.candidate/name).read_text(encoding='utf8').splitlines():
            r=json.loads(l)
            wanted.update(ord(c)for c in r['restored'] if ord(c)>=32 and not 0x1000<=ord(c)<0x2000)
    wanted.update(map(ord,'Việt hóa bởi Votri Valley'))
    out=a.candidate/'luma/titles/0004000000144700/romfs/data/font'
    out.mkdir(parents=True,exist_ok=True)
    preview=a.candidate/'font-preview';preview.mkdir(exist_ok=True)
    report={}
    for p in sorted((a.project/'local-original/romfs/data/font').glob('*.nwlyt')):
        original=p.read_bytes();assert patch_darc(original,{},darc)==original
        replacement={}
        for member,b,_ in darc(original):
            if b[:4]==b'CFNT':
                replacement[member],report[member]=extend_font(b,a.ttf,wanted,sections,preview,p.stem)
        result=patch_darc(original,replacement,darc)
        (out/p.name).write_bytes(result)
    (a.candidate/'FONT_QA.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    (a.candidate/'OFL-NotoSans.txt').write_bytes(a.license.read_bytes())
    print(json.dumps(report,ensure_ascii=False))


if __name__=='__main__':main()

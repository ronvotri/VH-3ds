"""Game-native image editing with per-resource provenance and readback.

All edits are applied to an isolated candidate. Original source images and
native assets remain read-only. This is not an AI repaint of illustration.
"""
import collections
import hashlib
import json
from pathlib import Path
import struct

import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter

from formats import darc
from native_repack import patch_darc
from native_texture import decode as decode_native,patch_pixels
from texture_codec import decode

NATIVE={0:7,1:8,2:9,3:5,5:3,6:1,7:2,8:4,9:0,10:12,11:13,12:10,13:11}


def sha(b):return hashlib.sha256(b).hexdigest()
def jl(p):return [json.loads(l)for l in p.read_text(encoding='utf8').splitlines()if l.strip()]
def jsonout(p,value):p.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf8'))


def encode_bclim(original,new):
    w,h=struct.unpack_from('<HH',original,len(original)-12)
    fmt,n=struct.unpack_from('<II',original,len(original)-8)
    assert new.size==(w,h)and n==len(original)-40
    pw=max(8,1<<(w-1).bit_length());ph=max(8,1<<(h-1).bit_length())
    raw=original[:n];native=NATIVE[fmt]
    old=decode_native(raw,pw,ph,native)
    desired=old.copy();desired.paste(new,(0,0))
    encoded,changed=patch_pixels(raw,old,desired,native)
    assert len(encoded)==n
    result=encoded+original[-40:]
    back,actual=decode(result)
    assert back.size==new.size and actual==fmt
    if native in (12,13):
        blocksize=16 if native==13 else 8
        assert len(encoded)%blocksize==0
        changed_blocks=sum(raw[i:i+blocksize]!=encoded[i:i+blocksize]for i in range(0,n,blocksize))
        if native==13:
            assert np.array_equal(np.asarray(back)[:,:,3],((np.asarray(new)[:,:,3].astype('uint16')+8)//17*17).astype('uint8'))
    else:changed_blocks=0
    return result,back,dict(format=fmt,changed_units=changed,changed_compressed_blocks=changed_blocks,
                           dimensions_format_footer_unchanged=True)


def wrap_words(text,font,width):
    lines=[]
    for para in text.split('\n'):
        current=''
        for word in para.split():
            if font.getlength(word)>width:return None
            if current and font.getlength(current+' '+word)>width:
                lines.append(current);current=word
            else:current=(current+' '+word).strip()
        lines.append(current)
    return lines


def text_image(text,size,fontpath,fill='white',stroke='#172944',maxlines=None,minimum=8):
    w,h=size;maxlines=maxlines or (3 if h>=60 else 2 if h>=30 else 1)
    for px in range(min(42,h-2),minimum-1,-1):
        font=ImageFont.truetype(str(fontpath),px)
        lines=wrap_words(text,font,w-6)
        if lines is None or len(lines)>maxlines:continue
        boxes=[font.getbbox(line,anchor='ls',stroke_width=1)for line in lines]
        total=sum(b[3]-b[1]for b in boxes)+len(lines)-1
        if max(b[2]-b[0]for b in boxes)>w-4 or total>h-2:continue
        image=Image.new('RGBA',size)
        draw=ImageDraw.Draw(image);y=(h-total)/2
        # Position using measured ink bounds. PIL's default multiline spacing
        # includes unused ascender padding, wasting scarce button height.
        for line,box in zip(lines,boxes):
            x=(w-(box[2]-box[0]))/2-box[0]
            draw.text((x,y-box[1]),line,font=font,anchor='ls',fill=fill,
                      stroke_width=1,stroke_fill=stroke)
            y+=box[3]-box[1]+1
        return image,dict(font_pixels=px,lines=lines)
    raise ValueError('Readable text does not fit '+str(size)+': '+text)


class Candidate:
    def __init__(self,project,candidate):
        self.project=Path(project);self.out=Path(candidate)
        source=self.project/'ban_giao/Fujiko-DotabataParty-JPN-BoTaiLieu-VietHoa-20261130/DICH_ANH/IMAGE_REVIEW.jsonl'
        self.sources={r['id']:r for r in jl(source)}
        translations=self.project/'integration/handoff-CP024/KET_QUA_ANH/CONSOLIDATED_IMAGE.jsonl'
        self.translations={r['id']:r for r in jl(translations)}
        self.containers=collections.defaultdict(dict);self.model_files={};self.manual={};self.qa=[]
        self.font=Path(__file__).resolve().parent/'assets/font/NotoSans-SemiBold.ttf'

    def source(self,ident):
        row=self.sources[ident];ref=row['references'][0]
        png=Image.open(self.project/'hinh_anh'/row['png']).convert('RGBA')
        if ident.startswith('FFF-IMG-'):
            b=(self.project/'local-original/unpacked'/ref['container'].lstrip('/')/ref['member']).read_bytes()
            decoded,_=decode(b);assert png.tobytes()==decoded.tobytes(),ident
        elif ident.startswith('FFF-MANUAL-'):
            b=(self.project/'local-original/manual-decoded'/ref['file']).read_bytes()
            decoded,_=decode(b);assert png.tobytes()==decoded.tobytes(),ident
        else:b=None
        return png,b

    def put(self,ident,new,method,details=None):
        old,original=self.source(ident);assert old.size==new.size
        row=self.sources[ident];record=dict(id=ident,method=method,vi=self.translations[ident]['vi'],
            original_png_sha256=sha(old.tobytes()),edited_png_sha256=sha(new.tobytes()),
            size=list(new.size),runtime_verified=False,**(details or {}))
        if original is not None:
            result,back,stats=encode_bclim(original,new);record.update(stats)
            for ref in row['references']:
                if ident.startswith('FFF-MANUAL-'):
                    check=(self.project/'local-original/manual-decoded'/ref['file']).read_bytes()
                    assert check==original
                    assert ref['file']not in self.manual
                    self.manual[ref['file']]=result
                else:
                    check=(self.project/'local-original/unpacked'/ref['container'].lstrip('/')/ref['member']).read_bytes()
                    assert check==original
                    assert ref['member']not in self.containers[ref['container']]
                    self.containers[ref['container']][ref['member']]=result
            record['source_sha256']=sha(original);record['result_sha256']=sha(result)
        else:
            back=None;edits=0
            for ref in row['references']:
                p=ref['file'];original_file=(self.project/'local-original/romfs'/p).read_bytes()
                assert ref['width']==new.width and ref['height']==new.height
                fmt=ref['native_format'];offset=ref['data_offset']
                bytes_per_pixel={0:4,1:3,2:2,3:2,4:2,5:2,7:1,8:1,9:1,10:.5,11:.5,12:.5,13:1}[fmt]
                # TXOB PixelBasedTexture.NrLevels, independently documented by
                # EveryFileExplorer's TXOB.cs. Do not infer levels from size.
                levels=struct.unpack_from('<I',original_file,ref['object_offset']+40)[0]
                assert 1<=levels<=12
                sizes=[(new.width>>level,new.height>>level)for level in range(levels)]
                assert all(w>=8 and h>=8 for w,h in sizes)
                assert sum(int(w*h*bytes_per_pixel)for w,h in sizes)==ref['bytes']
                if p not in self.model_files:
                    prior=self.out/'luma/titles/0004000000144700/romfs'/p
                    self.model_files[p]=bytearray(prior.read_bytes()if prior.exists()else original_file)
                mip_offset=offset;level0=None
                difference=np.any(np.asarray(old)!=np.asarray(new),axis=2)
                difference=Image.fromarray(difference.astype('uint8')*255)
                for level,(w,h)in enumerate(sizes):
                    n=int(w*h*bytes_per_pixel);raw=original_file[mip_offset:mip_offset+n]
                    decoded=decode_native(raw,w,h,fmt)
                    if level==0:
                        assert decoded.tobytes()==old.tobytes();desired=new
                    else:
                        # Retain authored lower-mip artwork outside the caption
                        # footprint; never replace a whole atlas mip from a new
                        # resample, which would unnecessarily repaint its art.
                        desired=decoded.copy()
                        mask=difference.resize((w,h),Image.Resampling.BOX).point(lambda x:255 if x else 0).filter(ImageFilter.MaxFilter(3))
                        desired.paste(new.resize((w,h),Image.Resampling.LANCZOS),(0,0),mask)
                    encoded,count=patch_pixels(raw,decoded,desired,fmt);edits+=count
                    assert len(encoded)==n
                    self.model_files[p][mip_offset:mip_offset+n]=encoded
                    if level==0:level0=decode_native(encoded,w,h,fmt)
                    mip_offset+=n
                assert mip_offset==offset+ref['bytes']
                if back is not None:assert back.tobytes()==level0.tobytes()
                back=level0
            record.update(changed_units=edits,native_format=fmt,mipmap_levels_updated=levels,references=len(row['references']),
                          dimensions_format_offsets_and_other_bytes_unchanged=True)
        preview=self.out/'art-CP026'/method;preview.mkdir(parents=True,exist_ok=True)
        old.save(preview/(ident+'-source.png'));back.save(preview/(ident+'-readback.png'))
        new.save(preview/(ident+'-desired.png'))
        record['readback_png_sha256']=sha(back.tobytes())
        self.qa.append(record)

    def flush(self,label):
        for container,replacements in self.containers.items():
            dest=self.out/'luma/titles/0004000000144700/romfs'/container.lstrip('/')
            original=self.project/'local-original/romfs'/container.lstrip('/')
            current=dest.read_bytes()if dest.exists()else original.read_bytes()
            result=patch_darc(current,replacements,darc)
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(result)
        for path,data in self.model_files.items():
            dest=self.out/'luma/titles/0004000000144700/romfs'/path
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
        for path,data in self.manual.items():
            dest=self.out/'private-manual-textures'/path
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
        # A title-screen prompt may be localized, but approved logo fragments
        # must remain byte-for-byte identical to CP025.
        title='luma/titles/0004000000144700/romfs/data/UI/TitleUp_00.nwlyt'
        base={n:b for n,b,_ in darc((self.project/'integration/candidate-CP025'/title).read_bytes())}
        after={n:b for n,b,_ in darc((self.out/title).read_bytes())}
        for name in ['logo_logo','logo_dota','logo_rubi']:
            assert after['timg/'+name+'.bclim']==base['timg/'+name+'.bclim']
        jsonout(self.out/(label+'_QA.json'),self.qa)
        return dict(images=len(self.qa),containers=len(self.containers),models=len(self.model_files),manual=len(self.manual))

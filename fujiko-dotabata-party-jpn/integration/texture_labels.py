"""Explicitly reviewed text-only BCLIM replacements; not a blanket repaint.

The numbered whitelist excludes buttons, manga bubbles, screenshots, split
animation/logo frames and textures containing illustration or button icons.
Dimensions, texture format, atlas padding and DARC member names are preserved.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from native_repack import patch_darc


LABELS = {
    8: ('#8d160c','#ffffff'),11:('#a17c16','#ffffff'),
    13:('#a8540b','#ffffff'),14:('#164879','#ffffff'),
    23:('#ffd600','#101010'),
    37:('#087ac8','#ffffff'),38:('#087ac8','#ffffff'),
    39:('#087ac8','#ffffff'),40:('#087ac8','#ffffff'),
    41:('#087ac8','#ffffff'),42:('#087ac8','#ffffff'),
    43:('#ffd500','#ffffff'),44:('#ffb736','#301700'),
    46:('#fa100b','#ffffff'),52:('#0a243d','#ffffff'),
    53:('#edae2c','#2b1600'),
    668:('#ff9726','#ffffff'),673:('#e5b92e','#262010'),
    690:('#ffffff','#282828'),
    718:('#4675d6','#ffffff'),719:('#dc581d','#ffffff'),
    720:('#218c39','#ffffff'),721:('#338cbd','#ffffff'),
    722:('#ddae14','#ffffff'),723:('#3f8ba8','#ffffff'),
    # 0725 is ETC1A4 and must wait for an encoder for that exact format.
    728:('#ffef5a','#6b124d'),
    741:('#a85e18','#ffffff'),757:('#b62b50','#ffffff'),
    758:('#141414','#ffffff'),764:('#df301e','#ffffff'),
    765:('#171717','#ffffff'),
    770:('#b91c12','#ffffff'),771:('#b93519','#ffffff'),
    772:('#87531c','#ffffff'),773:('#8d7519','#ffffff'),
    774:('#918c14','#ffffff'),775:('#6a8b24','#ffffff'),
    776:('#438b20','#ffffff'),777:('#1f7a35','#ffffff'),
    778:('#187e40','#ffffff'),779:('#168440','#ffffff'),
    780:('#167452','#ffffff'),781:('#198778','#ffffff'),
    782:('#135c82','#ffffff'),783:('#1c4da4','#ffffff'),
    784:('#3039a8','#ffffff'),785:('#3926a8','#ffffff'),
    786:('#4d28a2','#ffffff'),787:('#642899','#ffffff'),
    788:('#842580','#ffffff'),789:('#96227f','#ffffff'),
    790:('#981a76','#ffffff'),791:('#a51352','#ffffff'),
    792:('#bd2020','#ffffff'),797:('#dda8f7','#202566'),
    802:('#ffffff','#26313d'),816:('#e3f1ff','#0a285f'),
    817:('#ffd600','#103b83'),824:('#8bc1fa','#102f65'),
    826:('#8bc1fa','#102f65'),834:('#5a77b9','#ffffff'),
    875:('#ffffff','#052a78'),877:('#ffffff','#052a78'),
    879:('#ffffff','#052a78'),881:('#ffffff','#052a78'),
    883:('#ffffff','#052a78'),885:('#ffffff','#052a78'),
    887:('#ffffff','#052a78'),889:('#ffffff','#052a78'),
    891:('#ffffff','#052a78'),893:('#ffffff','#052a78'),
    895:('#ffffff','#052a78'),897:('#ffffff','#052a78'),
    899:('#ffffff','#052a78'),901:('#ffffff','#052a78'),
    903:('#ffffff','#052a78'),905:('#ffffff','#052a78'),
    907:('#ffffff','#052a78'),
}

LINE_BREAKS={673:'Cơn sốt\nvàng!!',
    718:'Tiến lên!\nThành phố\nHành tinh',
    719:'Bay lên!\nDu hành\nThời gian',
    720:'Tìm kiếm!\nPhiêu lưu\nRừng Xanh',
    721:'Vận chuyển!\nNhà máy Robot',
    722:'Tụ họp!\nThị trấn Bạn bè',
    723:'Đánh bại!\nThị trấn Kẻ xấu'}


def expected_pixels(im,fmt):
    a=np.asarray(im,dtype=np.uint16)
    if fmt==8:return (((a+8)//17)*17).astype('uint8')
    if fmt==9:return a.astype('uint8')
    if fmt==3:
        l=np.asarray(im.convert('L'))
        return np.stack([l,l,l,a[:,:,3].astype('uint8')],axis=2)
    raise ValueError('Unsupported texture format '+str(fmt))


def encode_rgba4(original, im):
    """Historical name; preserve source RGBA4, RGBA8 or LA8 exactly."""
    assert original[-40:-36]==b'CLIM'
    w,h=struct.unpack_from('<HH',original,len(original)-12)
    fmt,size=struct.unpack_from('<II',original,len(original)-8)
    assert fmt in (8,9,3) and im.size==(w,h) and size==len(original)-40
    pw=max(8,1<<(w-1).bit_length())
    y,x=np.indices((h,w));index=((y//8)*(pw//8)+x//8)*64
    for k in range(3):
        index |= ((x>>k)&1)<<(2*k)
        index |= ((y>>k)&1)<<(2*k+1)
    result=bytearray(original)
    a=expected_pixels(im,fmt)
    if fmt==8:
        a=a.astype(np.uint16)//17
        packed=(a[:,:,0]<<12)|(a[:,:,1]<<8)|(a[:,:,2]<<4)|a[:,:,3]
        raw=np.frombuffer(result,dtype='<u2',count=size//2)
        raw[index]=packed
    elif fmt==9:
        raw=np.frombuffer(result,dtype=np.uint8,count=size).reshape(-1,4)
        raw[index]=a[:,:,[3,2,1,0]]
    else:
        raw=np.frombuffer(result,dtype=np.uint8,count=size).reshape(-1,2)
        raw[index]=a[:,:,[3,0]]
    return bytes(result)


def render(text,size,ttf,fill,stroke):
    w,h=size
    font_size=max(7,(h-3)//len(text.splitlines()))
    measurer=ImageDraw.Draw(Image.new('L',(1,1)))
    while font_size>=7:
        font=ImageFont.truetype(str(ttf),font_size)
        bb=measurer.multiline_textbbox((0,0),text,font=font,stroke_width=1,spacing=2,align='center')
        if bb[2]-bb[0]<=w-2 and bb[3]-bb[1]<=h-2:
            break
        font_size-=1
    assert font_size>=7,(text,size)
    im=Image.new('RGBA',size)
    x=(w-(bb[2]-bb[0]))//2-bb[0]
    y=(h-(bb[3]-bb[1]))//2-bb[1]
    ImageDraw.Draw(im).multiline_text((x,y),text,font=font,fill=fill,stroke_width=1,stroke_fill=stroke,spacing=2,align='center')
    return im,font_size


def main():
    ap=argparse.ArgumentParser()
    for key in ('project','candidate','handoff','ttf'):
        ap.add_argument('--'+key,type=Path,required=True)
    a=ap.parse_args()
    from formats import darc
    from texture_codec import decode
    def read(p):return [json.loads(l)for l in p.read_text(encoding='utf8').splitlines()if l.strip()]
    source={r['id']:r for r in read(a.project/'ban_giao/Fujiko-DotabataParty-JPN-BoTaiLieu-VietHoa-20261130/DICH_ANH/IMAGE_REVIEW.jsonl')}
    translated={r['id']:r for r in read(a.handoff/'KET_QUA_ANH/CONSOLIDATED_IMAGE.jsonl')}
    edits={};qa=[]
    preview=a.candidate/'texture-preview';preview.mkdir(exist_ok=True)
    contact=Image.new('RGB',(1200,((len(LABELS)+3)//4)*240),'#60666c')
    draw=ImageDraw.Draw(contact)
    label_font=ImageFont.truetype(str(a.ttf),13)
    for item,(number,(fill,stroke)) in enumerate(LABELS.items()):
        ident=f'FFF-IMG-{number:04d}';src=source[ident];tr=translated[ident]
        assert tr['status']=='DA_CHEP_VA_DICH' and tr['vi']
        ref=src['references'][0]
        raw=(a.project/'local-original/unpacked'/ref['container'].lstrip('/')/ref['member']).read_bytes()
        old,fmt=decode(raw)
        assert fmt in (8,9,3) and old.size==(src['width'],src['height']),(ident,fmt,old.size)
        # Explicit source inspection already identified this as a whole label.
        assert old.getchannel('A').getextrema()[0]==0
        text=LINE_BREAKS.get(number,tr['vi'])
        assert text.split()==tr['vi'].split(),'Line breaks must not change translation'
        image,font_size=render(text,old.size,a.ttf,fill,stroke)
        result=encode_rgba4(raw,image)
        readback,after_format=decode(result)
        assert np.array_equal(np.asarray(readback),expected_pixels(image,fmt))
        assert result[-40:]==raw[-40:] and len(result)==len(raw)
        # Source PNG decoding must agree with the source bytes, before editing.
        png=Image.open(a.project/'hinh_anh'/src['png']).convert('RGBA')
        assert png.tobytes()==old.tobytes()
        for reference in src['references']:
            c,m=reference['container'],reference['member']
            original=(a.project/'local-original/unpacked'/c.lstrip('/')/m).read_bytes()
            assert original==raw
            assert m not in edits.setdefault(c,{})
            edits[c][m]=result
        readback.save(preview/(ident+'.png'))
        x=item%4*300;y=item//4*240
        draw.text((x+4,y+2),ident+' '+tr['vi'],font=label_font,fill='white')
        old_preview=old.copy();old_preview.thumbnail((290,86))
        new_preview=readback.copy();new_preview.thumbnail((290,86))
        contact.paste(old_preview,(x+4,y+34),old_preview)
        contact.paste(new_preview,(x+4,y+132),new_preview)
        qa.append({'id':ident,'vi':tr['vi'],'size':list(image.size),'font_pixels':font_size,
                   'references':len(src['references']),'source_sha256':hashlib.sha256(raw).hexdigest(),
                   'result_sha256':hashlib.sha256(result).hexdigest(),
                   'readback_exact':True,'format_dimensions_padding_unchanged':True,
                   'runtime_verified':False})
    for container,changes in edits.items():
        original=(a.project/'local-original/romfs'/container.lstrip('/')).read_bytes()
        assert patch_darc(original,{},darc)==original
        result=patch_darc(original,changes,darc)
        dest=a.candidate/'luma/titles/0004000000144700/romfs'/container.lstrip('/')
        if dest.exists():
            prior={n:b for n,b,_ in darc(dest.read_bytes())}
            assert all(prior[n]==b for n,b,_ in darc(original) if n not in changes), 'Another stage modified this container'
        dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(result)
    contact.save(preview/'labels-before-after.png')
    (a.candidate/'TEXTURE_QA.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('Replaced',len(qa),'reviewed labels in',len(edits),'DARC containers; all readbacks match')


if __name__=='__main__':main()

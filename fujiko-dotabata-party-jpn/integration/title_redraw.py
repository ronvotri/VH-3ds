"""Pack the generated, user-requested Vietnamese title into native textures.

Image creation is performed by imagegen. Pillow here only performs the necessary
aspect-preserving texture-size conversion for the 296x144 native game resource.
No character illustration, background or copyright texture is repainted.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct

import numpy as np
from PIL import Image
from formats import darc,sections
from native_repack import patch_darc
from texture_codec import decode
from texture_labels import encode_rgba4,expected_pixels


def main():
    ap=argparse.ArgumentParser()
    for key in ('project','candidate','logo'):
        ap.add_argument('--'+key,type=Path,required=True)
    a=ap.parse_args()
    path=Path('data/UI/TitleUp_00.nwlyt')
    original=(a.project/'local-original/romfs'/path).read_bytes()
    members={n:b for n,b,_ in darc(original)}
    source=Image.open(a.logo).convert('RGBA')
    bounds=source.getchannel('A').getbbox();assert bounds
    # Discard only transparent margins. Keep a transparent 2-pixel safety edge.
    logo=source.crop(bounds)
    logo.thumbnail((292,140),Image.Resampling.LANCZOS)
    texture_image=Image.new('RGBA',(296,144))
    texture_image.alpha_composite(logo,((296-logo.width)//2,(144-logo.height)//2))
    patches={}
    for n in ('logo_logo','logo_dota','logo_rubi'):
        member='timg/'+n+'.bclim';raw=members[member]
        old,fmt=decode(raw)
        image=texture_image if n=='logo_logo' else Image.new('RGBA',old.size)
        assert image.size==old.size
        encoded=encode_rgba4(raw,image)
        new,actual=decode(encoded)
        assert fmt==actual and np.array_equal(np.asarray(new),expected_pixels(image,fmt))
        assert encoded[-40:]==raw[-40:] and len(encoded)==len(raw)
        patches[member]=encoded
    dest=a.candidate/'luma/titles/0004000000144700/romfs'/path
    if dest.exists():
        previous={n:b for n,b,_ in darc(dest.read_bytes())}
        # Older caption-only experiment may have changed the layout; the new
        # logo includes its credit. Restore original layout and all animation.
        allowed=set(patches)|{'blyt/TitleUp_00.bclyt'}
        assert all(previous[n]==b for n,b in members.items()if n not in allowed)
    result=patch_darc(original,patches,darc)
    parsed={n:b for n,b,_ in darc(result)}
    assert all(parsed[n]==b for n,b in members.items()if n not in patches)
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(result)
    preview=a.candidate/'texture-preview';preview.mkdir(exist_ok=True)
    new,_=decode(parsed['timg/logo_logo.bclim'])
    new.save(preview/'TinhHoaHoiTu-native-296x144.png')
    proof=Image.new('RGBA',(400,240),'#54677c')
    proof.alpha_composite(new,(52,72))
    proof.convert('RGB').save(preview/'title-static-position-proof.png')
    report={'text':['Fujiko F. Fujio:','Tinh Hoa Hội Tụ!','Việt hóa bởi Votri Valley'],
        'source_image_sha256':hashlib.sha256(a.logo.read_bytes()).hexdigest(),
        'generated_asset':a.logo.name,'native_size':[296,144],
        'transparent_old_logo_fragments':['logo_dota','logo_rubi'],
        'unchanged_layout':True,'unchanged_animation':True,
        'unchanged_characters_background_copyright':True,
        'source_sha256':hashlib.sha256(original).hexdigest(),
        'result_sha256':hashlib.sha256(result).hexdigest(),
        'readback_exact':True,'runtime_verified':False,
        'note':'Static logo proof is not an emulator screenshot.'}
    (a.candidate/'TITLE_CREDIT_QA.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps(report,ensure_ascii=False))


if __name__=='__main__':main()

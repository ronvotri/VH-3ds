"""Localize captions after reconstructing their authored horizontal UV strips.

The source stitch is checked visually against the Japanese sentence, then the
same two physical windows receive the Vietnamese prefix and suffix. No pane,
material, transform, texture-coordinate or animation record is modified.
"""
import argparse
import json
import numpy as np
from PIL import Image
from asset_pipeline import Candidate,text_image,jsonout
from layout_uv import windows

STRIPS={1031:('text','#38d82b','#242424'),1032:('text','#ff69bf','#42242a'),
        1148:('text','white','#252525'),1152:('text','white','#252525'),
        1157:('red','white','#582213'),1170:('red','white','#582213'),
        2368:('beige','white','#171717'),2519:('beige','white','#171717'),
        1531:('text','white','#242424')}


def clear_banner(image,box,mode):
    a=np.asarray(image).copy();left,top,right,bottom=box
    rgb=a[:,:,:3].astype('int16');hi=rgb.max(axis=2);lo=rgb.min(axis=2)
    if mode=='red':background=(hi-lo>70)&(hi>110)&(a[:,:,3]>200)
    else:background=(hi>140)&(hi<250)&(a[:,:,3]>200)&(hi-lo<110)
    choices=a[background]
    assert len(choices)>50
    fallback=np.median(choices,axis=0).astype('uint8')
    for y in range(top,bottom):
        for x in range(left,right):
            # Retain colored banner shading. Only source dark/white lettering
            # within the reviewed caption band is restored to background.
            if hi[y,x]-lo[y,x]>70 and mode=='red':continue
            if a[y,x,3]<128:continue
            if mode=='red':samples=a[y][background[y]]
            else:samples=a[:,x][background[:,x]]
            fill=np.median(samples,axis=0).astype('uint8')if len(samples)else fallback
            a[y,x,:3]=fill[:3]
    return Image.fromarray(a,'RGBA')


def stitch(image,rects):
    w=rects[0][2]-rects[0][0];h=rects[0][3]-rects[0][1]
    assert all(b[2]-b[0]==w and b[3]-b[1]==h for b in rects)
    out=Image.new('RGBA',(w*len(rects),h))
    for i,b in enumerate(rects):out.paste(image.crop(b),(i*w,0))
    return out


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate);pending=[]
    proofs=c.out/'art-CP026/uv-proofs';proofs.mkdir(parents=True,exist_ok=True)
    for number,(mode,fill,outline)in STRIPS.items():
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);row=c.sources[ident];ref=row['references'][0]
        archive=(c.project/'local-original/romfs'/ref['container'].lstrip('/')).read_bytes()
        mapping=windows(archive,ref['member'],old.width,old.height)
        if number==1032:
            # This runtime replacement uses the same get_00 material windows.
            assert ref['member']=='timg/get_01.bclim' and old.size==(128,64)
            mapping=windows(archive,'timg/get_00.bclim',128,64)
        rects=sorted(set(tuple(w['rectangle'])for w in mapping),key=lambda b:(b[1],b[0]))
        assert len(rects)==(3 if number==1531 else 2),(ident,mapping)
        joined=stitch(old,rects);joined.save(proofs/(ident+'-source-joined.png'))
        if mode=='text':
            newjoined,details=text_image(c.translations[ident]['vi'],joined.size,c.font,fill,outline,maxlines=1)
        else:
            bb=joined.getbbox();assert bb
            box=(8,1,joined.width-8,bb[3]-2)if mode=='red'else(20,2,joined.width-20,bb[3]-2)
            newjoined=clear_banner(joined,box,mode)
            letters,details=text_image(c.translations[ident]['vi'],(box[2]-box[0],box[3]-box[1]),c.font,fill,outline,maxlines=1)
            newjoined.alpha_composite(letters,(box[0],box[1]))
        new=old.copy();w=rects[0][2]-rects[0][0]
        for i,box in enumerate(rects):new.paste(newjoined.crop((i*w,0,(i+1)*w,newjoined.height)),(box[0],box[1]))
        details.update(physical_texture_windows=rects,layout_uv_and_animation_unchanged=True,
                       contiguous_sentence_rendered_before_splitting=True)
        c.put(ident,new,'uv-stitched-caption',details)
        back=Image.open(c.out/'art-CP026/uv-stitched-caption'/(ident+'-readback.png')).convert('RGBA')
        stitch(back,rects).save(proofs/(ident+'-readback-joined.png'))
    # Fixed slots are not a continuous sentence: use each actual material UV.
    ident='FFF-IMG-0804';old,_=c.source(ident);ref=c.sources[ident]['references'][0]
    mapping=windows((c.project/'local-original/romfs'/ref['container'].lstrip('/')).read_bytes(),ref['member'],old.width,old.height)
    rects=sorted(set(tuple(m['rectangle'])for m in mapping),key=lambda b:(b[1],b[0]))
    assert rects==[(0,0,128,32),(0,32,128,64),(0,64,128,96)]
    new=Image.new('RGBA',old.size);parts=c.translations[ident]['vi'].split('／');assert len(parts)==3
    for text,box in zip(parts,rects):
        letters,_=text_image(text,(box[2]-box[0],box[3]-box[1]),c.font,'#91bdf0','white',maxlines=2)
        new.alpha_composite(letters,(box[0],box[1]))
    c.put(ident,new,'uv-fixed-menu-slots',dict(physical_texture_windows=rects,layout_uv_unchanged=True,parts=parts))
    print(json.dumps(c.flush('CP026_ATLAS'),ensure_ascii=False))


if __name__=='__main__':main()

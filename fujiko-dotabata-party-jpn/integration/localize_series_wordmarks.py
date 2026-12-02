"""Localized in-game series labels; never alter corporate/trademark screens.

These 18 specific caption assets were explicitly translated in CP024. Keep
their established color identities and the Doraemon bell ornament. The user's
approved main title is not one of these assets and is checked separately.
"""
import argparse
import json
import numpy as np
from PIL import Image,ImageFilter
from asset_pipeline import Candidate,text_image

FAMILY={**dict(zip(range(1024,1030),['dora','perman','kite','mami','chin','21'])),
        **dict(zip(range(1902,1908),['mami','dora','perman','kite','chin','21'])),
        **dict(zip(range(1931,1937),['21','chin','dora','kite','mami','perman']))}
PALETTE={'dora':('#139ce4','white'),'perman':('#e32617','#ffdb2a'),
         'kite':('#fff32b','#161616'),'mami':('#ee2359','#f4c526'),
         'chin':('#ec3327','#ffb32b'),'21':('#ec2419','#d5ff0d')}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate)
    for number,family in FAMILY.items():
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);text=c.translations[ident]['vi']
        fill,stroke=PALETTE[family];new=Image.new('RGBA',old.size)
        ornament=None;reserve=0
        if family=='dora':
            arr=np.asarray(old)
            yellow=(arr[:,:,0]>170)&(arr[:,:,1]>110)&(arr[:,:,2]<110)&(arr[:,:,3]>120)
            if yellow.any():
                mask=Image.fromarray(yellow.astype('uint8')*255).filter(ImageFilter.MaxFilter(3))
                bb=mask.getbbox();ornament=old.crop(bb);ornament.putalpha(mask.crop(bb))
                reserve=ornament.height+1
        for font in [c.font,c.font.parent/'NotoSansCondensed-SemiBold.ttf',c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf']:
            try:letters,d=text_image(text,(old.width,old.height-reserve),font,fill,stroke,maxlines=3);break
            except ValueError:continue
        else:raise ValueError('Series wordmark does not fit '+ident)
        new.alpha_composite(letters,(0,reserve))
        if ornament:new.alpha_composite(ornament,((old.width-ornament.width)//2,0))
        c.put(ident,new,'localized-series-wordmark',dict(series=family,palette_preserved=True,
            bell_ornament_retained=ornament is not None,main_title_untouched=True,**d))
    print(json.dumps(c.flush('CP026_SERIES_WORDMARKS'),ensure_ascii=False))


if __name__=='__main__':main()

"""Native tiny talisman label; full item name remains in the text table."""
import argparse,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from asset_pipeline import Candidate

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate)
    ident='FFF-IMG-2535';old,_=c.source(ident);new=old.copy();arr=np.asarray(old)
    # Only dark inscription pixels inside the red paper tag; cord is untouched.
    for y in range(8,25):
        for x in range(8,22):
            red=arr[y,x,0];green=arr[y,x,1]
            if arr[y,x,3]>200 and red>green*1.4 and red<180:
                new.putpixel((x,y),(225,67,30,255))
    label=Image.new('RGBA',(9,15));d=ImageDraw.Draw(label)
    f=ImageFont.truetype(str(c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf'),5)
    d.text((4,5),'Bùa',font=f,anchor='ms',fill='#542113')
    d.text((4,11),'an',font=f,anchor='ms',fill='#542113')
    label=label.rotate(-13,resample=Image.Resampling.BICUBIC,expand=False)
    new.alpha_composite(label,(11,9))
    assert new.crop((0,0,26,8)).tobytes()==old.crop((0,0,26,8)).tobytes()
    c.put(ident,new,'tiny-talisman-label',dict(display_label='Bùa an',full_item_name='Bùa bình an',font_pixels=5,pictogram_abbreviation=True,cord_preserved=True))
    print(json.dumps(c.flush('CP026_TINY_TALISMAN'),ensure_ascii=False))

if __name__=='__main__':main()

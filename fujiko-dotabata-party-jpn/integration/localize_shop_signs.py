"""Bounded shop-sign lettering; original facade/UV/names/symbols retained."""
import argparse,json
from PIL import Image,ImageDraw
from asset_pipeline import Candidate,text_image
from localize_effect_groups import render,put

# Field, translation, source x of clean sign background on each authored row.
FIELDS=[((27,4,145,43),'Nhà sách\nKuwahara',17),
((24,55,64,92),'Bánh mì\nbánh ngọt',19),
((259,3,350,29),'Trang sức\nSunohara',257),
((310,42,327,74),'Bánh\nngọt',309),
((340,88,360,122),'Quán\ncà phê',339),
((373,5,468,44),'Tiệm bánh\nSatou-do',470),
((312,233,371,254),'Bánh Nhật',310),
((150,278,169,315),'Đồ\nchơi',151),
((15,333,130,363),'ĐỒ CHƠI',12),
((17,381,162,411),'Tiệm bánh manju',12),
((13,428,116,459),'SIÊU THỊ',9)]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate)
    for ident in ['FFF-MODEL-0221','FFF-MODEL-0247']:
        old,_=c.source(ident);new=old.copy();assert old.size==(512,512);fields=list(FIELDS)
        if ident.endswith('0247'):fields.append(((186,266,323,288),'Khách sạn Tsuzure',185))
        details=[]
        for box,text,samplex in fields:
            l,t,r,b=box
            for y in range(t,b):ImageDraw.Draw(new).line((l,y,r-1,y),fill=old.getpixel((samplex,y)))
            # Dark lettering is legible on the original colored sign material.
            backcolor=old.getpixel((samplex,(t+b)//2))
            fill='#ffffff';outline='#000000'
            try:im,d=render(c,text,(r-l,b-t),fill,outline)
            except ValueError:im,d=text_image(text,(r-l,b-t),c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf',fill,outline,maxlines=3,minimum=4)
            new.alpha_composite(im,(l,t));details.append(dict(text=text,rectangle=box,fill=fill,outline=outline,style='white_black_outline',**d))
        c.put(ident,new,'context-shop-signs',dict(captions=details,proper_name_winter_shop_retained='冬河堂',proper_name_sweets_shop_retained='甘々',original_star_and_encircled_安_and_和_marks_retained=True,facade_windows_door_geometry_UV_and_checker_unmodified_outside_caption_fields=True))
    print(json.dumps(c.flush('CP027_SHOP_SIGNS'),ensure_ascii=False))

if __name__=='__main__':main()

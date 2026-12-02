"""Explicit button-caption rectangles, keeping native input icons and outlines."""
import argparse
import json

import numpy as np
from PIL import Image,ImageDraw,ImageFont
from asset_pipeline import Candidate,text_image,jsonout

# x0,y0,x1,y1, clean caption, fixed icon rectangle (None = no input icon).
OPS={
 0:((14,3,82,25),None,(83,3,104,25)),
 12:((8,3,87,25),None,(88,3,106,25)),
 58:((26,2,139,25),None,(141,4,167,25)),
 59:((26,3,139,25),None,(141,4,167,25)),
 735:((111,2,146,25),None,(147,3,168,25)),
 739:((4,2,44,25),None,(45,3,65,25)),
 740:((6,3,62,27),None,None),
 742:((7,2,142,25),None,(143,3,168,25)),
 1124:((7,20,97,51),None,(98,21,127,53)),
 1125:((5,2,44,25),None,(45,3,65,25)),
 1140:((6,2,43,25),None,(44,3,65,25)),
 1177:((3,2,39,23),None,(40,2,62,24)),
 1178:((4,2,44,23),None,(45,2,65,24)),
 1179:((27,2,139,25),None,(141,3,168,25)),
 1180:((27,3,139,25),None,(141,3,168,25)),
 1479:((4,2,44,25),None,(45,3,65,25)),
 1495:((3,2,40,25),'Tập luyện',(42,5,103,23)),
 1496:((6,4,99,25),None,(101,5,123,26)),
 2211:((4,2,44,25),None,(45,3,65,25)),
 2213:((3,2,39,25),None,(40,3,65,25)),
 2217:((6,3,50,23),None,(51,3,73,24)),
 2229:((6,3,50,23),None,(51,3,73,24)),
 2372:((6,4,61,25),None,None),2373:((6,4,61,25),None,None),
 2395:((3,2,39,25),None,(40,3,65,25)),
 2456:((8,3,131,28),None,None),
 2457:((3,2,39,25),None,(40,3,65,25)),
 2458:((3,2,39,25),None,(40,3,65,25)),
}
# Text beside a free-standing input icon, on a transparent background.
FREE={717:((23,1,112,27),'Tua nhanh',(0,0,22,28)),
      1467:((0,0,72,21),'Khi nhảy:',(72,0,94,21)),
      1468:((0,0,72,21),'Khi nhảy:',(72,0,94,21)),
      1508:((50,0,135,24),'Dừng tập luyện',(0,0,49,24)),
      1720:((24,0,116,21),'Mở nắp',(0,0,24,21))}


def erase_caption(old,box):
    a=np.asarray(old).copy();left,top,right,bottom=box
    bgbox=old.getbbox();assert bgbox
    bx0,by0,bx1,by1=bgbox
    for y in range(top,bottom):
        line=a[y,bx0:bx1,:]
        rgb=line[:,:3].astype('int16');sat=rgb.max(axis=1)-rgb.min(axis=1)
        color=line[(sat>70)&(rgb.max(axis=1)>100)&(line[:,3]>200)]
        if len(color)==0 and y<4:
            a[y,left:right,:]=0
            continue
        if len(color)==0:
            color=line[(rgb.mean(axis=1)>60)&(rgb.mean(axis=1)<210)&(line[:,3]>200)]
        if len(color)==0:
            a[y,left:right,:]=0
            continue
        values,counts=np.unique(color,axis=0,return_counts=True)
        fill=values[counts.argmax()]
        visible=a[y,left:right,3]>128
        a[y,left:right,:3][visible]=fill[:3]
    return Image.fromarray(a,'RGBA')


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate);pending=[]
    for number,(box,caption,icon)in OPS.items():
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);vi=c.translations[ident]['vi']
        caption=caption or vi
        cleanup=(box[0],0,box[2],box[3])
        new=erase_caption(old,cleanup)
        # These four captions have ruby above the actual pill outline.
        # Their top 4px are lettering on transparency, not button geometry.
        if number in {58,59,1179,1180}:
            new.paste((0,0,0,0),(box[0],0,box[2],4))
        try:letters,details=text_image(caption,(box[2]-box[0],box[3]-box[1]),c.font,'white','#17243a',maxlines=2)
        except ValueError as error:
            narrow=c.font.parent/'NotoSansCondensed-SemiBold.ttf'
            try:letters,details=text_image(caption,(box[2]-box[0],box[3]-box[1]),narrow,'white','#17243a',maxlines=2)
            except ValueError:
                pending.append(dict(id=ident,reason=str(error)));continue
            details['font_face']='Noto Sans Condensed SemiBold (75% width)'
        new.alpha_composite(letters,(box[0],box[1]))
        outside=np.ones((old.height,old.width),bool);outside[0:box[3],box[0]:box[2]]=False
        assert np.array_equal(np.asarray(old)[outside],np.asarray(new)[outside])
        if icon:assert old.crop(icon).tobytes()==new.crop(icon).tobytes()
        details.update(caption_rectangle=list(box),furigana_cleanup_rectangle=list(cleanup),input_icon_rectangle=icon,
                       input_icon_and_pixels_outside_caption_exact=True)
        c.put(ident,new,'button-caption',details)
    for number,(box,caption,icon)in FREE.items():
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);new=old.copy()
        new.paste((0,0,0,0),box)
        try:letters,details=text_image(caption,(box[2]-box[0],box[3]-box[1]),c.font,'white','#17243a',maxlines=1)
        except ValueError as error:pending.append(dict(id=ident,reason=str(error)));continue
        new.alpha_composite(letters,(box[0],box[1]))
        assert old.crop(icon).tobytes()==new.crop(icon).tobytes()
        details.update(caption_rectangle=list(box),furigana_cleanup_rectangle=list(cleanup),input_icon_rectangle=icon,input_icon_exact=True,
                       native_icon_replaces_its_textual_key_name=True)
        c.put(ident,new,'input-icon-caption',details)
    # Two-line counting instruction: re-use original A icon at native size.
    ident='FFF-IMG-1780';old,_=c.source(ident)
    text=c.translations[ident]['vi']
    assert text=='Nhấn nút A để đếm người ngoài hành tinh đang giơ tay!'
    icon=old.crop((10,72,45,106))
    new=Image.new('RGBA',old.size)
    for px in range(22,7,-1):
        font=ImageFont.truetype(str(c.font),px)
        prefix='Nhấn nút';suffix='để đếm người';bottom='ngoài hành tinh đang giơ tay!'
        first=font.getlength(prefix)+icon.width+font.getlength(suffix)+10
        if first<=250 and font.getlength(bottom)<=250:break
    draw=ImageDraw.Draw(new);x=(old.width-first)/2
    draw.text((x,54),prefix,font=font,anchor='ls',fill='#ffb138',stroke_width=1,stroke_fill='#171313')
    ix=round(x+font.getlength(prefix)+4);new.alpha_composite(icon,(ix,28))
    draw.text((ix+icon.width+6,54),suffix,font=font,anchor='ls',fill='#ffb138',stroke_width=1,stroke_fill='#171313')
    draw.text((old.width/2,92),bottom,font=font,anchor='ms',fill='#ffb138',stroke_width=1,stroke_fill='#171313')
    assert new.crop((ix,28,ix+icon.width,28+icon.height)).tobytes()==icon.tobytes()
    c.put(ident,new,'input-icon-caption',dict(font_pixels=px,original_A_icon_reused_at_native_size=True,lines=2))
    print(json.dumps(c.flush('CP026_BUTTONS'),ensure_ascii=False));jsonout(c.out/'CP026_BUTTONS_DEFERRED.json',pending)
    print(json.dumps(dict(deferred=pending),ensure_ascii=False))


if __name__=='__main__':main()

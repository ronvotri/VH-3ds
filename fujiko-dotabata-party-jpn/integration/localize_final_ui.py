"""Remaining UI fields and embedded instruction illustrations.

Thumbnail edits are explicitly retouches, not claimed runtime screenshots.
Every rectangle is local to an existing caption; input icons, meters, scores
and character illustration outside those rectangles are retained.
"""
import argparse
import json
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from asset_pipeline import Candidate,text_image,jsonout
from localize_buttons import erase_caption
from localize_manga_bubbles import components,fit_polygon


def caption(c,text,size,fill='white',outline='#192839',lines=5,mini=False):
    minimum=5 if mini else 8
    for f in [c.font,c.font.parent/'NotoSansCondensed-SemiBold.ttf',c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf']:
        try:return text_image(text,size,f,fill,outline,maxlines=lines,minimum=minimum)
        except ValueError:continue
    raise ValueError('Caption needs a larger field: '+text)


def plate(c,new,text,box,background='#293a49',fill='white',mini=False,lines=4):
    ImageDraw.Draw(new).rectangle((box[0],box[1],box[2]-1,box[3]-1),fill=background)
    ink,d=caption(c,text,(box[2]-box[0],box[3]-box[1]),fill,background,lines,mini)
    new.alpha_composite(ink,(box[0],box[1]));return d


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate)
    # Tiny comic sprites: the source is itself a 16px/32px effect, not a game
    # dialogue font. Render the entire approved wording, with explicit size QA.
    for number in [162,164,176]:
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);text=c.translations[ident]['vi']
        new=Image.new('RGBA',old.size);probe=ImageDraw.Draw(new)
        for px in range(11,4,-1):
            f=ImageFont.truetype(str(c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf'),px)
            from asset_pipeline import wrap_words
            lines=wrap_words(text,f,old.width-2)
            if lines is None:continue
            boxes=[f.getbbox(s,anchor='ls')for s in lines];total=sum(b[3]-b[1]for b in boxes)+len(boxes)-1
            if total<=old.height-2:break
        else:raise ValueError(ident)
        y=(old.height-total)/2
        for s,b in zip(lines,boxes):
            probe.text(((old.width-f.getlength(s))/2,y-b[1]),s,font=f,anchor='ls',fill='black');y+=b[3]-b[1]+1
        c.put(ident,new,'native-tiny-comic-caption',dict(font_pixels=px,lines=lines,full_translation_preserved=True))
    # Particle impact: keep all the radial motion lines outside its old glyph.
    ident='FFF-IMG-0618';old,_=c.source(ident);new=old.copy();box=(25,20,65,52)
    new.paste((0,0,0,0),box);im,d=caption(c,c.translations[ident]['vi'],(40,32),'black','white',1)
    new.alpha_composite(im,(25,20));c.put(ident,new,'impact-letter-region',dict(edit_rectangle=box,radial_lines_outside_glyph_preserved=True,**d))
    # Original abstract burst silhouettes stay behind their new caption plate.
    for number,box,bg in [(729,(24,20,136,54),'#6a37a5'),(1591,(17,28,284,106),'#572398')]:
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);new=old.copy()
        ImageDraw.Draw(new).rounded_rectangle(box,radius=5,fill=bg)
        im,d=caption(c,c.translations[ident]['vi'],(box[2]-box[0]-4,box[3]-box[1]-4),'white',bg,2)
        new.alpha_composite(im,(box[0]+2,box[1]+2));c.put(ident,new,'burst-caption',dict(caption_rectangle=box,outer_burst_silhouette_unchanged=True,**d))
    # Colored completion flower: fill only the recovered pale interior.
    ident='FFF-IMG-1869';old,_=c.source(ident);arr=np.asarray(old)
    # Recover the flower silhouette, then retain its complete outer ink/rim.
    mask=np.asarray(Image.fromarray((arr[:,:,3]>220).astype('uint8')*255).filter(ImageFilter.MinFilter(7)))>0
    bg=(255,224,166,255)
    for f in [c.font,c.font.parent/'NotoSansCondensed-SemiBold.ttf',c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf']:
        try:ink,d=fit_polygon(c.translations[ident]['vi'],mask,f,minimum=7,padding=1);break
        except ValueError:continue
    else:raise ValueError(ident)
    new=old.copy();new.paste(bg,(0,0,old.width,old.height),Image.fromarray(mask.astype('uint8')*255))
    new.paste((181,69,0,255),(0,0,old.width,old.height),ink)
    c.put(ident,new,'completion-flower-caption',dict(flower_outline_preserved=True,**d))
    # Patterned surprise typography: same effect palette and patterned fill.
    for number,color,edge,pattern in [(1909,'#ffa82b','#edebcf','check'),(1910,'#0069dc','white','diagonal'),(1913,'#d63d42','white','check')]:
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);new,d=caption(c,c.translations[ident]['vi'],old.size,color,edge,2)
        arr=np.asarray(new).copy();rgb=np.array(Image.new('RGB',(1,1),color).getpixel((0,0)))
        near=np.abs(arr[:,:,:3].astype('int16')-rgb).max(axis=2)<20
        y,x=np.indices(arr.shape[:2]);paint=((x//3+y//3)%2==0)if pattern=='check'else((x+y)%7<2)
        arr[near&paint,:3]=(255,222,179)if number==1909 else(255,232,239)if number==1913 else(53,171,243)
        c.put(ident,Image.fromarray(arr,'RGBA'),'patterned-comic-effect',dict(pattern=pattern,effect_palette_retained=True,**d))
    # Counting plate: protect all blank ellipses reserved for runtime numbers.
    ident='FFF-IMG-0050';old,_=c.source(ident);new=old.copy();arr=np.asarray(old)
    for text,box in [('Còn',(11,1,39,20)),('ô',(74,20,109,41))]:
        roi=arr[box[1]:box[3],box[0]:box[2]]
        blue=(roi[:,:,2]>140)&(roi[:,:,0]<140)&(roi[:,:,1]<160)
        mask=np.asarray(Image.fromarray(blue.astype('uint8')*255).filter(ImageFilter.MaxFilter(5)))>0
        for yy,xx in zip(*np.where(mask)):
            x=box[0]+int(xx);y=box[1]+int(yy);line=arr[y]
            choices=line[(line[:,0]>170)&(line[:,1]>150)&(line[:,2]<150)]
            if len(choices):
                values,counts=np.unique(choices,axis=0,return_counts=True);new.putpixel((x,y),tuple(map(int,values[counts.argmax()])))
        im,_=caption(c,text,(box[2]-box[0],box[3]-box[1]),'#0439f3','white',1,True)
        new.alpha_composite(im,(box[0],box[1]))
    c.put(ident,new,'runtime-counter-unit-labels',dict(labels=['Còn','ô'],runtime_numeric_fields_retained=True))
    ident='FFF-IMG-1120';old,_=c.source(ident);new=old.copy();box=(15,65,113,89)
    plate(c,new,c.translations[ident]['vi'],box,'#d7ddf7','#233d82',True,1)
    c.put(ident,new,'gacha-machine-price-label',dict(edit_rectangle=box,unchanged_values=['1','C','×10'],machine_outside_label_exact=True))
    # Anniversary caption only: original gold 80th remains byte-exact above it.
    ident='FFF-IMG-2257';old,_=c.source(ident);new=old.copy();text=c.translations[ident]['vi'].split('／')[1]
    plate(c,new,text,(0,143,172,208),'white','#a38318',False,4)
    assert old.crop((0,0,172,143)).tobytes()==new.crop((0,0,172,143)).tobytes()
    c.put(ident,new,'anniversary-caption',dict(original_gold_80th_preserved=True,only_caption_replaced=True))
    # Existing counter background is a periodic checker, not illustration.
    for number,box,sample in [(2332,(10,18,234,113),(0,0)),(2477,(19,66,232,111),(64,32))]:
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);new=old.copy()
        for y in range(box[1],box[3]):
            for x in range(box[0],box[2]):new.putpixel((x,y),old.getpixel((sample[0]+x%8,sample[1]+y%8)))
        im,d=caption(c,c.translations[ident]['vi'],(box[2]-box[0],box[3]-box[1]),'#171717','white',6)
        new.alpha_composite(im,(box[0],box[1]));c.put(ident,new,'checkered-card-caption',dict(edit_rectangle=box,original_frame_preserved=True,**d))
    # Source 92 is a design-preview image with one visible caption. Reuse the
    # actual translated native X button, retaining the surrounding layout.
    ident='FFF-IMG-0092';old,_=c.source(ident);new=old.copy()
    button=Image.open(c.out/'art-CP026/button-caption/FFF-IMG-0058-readback.png').convert('RGBA')
    assert button.size==(174,28);new.alpha_composite(button,(282,190))
    c.put(ident,new,'preview-native-button-reuse',dict(native_button_source='FFF-IMG-0058',preview_guides_outside_button_retained=True))
    # Condition already translated in BTXT; this tiny sprite uses the same
    # Noto face at the authored size, with width/line fit explicitly recorded.
    ident='FFF-IMG-1868';old,_=c.source(ident)
    new,d=text_image(c.translations[ident]['vi'],old.size,c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf','#edba3c','#17120b',maxlines=2,minimum=7)
    c.put(ident,new,'small-distance-label',d)
    # Preserve the original A button pixels when moving it to the Vietnamese
    # word order after the prompt's complete phrase.
    ident='FFF-IMG-1597';old,_=c.source(ident);icon=old.crop((80,0,110,30));prefix='xuất hiện thì nhấn nút'
    new=Image.new('RGBA',old.size)
    for px in range(23,7,-1):
        f=ImageFont.truetype(str(c.font),px);bb=f.getbbox(prefix,anchor='ls',stroke_width=1)
        total=f.getlength(prefix)+icon.width+5
        if total<=248 and bb[3]-bb[1]<=28:break
    x=(250-total)/2;draw=ImageDraw.Draw(new);draw.text((x,(30-(bb[3]-bb[1]))/2-bb[1]),prefix,font=f,anchor='ls',fill='#ffbb6b',stroke_width=1,stroke_fill='#211812')
    ix=round(x+f.getlength(prefix)+5);new.alpha_composite(icon,(ix,0))
    c.put(ident,new,'inline-original-A-button',dict(font_pixels=px,input_A_icon_preserved_at_native_size=True,native_icon_replaces_final_A=True))
    ident='FFF-IMG-1601';old,_=c.source(ident);new=old.copy()
    entries=[('Không cổ vũ',(161,36,239,59)),('Chọn',(42,59,95,86)),('Thôi',(174,59,249,86)),('Xác nhận',(349,56,399,88))]
    for text,box in entries:
        for y in range(box[1],box[3]):
            for x in range(box[0],box[2]):
                color=old.getpixel((162,y))if text=='Không cổ vũ'else old.getpixel((96+x%4,62+(y-62)%4))
                new.putpixel((x,y),color)
        im,_=caption(c,text,(box[2]-box[0],box[3]-box[1]),'#c5ddda','#38413e',2,True)
        new.alpha_composite(im,(box[0],box[1]))
    for box in [(24,60,41,81),(154,60,174,81),(328,60,349,81)]:assert new.crop(box).tobytes()==old.crop(box).tobytes()
    c.put(ident,new,'cheering-controls-caption',dict(two_empty_slots_and_input_icons_retained=True,caption_rectangles=[x[1]for x in entries]))
    # Text in the instructional thumbnails is retouched inside HUD fields.
    # These are not passed off as captures from a tested emulator session.
    shots={
      706:[('Ô Đồng đội',(2,0,69,19),'#333333'),('Ô Cửa hàng',(75,0,140,19),'#333333'),('Ô Kết bạn',(2,62,72,83),'#333333'),('Điểm kiểm tra',(75,62,140,83),'#333333')],
      1327:[('Bấm quá sớm!',(22,2,124,45),'#572398')],
      1335:[('Vật phẩm điểm',(3,0,138,22),'#464646'),('Vật phẩm tăng tốc',(3,63,138,85),'#464646')],
      1338:[('Thanh đo',(2,65,76,88),'#14110c')],1341:[('Đang chuẩn bị ảnh…',(8,20,132,66),'#999999')],
      1351:[('Hạng 2',(2,1,34,23),'#235e38')],
      1374:[('Wan',(8,38,60,54),'white'),('Poko',(80,38,137,54),'white'),('Konpoko',(45,99,100,117),'white')],
      1375:[('Wan',(84,52,136,69),'white')],1378:[('LỘC CỘC',(15,25,68,55),'#d4f5ff')],
      1388:[('Đôrêmon',(18,0,69,25),'#fff2cb'),('Siêu nhân Pacman',(18,27,69,53),'#fff2cb'),('Siêu nhân Pacman',(87,63,137,81),'white')]}
    for number,fields in shots.items():
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);new=old.copy()
        for text,box,bg in fields:plate(c,new,text,box,bg,'#28384f'if bg=='white'or bg.startswith('#fff')or bg=='#d4f5ff'else'white',True,4)
        c.put(ident,new,'retouched-instruction-thumbnail',dict(runtime_capture=False,
            caption_rectangles=[x[1]for x in fields],numeric_coins_meter_input_icons_and_art_outside_rectangles_retained=True))
    print(json.dumps(c.flush('CP026_FINAL_UI'),ensure_ascii=False))


if __name__=='__main__':main()

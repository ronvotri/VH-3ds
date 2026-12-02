"""Edit only explicit text fields of 3D texture atlases; preserve UV and mips."""
import argparse
import json
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from asset_pipeline import Candidate,text_image


def letters(c,text,size,fill='white',stroke='#161a25',lines=5,minimum=8):
    for f in [c.font,c.font.parent/'NotoSansCondensed-SemiBold.ttf',c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf']:
        try:return text_image(text,size,f,fill,stroke,maxlines=lines,minimum=minimum)
        except ValueError:continue
    raise ValueError('Model caption cannot fit '+text)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate)
    # Independent sound groups stay inside their original UV quadrants.
    grouped={49:[(0,0,128,128),(128,0,256,128)],
             52:[(0,0,256,128),(0,128,128,256),(128,128,256,256)],
             289:[(128,0,256,64),(128,64,256,128)]}
    for number,boxes in grouped.items():
        ident=f'FFF-MODEL-{number:04d}';old,_=c.source(ident);new=old.copy();parts=c.translations[ident]['vi'].split('／')
        assert len(parts)==len(boxes)
        for text,box in zip(parts,boxes):
            new.paste((0,0,0,0),box)
            fill,stroke=('#8c47d3','#23203b')if number==289 else('white','#080808')
            im,_=letters(c,text,(box[2]-box[0],box[3]-box[1]),fill,stroke)
            new.alpha_composite(im,(box[0],box[1]))
        c.put(ident,new,'model-atlas-text-groups',dict(physical_texture_windows=boxes,
            non_text_cloud_preserved=number==289,uv_and_animation_unchanged=True))
        if number==289:
            back=Image.open(c.out/'art-CP026/model-atlas-text-groups'/(ident+'-readback.png')).convert('RGBA')
            assert back.crop((0,0,128,128)).tobytes()==old.crop((0,0,128,128)).tobytes()
    ident='FFF-MODEL-0010';old,_=c.source(ident)
    new,d=letters(c,c.translations[ident]['vi'],old.size,'#c09eea','white',1)
    c.put(ident,new,'model-mip-chain-caption',d)
    # Book spine: keep the cover's 80 logo, cube illustration and page atlas.
    ident='FFF-MODEL-0087';old,_=c.source(ident);new=old.copy();box=(219,36,235,89)
    ImageDraw.Draw(new).rectangle((box[0],box[1],box[2]-1,box[3]-1),fill=old.getpixel((216,60)))
    im=Image.new('RGBA',(16,53));font=ImageFont.truetype(str(c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf'),7)
    words=['Bộ','sưu','tập','sự','kiện'];draw=ImageDraw.Draw(im)
    for i,word in enumerate(words):
        assert font.getlength(word)<=15
        draw.text((8,9+10*i),word,font=font,anchor='ms',fill='#dfc66e')
    d=dict(font_pixels=7,lines=words,native_small_spine_caption=True)
    new.alpha_composite(im,(box[0],box[1]));c.put(ident,new,'model-book-spine',dict(edit_rectangle=box,
        cover_80_logo_cube_and_pages_preserved=True,**d))
    ident='FFF-MODEL-0090';old,_=c.source(ident);new=old.copy();box=(3,0,31,63)
    ImageDraw.Draw(new).rectangle((3,0,30,62),fill=old.getpixel((29,31)))
    im,d=letters(c,c.translations[ident]['vi'],(28,63),'#22120e',old.getpixel((29,31)),4)
    new.alpha_composite(im,(3,0));c.put(ident,new,'model-talisman-label',dict(edit_rectangle=box,cord_and_other_faces_preserved=True,**d))
    ident='FFF-MODEL-0117';old,_=c.source(ident);new=old.copy()
    box=(5,27,166,117);arr=np.asarray(old);roi=arr[27:117,5:166]
    white=(roi[:,:,:3].min(axis=2)>175)&(roi[:,:,:3].max(axis=2)-roi[:,:,:3].min(axis=2)<60)
    mask=np.asarray(Image.fromarray(white.astype('uint8')*255).filter(ImageFilter.MaxFilter(5)))>0
    rgb=roi[:,:,:3].astype('int16');warm=(rgb[:,:,0]>210)&(rgb[:,:,1]>110)&(rgb[:,:,2]>100)&(rgb.max(axis=2)-rgb.min(axis=2)>60)
    choices=roi[warm];assert len(choices)>100
    values,counts=np.unique(choices,axis=0,return_counts=True);color=tuple(map(int,values[counts.argmax()]))
    for yy,xx in zip(*np.where(mask)):new.putpixel((5+int(xx),27+int(yy)),color)
    parts=c.translations[ident]['vi'].split('／');assert len(parts)==2
    im,d=letters(c,parts[0],(153,80),'white','#8a438e',3);new.alpha_composite(im,(9,31))
    new.paste(old.getpixel((252,124)),(176,0,256,128))
    im,_=letters(c,parts[1],(80,128),'#ffffe1','#25143c',3);new.alpha_composite(im,(176,0))
    c.put(ident,new,'model-race-arrow-and-goal',dict(arrow_text_rectangle=box,
        right_goal_rectangle=[176,0,256,128],original_arrow_geometry_and_UV_preserved=True,parts=parts,**d))
    # Goal caption in a complex building atlas. Reconstruct only white letter
    # pixels from the clean repeating door panels, retaining bars/architecture.
    ident='FFF-MODEL-0571';old,_=c.source(ident);new=old.copy();box=(24,56,188,108)
    # Replace the complete tilted caption footprint, including its pale rim,
    # from the same original repeating door panels; narrow color masks leave
    # anti-aliased Japanese stroke fragments behind.
    for y in range(49,108):
        for x in range(20,190):
            sample=x+192 if x<156 else x+128
            new.putpixel((x,y),old.getpixel((sample,y)))
    im,d=letters(c,c.translations[ident]['vi'],(164,52),'#e8edff','#a4b8ed',1)
    new.alpha_composite(im,(24,56));c.put(ident,new,'model-door-goal-caption',dict(edit_rectangle=box,
        background_restored_from_clean_repeating_door_panels=True,building_and_other_atlas_faces_preserved=True,**d))
    ident='FFF-MODEL-0348';old,_=c.source(ident);new=old.copy();box=(192,0,256,112)
    new.paste((0,0,0,0),box);im,d=letters(c,'TRƯỢT',(64,112),'#fff4d9','#19191a',4)
    new.alpha_composite(im,(192,0));c.put(ident,new,'model-dart-miss-caption',dict(edit_rectangle=box,
        numeric_values_F_and_teammate_icons_preserved=True,**d))
    back=Image.open(c.out/'art-CP026/model-dart-miss-caption'/(ident+'-readback.png')).convert('RGBA')
    assert back.crop((0,0,192,128)).tobytes()==old.crop((0,0,192,128)).tobytes()
    ident='FFF-MODEL-0617';old,_=c.source(ident);new=old.copy();box=(7,12,122,51)
    for y in range(12,51):
        for x in range(7,122):new.putpixel((x,y),old.getpixel((3,y)))
    im,d=letters(c,c.translations[ident]['vi'],(115,39),'white','#9d7e46',1)
    new.alpha_composite(im,(7,12));c.put(ident,new,'model-wooden-sample-caption',dict(edit_rectangle=box,
        wood_border_preserved=True,background_from_same_original_plank_rows=True,**d))
    # Stage banner: preserve its corner fixture and the unobstructed stars.
    ident='FFF-MODEL-0655';old,_=c.source(ident);new=old.copy()
    arr=np.asarray(old)
    for y in range(64):
        line=arr[y,34:256];rgb=line[:,:3].astype('int16')
        choices=line[(rgb.min(axis=1)>125)&(rgb.max(axis=1)-rgb.min(axis=1)<105)&(line[:,3]>230)]
        if len(choices)==0:continue
        values,counts=np.unique(choices,axis=0,return_counts=True);color=tuple(map(int,values[counts.argmax()]))
        ImageDraw.Draw(new).line((34,y,255,y),fill=color)
    for text,box,color in [('LIVESHOW',(37,0,194,32),'#ffaa20'),('CHAIEN',(67,30,232,64),'#108ef4')]:
        im,_=letters(c,text,(box[2]-box[0],box[3]-box[1]),color,'white',1)
        new.alpha_composite(im,(box[0],box[1]))
    ornaments=[(0,0,34,64),(194,3,207,17),(36,55,43,64),(249,0,256,8)]
    for box in ornaments:new.paste(old.crop(box),(box[0],box[1]))
    c.put(ident,new,'model-concert-banner',dict(lines=['LIVESHOW','CHAIEN'],unchanged_ornament_rectangles=ornaments,
        source_corner_fixture_and_stars_retained=True))
    print(json.dumps(c.flush('CP026_MODEL_ATLASES'),ensure_ascii=False))


if __name__=='__main__':main()

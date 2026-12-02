"""Reviewed mixed graphics: caption fields, character cards and manga balloons.

Each caption has an explicit edit rectangle. Native input icons, score fields,
faces, backgrounds outside the rectangle, resource dimensions and UV stay put.
"""
import argparse
import json
import collections
import numpy as np
from PIL import Image,ImageDraw
from asset_pipeline import Candidate,text_image,jsonout
from localize_buttons import erase_caption
from localize_manga_bubbles import interior,fit_polygon


def caption(c,text,size,fill='white',stroke='#18243a',lines=3):
    try:return text_image(text,size,c.font,fill,stroke,maxlines=lines)
    except ValueError:return text_image(text,size,c.font.parent/'NotoSansCondensed-SemiBold.ttf',fill,stroke,maxlines=lines)


def bubble(c,old,box,text):
    crop=old.crop(box);masks=interior(crop)
    if not masks:raise ValueError('Source balloon has a colored interior; needs a separate mask')
    mask=max(masks,key=lambda m:int(m.sum()))
    for font in [c.font,c.font.parent/'NotoSansCondensed-SemiBold.ttf',c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf']:
        try:ink,detail=fit_polygon(text,mask,font);break
        except ValueError:continue
    else:raise ValueError('Caption does not fit explicit balloon')
    crop.paste((255,255,255,255),(0,0,crop.width,crop.height),Image.fromarray(mask.astype('uint8')*255))
    crop.paste((0,0,0,255),(0,0,crop.width,crop.height),ink)
    return crop,detail


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate);pending=[]
    # Mixed manga panels: rectangles include only their actual speech balloons.
    panels={
      1617:[(370,39,423,132),(246,39,371,141),(150,39,250,120),(89,51,154,139)],
      1618:[(139,63,263,175)],1619:[(295,5,361,174)],
      1764:[(297,34,389,103),(149,34,257,108)],
      127:[(139,9,190,89),(59,0,142,61),(0,0,62,61)]}
    for number,boxes in panels.items():
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);new=old.copy();parts=c.translations[ident]['vi'].split('／')
        assert len(parts)==len(boxes),(ident,parts)
        details=[];mask=np.zeros((old.height,old.width),bool)
        try:
            for box,text in zip(boxes,parts):
                patch,d=bubble(c,old,box,text);new.paste(patch,(box[0],box[1]));details.append(d)
                mask[box[1]:box[3],box[0]:box[2]]=True
        except ValueError as e:pending.append(dict(id=ident,reason=str(e)));continue
        assert np.array_equal(np.asarray(old)[~mask],np.asarray(new)[~mask])
        c.put(ident,new,'manga-panel-balloons',dict(rectangles=boxes,parts=parts,fonts=details,
            illustration_outside_balloons_exact=True))
    # Add a clearly bounded name plate where the original card already puts
    # its Japanese name. Scores and the whole face area above y=76 stay exact.
    for number in range(1888,1902):
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);new=old.copy()
        score,name=c.translations[ident]['vi'].split('／');box=(24,76,104,116)
        draw=ImageDraw.Draw(new);draw.rounded_rectangle(box,radius=5,fill='white',outline='#0c4073',width=1)
        letters,d=caption(c,name,(76,36),'#073c6e','white',2)
        new.alpha_composite(letters,(26,78))
        assert old.crop((0,0,128,76)).tobytes()==new.crop((0,0,128,76)).tobytes()
        c.put(ident,new,'character-card-nameplate',dict(caption_rectangle=list(box),name=name,
            unchanged_score=score,face_and_score_pixels_above_y76_exact=True,**d))
        back=Image.open(c.out/'art-CP026/character-card-nameplate'/(ident+'-readback.png')).convert('RGBA')
        assert old.crop((0,0,128,76)).tobytes()==back.crop((0,0,128,76)).tobytes()
    # Colored paper name tags: refill the flat paper and widen its abstract
    # silhouette inside the existing 54x66 allocation, for horizontal Latin.
    for number in [867,868,870,871]:
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);arr=np.asarray(old)
        solid=arr[(arr[:,:,3]>240)&(arr[:,:,:3].max(axis=2)-arr[:,:,:3].min(axis=2)>35)]
        colors,counts=np.unique(solid,axis=0,return_counts=True);color=tuple(map(int,colors[counts.argmax()]))
        alpha=old.getchannel('A');bb=alpha.getbbox();alpha=alpha.crop(bb).resize((old.width,bb[3]-bb[1]))
        new=Image.new('RGBA',old.size);paper=Image.new('RGBA',alpha.size,color);paper.putalpha(alpha)
        new.alpha_composite(paper,(0,bb[1]))
        letters,d=caption(c,c.translations[ident]['vi'],(old.width-2,old.height-4),'#10121b',tuple(color[:3]),2)
        new.alpha_composite(letters,(1,2));c.put(ident,new,'paper-player-tag',dict(paper_only_inside_original_pane=True,**d))
    # Small character counters: preserve numeric values in a black round badge.
    for number in range(1853,1861):
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);name,digit=c.translations[ident]['vi'].rsplit(' ',1)
        new=Image.new('RGBA',old.size);ImageDraw.Draw(new).ellipse((0,0,31,31),fill='#080808')
        letters,d=caption(c,name+'\n'+digit,(30,28),'white','#080808',2)
        new.alpha_composite(letters,(1,2));c.put(ident,new,'character-number-badge',dict(numeric_value_preserved=digit,**d))
    # Speech/effect bubbles without character artwork, including model counters.
    for ident in ['FFF-IMG-0815','FFF-IMG-1869']+[f'FFF-MODEL-{n:04d}'for n in range(65,69)]:
        old,_=c.source(ident)
        try:new,d=bubble(c,old,(0,0,old.width,old.height),c.translations[ident]['vi'])
        except ValueError as e:pending.append(dict(id=ident,reason=str(e)));continue
        c.put(ident,new,'effect-bubble-caption',d)
    # Flat-colored abstract controls and headers, not illustration.
    fields={730:((6,0,90,22),'transparent'),731:((7,0,92,22),'transparent'),
      872:((73,4,186,28),'pill'),1126:((0,0,78,37),'transparent'),1134:((0,0,94,33),'transparent'),
      1410:((90,5,310,74),'column'),1411:((90,5,310,74),'column'),
      1551:((4,2,112,20),'pill'),1552:((4,2,112,20),'pill'),1553:((4,2,112,20),'pill'),
      1593:((105,15,300,77),'column'),2216:((2,1,82,27),'pill'),
      2292:((24,1,270,23),'pill'),2544:((0,0,128,32),'flat')}
    for number,(box,mode)in fields.items():
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);new=old.copy()
        if mode=='transparent':new.paste((0,0,0,0),box)
        elif mode=='pill':new=erase_caption(old,box)
        elif mode=='flat':ImageDraw.Draw(new).rectangle(box,fill=old.getpixel((0,0)))
        else:
            for y in range(box[1],box[3]):
                ImageDraw.Draw(new).line((box[0],y,box[2]-1,y),fill=old.getpixel((10,y)))
        try:letters,d=caption(c,c.translations[ident]['vi'],(box[2]-box[0],box[3]-box[1]),'white','#182338',3)
        except ValueError as e:pending.append(dict(id=ident,reason=str(e)));continue
        new.alpha_composite(letters,(box[0],box[1]))
        mask=np.ones((old.height,old.width),bool);mask[box[1]:box[3],box[0]:box[2]]=False
        assert np.array_equal(np.asarray(new)[mask],np.asarray(old)[mask])
        c.put(ident,new,'abstract-panel-caption',dict(caption_rectangle=list(box),all_pixels_outside_caption_exact=True,**d))
    # The publisher notice is text-only; translate the full notice, not just
    # its heading. Keep every sentence from the approved handoff.
    ident='FFF-IMG-2253';old,_=c.source(ident);parts=c.translations[ident]['vi'].split('／')
    new=Image.new('RGBA',old.size,old.getpixel((0,0)))
    heading,_=caption(c,parts[0],(380,32),'#b94b13','white',1);new.alpha_composite(heading,(10,4))
    body,d=caption(c,' '.join(parts[1:]),(368,194),'#242424',old.getpixel((0,0)),20)
    new.alpha_composite(body,(16,38));c.put(ident,new,'publisher-notice',dict(full_translation_preserved=True,**d))
    # Readable turn-order cards retain their striped card art outside captions.
    for number in [1947,1948]:
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);new=old.copy();parts=c.translations[ident]['vi'].split('／')
        for text,box in zip(parts,[(24,18,104,66),(24,82,104,118)]):
            ImageDraw.Draw(new).rounded_rectangle(box,radius=5,fill='white',outline='#427197',width=1)
            letters,_=caption(c,text,(box[2]-box[0]-4,box[3]-box[1]-4),'#174566','white',3)
            new.alpha_composite(letters,(box[0]+2,box[1]+2))
        c.put(ident,new,'turn-order-card',dict(caption_parts=parts,outer_card_art_unchanged=True))
    # Standalone comic effects use an abstract plate inside the old letter area.
    for number,box in [(1765,(141,43,212,99)),(1086,(59,119,109,185))]:
        ident=f'FFF-IMG-{number:04d}';old,_=c.source(ident);new=old.copy()
        ImageDraw.Draw(new).rounded_rectangle(box,radius=6,fill='white',outline='#613c7a',width=1)
        letters,d=caption(c,c.translations[ident]['vi'],(box[2]-box[0]-4,box[3]-box[1]-4),'#773483','white',5)
        new.alpha_composite(letters,(box[0]+2,box[1]+2));c.put(ident,new,'comic-effect-letter-area',dict(edit_rectangle=list(box),**d))
    print(json.dumps(c.flush('CP026_PANELS_CARDS'),ensure_ascii=False))
    jsonout(c.out/'CP026_PANELS_CARDS_DEFERRED.json',pending);print(json.dumps(dict(deferred=pending),ensure_ascii=False))


if __name__=='__main__':main()

"""Reviewed comic balloons and model sign/particle captions."""
import argparse,json
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from asset_pipeline import Candidate,jsonout
from localize_manga_bubbles import interior,fit_polygon
from localize_effect_groups import render,put

def bubble(c,old,new,text,mask):
    for f in [c.font,c.font.parent/'NotoSansCondensed-SemiBold.ttf',c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf']:
        try:ink,d=fit_polygon(text,mask,f,minimum=5,padding=0);break
        except ValueError:continue
    else:raise ValueError(text)
    new.paste('white',(0,0,old.width,old.height),Image.fromarray(mask.astype('uint8')*255));new.paste('black',(0,0,old.width,old.height),ink)
    return d

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate);nochange=[]
    ident='FFF-IMG-1085';old,_=c.source(ident);masks=interior(old);new=old.copy()
    small=[m for m in masks if 600<int(m.sum())<3000]
    assert len(small)==2;small.sort(key=lambda m:float(np.where(m)[1].mean()))
    parts=['Trót gọi thứ đáng sợ!','Áaaa! Tử thần sắt thép kìa!'];details=[]
    for text,mask in zip(parts,small):details.append(bubble(c,old,new,text,mask))
    put(c,ident,new,'／'.join(parts),'context-comic-dialogue',dict(parts=parts,source_left_balloon='恐ろしいものをよびだしちゃった',source_right_balloon='ワーッ 鉄の死神だー！',exterior_art_preserved=True,typesetting=details))
    ident='FFF-IMG-1763';old,_=c.source(ident);new=old.copy();masks=interior(old)
    candidates=[m for m in masks if 7000<int(m.sum())<9000];assert len(candidates)==1
    d=bubble(c,old,new,'Gâu gâu gâu!',candidates[0])
    # Restore only the old purple/black/white-letter footprint from adjacent
    # blue water. The raft, dog, mast, frame and other pixels stay unchanged.
    arr=np.asarray(old);rects=[(124,110,200,222),(192,146,292,230)]
    for box in rects:
        l,t,r,b=box;roi=arr[t:b,l:r];purple=(roi[:,:,2]>roi[:,:,0]*1.15)&(roi[:,:,1]<65)&(roi[:,:,0]<110)
        mask=np.asarray(Image.fromarray(purple.astype('uint8')*255).filter(ImageFilter.MaxFilter(9)))>0
        for yy,xx in zip(*np.where(mask)):
            y=t+int(yy);x=l+int(xx)
            # Nearest source blue-water sample along this row. Do not sample
            # the brown raft or letter's own purple ink.
            line=arr[y,120:392];blue=(line[:,2]>130)&(line[:,1]>75)&(line[:,1]<190)&(line[:,0]<140)
            xs=np.where(blue)[0]+120
            if len(xs):new.putpixel((x,y),old.getpixel((int(xs[np.argmin(abs(xs-x))]),y)))
        im,_=render(c,'ÀO',(r-l,b-t),'#5035bd','white');new.alpha_composite(im,(l,t))
    put(c,ident,new,'Gâu gâu gâu!／ÀO ÀO','context-comic-water-effect',dict(speech=d,effect_rectangles=rects,source_large_effect='ドォ',raft_dog_mast_and_frame_outside_effect_rectangles_preserved=True,water_under_removed_letters_reconstructed=True))
    ident='FFF-MODEL-0259';old,_=c.source(ident);new=old.copy();arr=np.asarray(old)
    assert old.size==(256,256)
    for y in range(7,35):
        color=tuple(map(int,np.median(arr[y,57:77],axis=0)))
        ImageDraw.Draw(new).line((78,y,192,y),fill=color)
    # Keep the literal proper name 全○連, including its authored circle.
    proper=old.crop((82,8,145,34));new.paste(proper,(125,8))
    im,d=render(c,'TÒA NHÀ',(65,28),'#5a491c','#b3a45f');new.alpha_composite(im,(58,7))
    put(c,ident,new,'Tòa nhà 全○連','context-building-proper-name',dict(proper_name_retained_as_authored='全○連',proper_name_source_rectangle=[82,8,145,34],proper_name_destination=[125,8],Japanese_generic_suffix_replaced=True,**d))
    ident='FFF-MODEL-0451';old,_=c.source(ident);new=old.copy();assert old.size==(128,32)
    for text,box in [('VỤT',(0,0,32,32)),('VỤT!',(32,0,64,32))]:
        new.paste((0,0,0,0),box);im,_=render(c,text,(32,32),'white','black');new.alpha_composite(im,(box[0],box[1]))
    put(c,ident,new,'VỤT VỤT!','context-running-particle',dict(source='ササッ',two_speed_letters_localized=True,dust_puffs_right_half_preserved=True))
    back=Image.open(c.out/'art-CP026/context-running-particle'/(ident+'-readback.png')).convert('RGBA')
    assert back.crop((64,0,128,32)).tobytes()==old.crop((64,0,128,32)).tobytes()
    # Inspection of the full native atlas disproves the handoff's speculative
    # fire-hydrant transcription. It contains only the numeral 2112 and art.
    for ident in ['FFF-MODEL-0217','FFF-MODEL-0241']:
        old,_=c.source(ident);nochange.append(dict(id=ident,decision='KEEP_NUMERAL_AND_ART',visible_text='2112',reason='Native atlas contains no legible 消火栓 inscription; do not invent one',source_pixel_sha256=__import__('hashlib').sha256(old.tobytes()).hexdigest()))
    print(json.dumps(c.flush('CP027_COMIC_MODEL'),ensure_ascii=False));jsonout(c.out/'CP027_NO_CHANGE_REVIEW.json',nochange)

if __name__=='__main__':main()

"""Last reviewed main-game illustration captions and explicit keep decisions."""
import argparse,json
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from asset_pipeline import Candidate,jsonout,sha
from localize_manual_approved import label
from localize_effect_groups import put

def project(image,quad,size):
    # Solve destination -> source projective coordinates; mask the original
    # plane. No pixels outside the authored board polygon are replaced.
    w,h=image.size;src=[(0,0),(w-1,0),(w-1,h-1),(0,h-1)];A=[];B=[]
    for (x,y),(u,v)in zip(quad,src):
        A.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]);B.extend([u,v])
    coef=np.linalg.solve(np.asarray(A,float),np.asarray(B,float))
    out=image.transform(size,Image.Transform.PERSPECTIVE,coef,Image.Resampling.BICUBIC)
    mask=Image.new('L',size);ImageDraw.Draw(mask).polygon(quad,fill=255);out.putalpha(mask);return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate);reviews=[]
    main={r['id']:r['vi']for r in __import__('asset_pipeline').jl(c.project/'integration/handoff-CP024/KET_QUA_MAIN/CONSOLIDATED_MAIN.jsonl')}
    ident='FFF-IMG-0709';old,_=c.source(ident);new=old.copy()
    key='FFF-JPN::/data/talk/text/BGEVehicleCustomBefor.btxt#00000'
    text=main[key].replace('{C0}','11').replace('\n',' ')
    label(c,new,'Dobinson',(8,48,43,59),'#95e9ef');d=label(c,new,text,(9,57,131,77),'white')
    put(c,ident,new,'Dobinson／'+text,'context-exact-dialogue-table-match',dict(canonical_reference=key,original_numeric_argument='11',full_translation_preserved=True,caption_rectangle=[9,57,131,77],**d))
    ident='FFF-IMG-1331';old,_=c.source(ident);new=old.copy();arr=np.asarray(old);l,t,r,b=2,12,65,55
    roi=arr[t:b,l:r];purple=(roi[:,:,2].astype('int16')-roi[:,:,0]>28)&(roi[:,:,2].astype('int16')-roi[:,:,1]>45)&(roi[:,:,0]>75)
    mask=np.asarray(Image.fromarray(purple.astype('uint8')*255).filter(ImageFilter.MaxFilter(5)))>0
    for yy,xx in zip(*np.where(mask)):
        y=t+int(yy);x=l+int(xx)
        if 27<=x<56 and y>=44:continue
        line=arr[y,:65];rgb=line[:,:3].astype('int16');ok=(rgb[:,0]>100)&(rgb[:,1]<125)&(abs(rgb[:,0]-rgb[:,2])<30)
        if ok.any():new.putpixel((x,y),tuple(map(int,np.median(line[ok],axis=0))))
    # New scream is confined above the helmet, retaining the face/card/figure.
    im=Image.new('RGBA',(59,31));label(c,im,'ÁÁÁ!',(0,0,59,31),'#9955a5');new.alpha_composite(im,(3,13))
    put(c,ident,new,'ÁÁÁ!','context-scream-effect',dict(source='ギャ〜',caption_rectangle=[3,13,62,44],character_face_and_card_retained=True))
    ident='FFF-IMG-2154';old,_=c.source(ident);new=old.copy()
    boards=[('ĐỒ CHƠI',[(14,236),(89,220),(91,243),(16,260)],(165,38),'#c77c39'),('Tiệm manju',[(108,229),(162,218),(162,231),(109,242)],(165,38),'#b47a42')]
    for text,quad,size,bg in boards:
        sign=Image.new('RGBA',size,bg);label(c,sign,text,(2,1,size[0]-2,size[1]-1),bg)
        warped=project(sign,quad,old.size);new.alpha_composite(warped)
    put(c,ident,new,'Đồ chơi／Tiệm manju','context-perspective-shop-caption',dict(sign_planes=[x[1]for x in boards],buildings_and_camera_outside_signs_preserved=True))
    ident='FFF-IMG-2501';old,_=c.source(ident);new=old.copy()
    label(c,new,'ĐỒ CHƠI',(17,116,45,126),'#c77c39');label(c,new,'Tiệm manju',(61,109,91,120),'#b47a42')
    put(c,ident,new,'Đồ chơi／Tiệm manju','context-zoom-card-shop-caption',dict(only_lower_zoom_caption_fields_changed=True))
    # Keep non-language artwork and source technical guide pictures explicitly;
    # these decisions are not counted as translated images.
    decisions={169:('UNBOUND_LAYOUT_GUIDE','Owning CLYT has no pic1 texture-window reference to base.bclim; preserve technical guide'),
255:('UNBOUND_LAYOUT_GUIDE','Owning CLYT has no pic1 texture-window reference to eventillust_UIguide.bclim; preserve technical guide'),
253:('NO_LEGIBLE_WORDS','Building facade illustration; no legible caption in native image'),
507:('NO_LEGIBLE_WORDS','Monochrome foliage/dust drawing, no readable linguistic inscription'),
759:('DECORATIVE_PATTERN','Repeated comic motion/background marks; no sentence'),
1356:('NO_LEGIBLE_WORDS','Running characters, court and numeric HUD; no readable Japanese caption'),
1360:('PICTOGRAMS','Cup/animal pictures; no caption'),
2152:('ENVIRONMENT_ART','Futuristic buildings; minute environmental marks are not readable words'),
2153:('ENVIRONMENT_ART','Town buildings/windows/foliage; no legible caption'),
2309:('ENVIRONMENT_ART','Planet-city overview without legible caption'),
2310:('ENVIRONMENT_ART','Town overview without legible caption'),
2311:('ENVIRONMENT_ART','Town overview without legible caption'),
2335:('LOW_RES_ENVIRONMENT_ART','Night-town overview; subpixel signage kept as illustration, interactive model signs separately localized'),
2424:('ENVIRONMENT_ART','Small planet-city card without legible caption'),
2425:('ENVIRONMENT_ART','Small town card without legible caption'),
2499:('ENVIRONMENT_ART','Planet-city card/closeups without legible caption'),
2500:('ENVIRONMENT_ART','Town card/closeups without legible caption')}
    from layout_uv import windows
    for n,(decision,reason)in decisions.items():
        ident=f'FFF-IMG-{n:04d}';im,_=c.source(ident);entry=dict(id=ident,decision=decision,reason=reason,source_pixels_sha256=sha(im.tobytes()),binary_modified=False)
        if n in {169,255}:
            ref=c.sources[ident]['references'][0];bindings=windows((c.project/'local-original/romfs'/ref['container'].lstrip('/')).read_bytes(),ref['member'],im.width,im.height);assert not bindings;entry['owning_layout_pic1_bindings']=[]
        reviews.append(entry)
    ident='FFF-MODEL-0098';im,_=c.source(ident);reviews.append(dict(id=ident,decision='KEEP_LOGO_DATE_AND_ART',reason='80 anniversary mark, date/copyright microprint and acorn illustration; no legible Japanese prose',source_pixels_sha256=sha(im.tobytes()),binary_modified=False))
    print(json.dumps(c.flush('CP027_FINAL_ILLUSTRATIONS'),ensure_ascii=False));jsonout(c.out/'CP027_ART_KEEP_REVIEW.json',reviews)

if __name__=='__main__':main()

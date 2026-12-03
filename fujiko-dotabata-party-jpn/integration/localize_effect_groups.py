"""Context-resolved native effect groups; no executable/layout/animation edits."""
import argparse,json
import numpy as np
from PIL import Image,ImageDraw
from asset_pipeline import Candidate,text_image
from localize_manga_bubbles import interior,fit_polygon

# Chunks follow the original named panes, not arbitrary file sorting.
FX={28:('TA','#ff737d','black','Jajan'),29:('DA!','#ff737d','black','Jajan'),
335:('RẦM','white','black','event023'),336:('!','white','black','event023'),
572:('BÍ','white','black','pi-n-po-o-nn'),566:('P','white','black','pi-n-po-o-nn'),
573:('BO','white','black','pi-n-po-o-nn'),571:('O','white','black','pi-n-po-o-nn'),567:('NG','white','black','pi-n-po-o-nn'),
604:('KHỤ','white','black','cough-retch'),603:('KHỤ','white','black','cough-retch'),601:('ỌE','white','black','cough-retch'),602:('~','white','black','cough-retch'),
1033:('TA','#ffb06c','black','SubcharaGet'),1035:('DA!','#ffb06c','black','SubcharaGet'),
1118:('LẠCH','#ffb6cc','black','Gacha'),1132:('CẠCH!','#ffb6cc','black','Gacha'),
1072:('–','white','black','TurnStart-player-separator'),
1252:('CH','#efad33','#69431e','congratulations'),1251:('ÚC','#efad33','#69431e','congratulations'),
1248:('MỪ','#efad33','#69431e','congratulations'),1255:('NG','#efad33','#69431e','congratulations'),1256:('!','#efad33','#69431e','congratulations'),
1257:('VÔ','#efad33','#69431e','winner'),1254:('ĐỊCH','#efad33','#69431e','winner')}

def render(c,text,size,fill,outline):
    options=[]
    for face in [c.font,c.font.parent/'NotoSansCondensed-SemiBold.ttf',c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf']:
        try:
            im,d=text_image(text,size,face,fill,outline,maxlines=2,minimum=7)
            d['font_face']=face.name;options.append((im,d))
        except ValueError:continue
    if not options:raise ValueError(text)
    return max(options,key=lambda x:x[1]['font_pixels'])

def put(c,ident,new,text,method,details):
    c.translations[ident]={**c.translations[ident],'vi':text}
    c.put(ident,new,method,details)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate)
    for n,(text,fill,outline,group)in FX.items():
        ident=f'FFF-IMG-{n:04d}';old,_=c.source(ident);box=old.getbbox();assert box
        im,d=render(c,text,(box[2]-box[0],box[3]-box[1]),fill,outline)
        new=Image.new('RGBA',old.size);new.alpha_composite(im,(box[0],box[1]))
        put(c,ident,new,text,'context-effect-chunk',dict(original_ink_rectangle=box,group=group,original_panes_UV_animation_and_native_allocation_unchanged=True,**d))
    # Japanese rank suffix sits after the original numeral. Retain the numeral
    # as the universal rank indicator; do not turn it into incorrect "1 Hạng".
    ident='FFF-IMG-1250';old,_=c.source(ident)
    put(c,ident,Image.new('RGBA',old.size),'','numeric-rank-suffix',dict(rank_numeral_preserved_in_its_own_resource=True,source_suffix_removed=True,reason='Rank numeral retained; Japanese suffix not meaningful in Vietnamese order'))
    # The two connected comic bursts are separate semantic phrases.
    ident='FFF-IMG-0113';old,_=c.source(ident);masks=interior(old);assert len(masks)==2
    masks.sort(key=lambda m:float(np.where(m)[1].mean()),reverse=True);new=old.copy()
    for text,mask in zip(['Làm được','rồi!!'],masks):
        ink,d=fit_polygon(text,mask,c.font.parent/'NotoSansCondensed-SemiBold.ttf')
        new.paste('white',(0,0,old.width,old.height),Image.fromarray(mask.astype('uint8')*255))
        new.paste('black',(0,0,old.width,old.height),ink)
    put(c,ident,new,'Làm được rồi!!','context-comic-bursts',dict(parts=['Làm được','rồi!!'],original_borders_retained=True))
    # Existing canonical CollectionText #00026 identifies the same Lion Mask.
    ident='FFF-IMG-0374';old,_=c.source(ident);masks=interior(old);assert len(masks)==1
    text=c.translations[ident]['vi'];mask=masks[0]
    ink,d=fit_polygon(text,mask,c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf',minimum=7,padding=1)
    new=old.copy();new.paste('white',(0,0,old.width,old.height),Image.fromarray(mask.astype('uint8')*255));new.paste('black',(0,0,old.width,old.height),ink)
    put(c,ident,new,text,'context-canonical-character-name',dict(canonical_reference='CollectionText.btxt#00026',**d))
    for n,text in [(14,'RẦM'),(15,'!'),(17,'TA'),(18,'DA'),(19,'AA!')]:
        ident=f'FFF-MODEL-{n:04d}';old,_=c.source(ident);box=old.getbbox();assert box
        fill,outline=('#ffe400','black')if n<17 else('#ff792f','white')
        im,d=render(c,text,(box[2]-box[0],box[3]-box[1]),fill,outline);new=Image.new('RGBA',old.size);new.alpha_composite(im,(box[0],box[1]))
        put(c,ident,new,text,'context-model-effect-group',dict(group='RẦM!'if n<17 else'TA-DAAA!',UV_geometry_and_mip_dimensions_unchanged=True,**d))
    print(json.dumps(c.flush('CP027_EFFECT_GROUPS'),ensure_ascii=False))

if __name__=='__main__':main()

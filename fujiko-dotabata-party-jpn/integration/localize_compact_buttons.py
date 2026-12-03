"""Runtime-observed confirmation pills: one line, original icon and geometry."""
import argparse,json
import numpy as np
from asset_pipeline import Candidate,text_image
from localize_buttons import OPS,erase_caption

IDS=[735,1177,2213,2395,2457,2458]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate)
    for n in IDS:
        ident=f'FFF-IMG-{n:04d}';old,_=c.source(ident);box,_,icon=OPS[n]
        text=c.translations[ident]['vi'];assert text=='Xác nhận'
        # Prefer the standard face when equally legible; do not alter CFNTs.
        options=[]
        for face in [c.font,c.font.parent/'NotoSansCondensed-SemiBold.ttf',c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf']:
            try:
                ink,detail=text_image(text,(box[2]-box[0],box[3]-box[1]),face,'white','black',maxlines=1,minimum=7)
                detail['font_face']=face.name;options.append((ink,detail))
            except ValueError:continue
        assert options,ident
        ink,detail=max(options,key=lambda x:x[1]['font_pixels'])
        assert detail['lines']==[text]
        new=erase_caption(old,(box[0],0,box[2],box[3]));new.alpha_composite(ink,(box[0],box[1]))
        outside=np.ones((old.height,old.width),bool);outside[:box[3],box[0]:box[2]]=False
        assert np.array_equal(np.asarray(old)[outside],np.asarray(new)[outside])
        assert old.crop(icon).tobytes()==new.crop(icon).tobytes()
        c.put(ident,new,'single-line-confirm-button',dict(caption_rectangle=list(box),input_icon_rectangle=list(icon),input_icon_and_pixels_outside_caption_exact=True,fill='#ffffff',outline='#000000',outline_native_pixels=1,style='white_black_outline',**detail))
    print(json.dumps(c.flush('CP027_COMPACT_BUTTONS'),ensure_ascii=False))

if __name__=='__main__':main()

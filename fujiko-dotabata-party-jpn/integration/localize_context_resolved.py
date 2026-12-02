"""Explicit context resolution for the three-piece Other Menu prompt."""
import argparse,json
from asset_pipeline import Candidate,text_image,jsonout
from layout_uv import windows
from localize_atlas_strips import stitch

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate)
    ident='FFF-IMG-0803';old,_=c.source(ident);ref=c.sources[ident]['references'][0]
    m=windows((c.project/'local-original/romfs'/ref['container'].lstrip('/')).read_bytes(),ref['member'],old.width,old.height)
    rects=sorted(set(tuple(x['rectangle'])for x in m),key=lambda b:(b[1],b[0]))
    assert rects==[(0,0,128,32),(0,32,128,64),(0,64,128,96)]
    proofs=c.out/'art-CP026/uv-proofs';proofs.mkdir(parents=True,exist_ok=True)
    stitch(old,rects).save(proofs/(ident+'-source-joined.png'))
    source='なかまを見たいプレイヤーを選んでください'
    vi='Chọn người chơi để xem đồng đội.'
    joined,d=text_image(vi,(384,32),c.font,'white','#303030',maxlines=1)
    new=old.copy()
    for i,box in enumerate(rects):new.paste(joined.crop((i*128,0,(i+1)*128,32)),(box[0],box[1]))
    c.translations[ident]={**c.translations[ident],'vi':vi}
    c.put(ident,new,'context-resolved-UV-prompt',dict(full_source_recovered=source,context='OtherMenu_00 textL/text_00/textR',physical_texture_windows=rects,layout_and_animation_unchanged=True,**d))
    print(json.dumps(c.flush('CP026_CONTEXT_RESOLVED'),ensure_ascii=False))

if __name__=='__main__':main()

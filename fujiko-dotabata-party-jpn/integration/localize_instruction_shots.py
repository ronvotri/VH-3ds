"""Native instruction photographs with bounded Vietnamese captions.

Retouched illustrations, never claimed emulator captures. Preserve numerical
HUD, input symbols, character artwork outside caption fields and outer frames.
"""
import argparse,json
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from asset_pipeline import Candidate,jsonout
from localize_manual_approved import label
from localize_manga_bubbles import interior,fit_polygon
from localize_effect_groups import render,put

F={
700:[('Nhận!',(72,0,102,37),'#c2d1b9'),('Về',(0,76,10,84),'#296baf')],
702:[('Nhận đồng đội lấp lánh!',(25,1,113,13),'#f2bad4'),('Nôbita',(62,18,86,25),'#304d9a'),('TA-DA!',(36,43,120,66),'#caa66b')],
703:[('Đồng đội lấp lánh',(49,0,111,15),'#272e38'),('Nâng cấp xúc xắc!',(27,59,138,75),'#536483')],
704:[('Hỗ trợ',(1,14,37,35),'#ef8dc2'),('Xúc xắc +2',(39,5,122,32),'#faf9e8'),('Phản đòn!',(68,45,120,59),'#e97878')],
711:[('Bọt đẩy lùi',(45,76,89,84),'#db534e')],
712:[('Thông tin đồng đội',(27,25,96,34),'#38c5f6'),('Hướng dẫn',(27,38,96,47),'#38c5f6'),('Lưu và tạm dừng',(27,51,96,60),'#38c5f6'),('Về',(0,76,12,84),'#296baf'),('OK',(121,76,131,84),'#d94a42')],
1318:[('Bọt đẩy lùi',(45,76,89,84),'#db534e')],
1319:[('Bọt đẩy lùi',(50,21,118,43),'#d1a0f5')],
1320:[('Bọt đẩy lùi',(22,77,71,84),'#db534e')],
1322:[('VÚT!',(27,0,66,28),'#cfab67')],
1325:[('ẦM!',(24,15,53,36),'#cfe6d2')],
1326:[('Đôrêmon',(18,10,56,23),'#4ecfea'),('Pacman',(88,10,128,23),'#e96ab3'),('Bạn cổ vũ cho ai?',(37,59,108,70),'#4d625d'),('Không',(56,70,75,80),'#417784')],
1355:[('VỤT',(25,29,49,41),'#61cc51'),('VỤT',(3,57,39,75),'#61cc51'),('ĐÍCH',(83,35,127,57),'#294c7b')],
1357:[('VÚT!',(1,29,37,55),'#c4e6f0')],
1359:[('Mở nắp',(61,76,98,84),'#42403d')],
1371:[('1/3 câu',(57,0,88,11),'#f0d3d7'),('Toppi',(8,46,36,53),'#f7fff6'),('Chamy',(104,46,132,53),'#fff3f4'),('Ponchi',(99,75,127,82),'#fff8ca')],
1372:[('1/3 câu',(57,0,88,11),'#f0d3d7'),('Toppi',(8,46,36,53),'#f7fff6'),('Chamy',(104,46,132,53),'#fff3f4'),('Ponchi',(99,75,127,82),'#fff8ca')],
1373:[('1/3 câu',(57,0,88,11),'#f0d3d7'),('Toppi',(8,46,36,53),'#f7fff6'),('Chamy',(104,46,132,53),'#fff3f4'),('Ponchi',(99,75,127,82),'#fff8ca')],
1377:[('TA-DAAA!',(43,2,105,21),'#bbe1ee')],
1379:[('Làm đầu nào!',(6,0,105,14),'#c9e6ed'),('Lăn quả cầu tuyết lớn để làm đầu!',(6,15,113,27),'#c9e6ed')],
1385:[('2/3 lượt',(55,0,88,11),'#ffc17f'),('Đôrêmon',(11,29,36,35),'#368ab9'),('Pacman',(12,40,36,50),'#368ab9'),('Chaien',(110,29,139,36),'#fff3b5'),('21Emon',(110,40,139,50),'#fff3b5')],
1386:[('2/3 lượt',(55,0,88,11),'#ffc17f'),('Đôrêmon',(11,29,36,35),'#368ab9'),('Pacman',(12,40,36,50),'#368ab9'),('Chaien',(110,29,139,36),'#fff3b5'),('21Emon',(110,40,139,50),'#fff3b5')],
1702:[('Hạng 1',(5,4,62,49),'#4c6b3a')],
2355:[('1/3 lượt',(49,1,84,12),'#e8bfd7')],
2356:[('Hạng 2',(4,3,24,24),'#57703a')],
}
for n in [710,1403,1404,1405,1408]:
    F[n]=[('Liveshow Chaien',(37,0,108,15),'#acdd77')]
    if n in [710,1403,1405]:F[n].append(('RẦM',(86,29,140,62),'#c7d274'))

PAIRS={2349:1318,2350:1325,2358:1359,2361:1371,2362:1377,2364:1385,2367:1403}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate);edited={}
    for n,fields in F.items():
        ident=f'FFF-IMG-{n:04d}';old,_=c.source(ident);new=old.copy();details=[]
        for text,box,bg in fields:details.append(dict(text=text,rectangle=box,**label(c,new,text,box,bg)))
        edited[n]=new
        put(c,ident,new,'／'.join(x[0]for x in fields),'context-instruction-captions',dict(runtime_capture=False,caption_fields=details,numerical_HUD_and_art_outside_fields_retained=True))
    for n,base in PAIRS.items():
        ident=f'FFF-IMG-{n:04d}';old,_=c.source(ident);assert old.size==(128,88)
        new=old.copy();details=[];changed=np.zeros((old.height,old.width),bool)
        for text,box,bg in F[base]:
            # Apply the same semantic field to THIS original framed picture.
            # Never transplant a second screenshot's scores, pose or state.
            l,t,r,b=box
            target=(4+round(l*120/140),4+round(t*80/84),4+round(r*120/140),4+round(b*80/84))
            if target[3]-target[1]<7:
                extra=7-(target[3]-target[1]);target=(target[0],max(4,target[1]-extra//2),target[2],min(84,target[3]+extra-extra//2))
            d=label(c,new,text,target,bg);details.append(dict(text=text,rectangle=target,**d))
            changed[target[1]:target[3],target[0]:target[2]]=True
        assert np.array_equal(np.asarray(old)[~changed],np.asarray(new)[~changed])
        put(c,ident,new,'／'.join(x[0]for x in F[base]),'context-framed-instruction',dict(runtime_capture=False,semantic_field_reference=f'FFF-IMG-{base:04d}',source_scene_not_replaced=True,native_frame_and_pixels_outside_caption_fields_exact=True,caption_fields=details))
    # Canonical incantation is given in CollectionText #00129; this is not a
    # generic movement sound. Correct the tentative Vút draft consistently.
    for n in [261,263]:
        ident=f'FFF-IMG-{n:04d}';old,_=c.source(ident);new=old.copy();masks=interior(old)
        mask=next(m for m in masks if 1200<int(m.sum())<1500)
        options=[]
        for f in [c.font,c.font.parent/'NotoSansCondensed-SemiBold.ttf',c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf']:
            try:options.append(fit_polygon('Suppappa!!',mask,f,minimum=5,padding=0))
            except ValueError:continue
        if not options:raise ValueError(ident)
        ink,d=max(options,key=lambda x:x[1]['font_pixels']);new.paste('white',(0,0,old.width,old.height),Image.fromarray(mask.astype('uint8')*255));new.paste('black',(0,0,old.width,old.height),ink)
        put(c,ident,new,'Suppappa!!','context-canonical-incantation',dict(canonical_reference='CollectionText.btxt#00129',source='スッパッパッ!!',**d))
    ident='FFF-IMG-0292';old,_=c.source(ident);new,d=render(c,'Phụt phụt!',old.size,'white','black')
    put(c,ident,new,'Phụt phụt!','context-comic-flight-sound',dict(context='eventillust_020: airborne characters with repeated exhaust puffs',tentative_electronic_beep_corrected=True,**d))
    print(json.dumps(c.flush('CP027_INSTRUCTION_SHOTS'),ensure_ascii=False))

if __name__=='__main__':main()

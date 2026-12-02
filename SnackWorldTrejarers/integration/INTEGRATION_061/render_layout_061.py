"""Static layout examples drawn from the actual approved XF glyph bitmaps."""
from pathlib import Path
import sys,json,re
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'tools-real'))
from xf_audit import maps
from build_font_candidate import xpck_parts
from imgc_rgb5551 import decode_xi
from layout_061 import text_width,TAG
OUT=R/'full-061'

def main():
    b=(R/'font-be-056/base/fnt/ft_nrm.xf').read_bytes();model=maps(b)['maps']['large_unicode'];_,parts=xpck_parts(b)
    atlas,_=decode_xi(next(p for _,p in parts if p[:4]==b'IMGC'))
    def put(im,s,x,y,color=(35,35,35)):
        s=TAG.sub('',s)
        for c in s:
            g=model.get(ord(c))
            if g is None:x+=12;continue
            adv,channel,gx,gy,dx,dy,w,h=g
            if w and h:
                mask=Image.fromarray(((((atlas[gy:gy+h,gx:gx+w]>>[11,6,1][channel])&31)*255)//31).astype('uint8'))
                im.paste(color,(x+dx,y+dy,x+dx+w,y+dy+h),mask)
            x+=adv
    edits=json.loads((OUT/'TEXT_EDITS.json').read_text(encoding='utf8'))
    examples=[next(e for e in edits if 'Đây có thể là hóa thân' in e['before']),next(e for e in edits if 'Chưa kể thế giới' in e['before']),next(e for e in edits if e['before']=='Cậu chăm sóc tớ suốt à?'),next(e for e in edits if 'Hỡi những người trẻ lang thang' in e['before'])]
    sheet=Image.new('RGB',(840,4*286),(225,225,225));draw=ImageDraw.Draw(sheet)
    label=ImageFont.truetype(str(R/'font-source/BeVietnamPro-SemiBold.ttf'),13)
    for row,e in enumerate(examples):
        for col,key in enumerate(['before','after']):
            im=Image.new('RGB',(400,240),(76,94,104));d=ImageDraw.Draw(im);text=e[key].split('<PG>')[0]
            if e['category']=='intro':
                im=Image.new('RGB',(320,240),(30,38,45));d=ImageDraw.Draw(im)
                lines=text.split('\\n');y=174
                for line in lines:
                    x=round((320-text_width(line,model))/2)
                    for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:put(im,line,x+dx,y+dy,(0,0,0))
                    put(im,line,x,y,(255,255,255));y+=18
                frame=Image.new('RGB',(400,240),(76,94,104));frame.paste(im,(40,0));im=frame
            elif e['category']=='choice':
                d.rounded_rectangle((10,65,160,155),radius=8,fill=(235,250,253),outline=(40,55,60),width=2)
                for j,line in enumerate(text.split('\\n')):put(im,line,23,85+j*16)
                d.rounded_rectangle((205,65,385,155),radius=8,fill=(235,250,253),outline=(40,55,60),width=2)
                put(im,'Cậu cười gì vậy?',218,94)
            else:
                d.rounded_rectangle((62,58,318,167),radius=8,fill=(237,248,247),outline=(30,40,45),width=2)
                d.rectangle((66,49,190,72),fill=(20,28,34))
                put(im,'Major Mango' if row==0 else 'Nhà vua',70,51,(255,255,255))
                for j,line in enumerate(text.split('\\n')):put(im,line,74,64+j*16)
            x=10+col*420;y=row*286
            draw.text((x,y+3),('CP060' if col==0 else 'CP061 - giữ nguyên font'),font=label,fill=(20,20,20))
            sheet.paste(im,(x,y+28))
    draw.text((12,4*286-16),'Mô phỏng tĩnh từ glyph thật; chưa phải ảnh kiểm thử trong game.',font=label,fill=(25,25,25))
    sheet.save(OUT/'LAYOUT_PREVIEW.png')
    print('Static native-glyph comparison rendered')
if __name__=='__main__':main()

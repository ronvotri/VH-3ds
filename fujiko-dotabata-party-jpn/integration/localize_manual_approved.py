"""Retouch the 20 approved manual screenshots in private content only.

These files are not put in Luma: the separate manual CFA/font path remains
unverified. Caption rectangles preserve surrounding instruction illustration.
"""
import argparse,json
from PIL import Image,ImageDraw,ImageFont,ImageColor
from asset_pipeline import Candidate,text_image,wrap_words
from localize_manga_bubbles import interior,fit_polygon

# Caption text/rectangle/background, reviewed at the original screenshot size.
FIELDS={
1:[('Menu Khác',(0,0,128,9),'#245ab4'),('Thông tin đồng đội',(26,22,85,32),'#31c5f4'),('Hướng dẫn',(27,33,85,42),'#31c5f4'),('Lưu và tạm dừng',(27,46,87,54),'#31c5f4')],
7:[('Menu Khác',(0,0,128,9),'#245ab4'),('Thông tin đồng đội',(26,22,85,32),'#31c5f4'),('Hướng dẫn',(27,33,85,42),'#31c5f4'),('Lưu và tạm dừng',(27,46,87,54),'#31c5f4')],
4:[('Đồng đội lấp lánh',(38,0,119,17),'#475261'),('Nhận!',(38,28,70,48),'#7f8999'),('Nâng cấp xúc xắc!',(30,62,147,80),'#61707d')],
6:[('Điều khiển rào chắn đường sắt, đổi trạng thái các rào chắn đang đóng.',(11,57,145,79),'white')],
9:[('Hỗ trợ',(1,42,32,54),'#ef6aa9'),('Xúc xắc +2',(37,22,112,43),'white')],
11:[('Hoàn thành!',(46,9,93,25),'#f0c657'),('Combo Đôrêmon',(37,52,110,64),'#f5bc34')],
19:[('Nhận được 100 xu C! Có thể dùng trong Bộ sưu tập.',(26,39,122,65),'white')],
20:[('Nhận được 5 xu C! Có thể dùng trong Bộ sưu tập.',(26,39,122,65),'white')],
35:[('Hãy chọn nhóm',(0,0,128,9),'#245ab4'),('Tạo nhóm mới',(9,16,60,39),'#fff0ec'),('Tạo nhóm mới',(66,16,118,39),'#dddddd'),('Tạo nhóm mới',(9,43,60,67),'#dddddd'),('Tạo nhóm mới',(66,43,118,67),'#dddddd')],
38:[('Số xu đã nạp',(10,23,55,36),'#2855d9'),('1 lượt C×10',(60,21,102,35),'#b6d4fb'),('Tỷ lệ nhận món mới',(106,42,146,58),'#ffdb35'),('Quay thưởng',(106,79,140,88),'#e34c25')],
41:[('Vô địch giải đấu gồm 3 trận!',(8,0,206,14),'#f18788'),('Dotabata Party',(58,51,103,70),'#fff4ad'),('Party tự do',(110,25,151,47),'white'),('Minigame',(26,73,72,86),'#f0ffe8'),('Bộ sưu tập',(129,95,179,109),'#ffeaff')],
42:[('Trò chơi chung kết!',(9,29,143,61),'#db4b43')],
44:[('3/7 lượt',(37,0,138,13),'#2655bc'),('Hạng 4',(12,15,37,34),'#72c5eb'),('Hạng 2',(51,15,77,34),'#72c5eb'),('Hạng 3',(91,15,117,34),'#e8da64'),('Hạng 1',(132,15,158,34),'#64c943'),('Chạm vào nhân vật để xem đồng đội!',(4,119,168,128),'#2655bc')],
45:[('Chơi lại',(36,18,114,39),'#ffdec1'),('Chơi chế độ khác',(36,45,114,67),'#ffdec1')],
46:[('Chơi lại',(36,18,114,39),'#ffdec1'),('Chơi trò khác',(36,45,73,67),'#ffdec1'),('Chơi chế độ khác',(79,45,115,67),'#ffdec1')],
47:[('Bạn có thể xem thông tin đồng đội.',(0,0,171,13),'#a22c41'),('Bố Nôbita',(31,22,81,35),'#3153b9'),('Sức mạnh đồng đội',(85,17,169,31),'#f5c28c'),('Sau khi tung xúc xắc, có thể tung lại một lần.',(85,32,168,74),'#fff9da'),('Phản đòn',(85,79,168,92),'#f19a41')],
48:[('Vang lên! Liveshow Chaien!!',(0,0,208,15),'#ef9a19'),('Luật chơi',(0,16,208,23),'#d2f07a'),('Trò chơi 1 chọi 3. Phe 1 người biến thành Chaien và dùng giọng hát làm 3 người còn lại tê liệt.',(93,25,205,88),'#f8ed81'),('Tập luyện',(168,98,193,111),'#232c19')],
49:[('Vang lên! Liveshow Chaien!!',(0,0,208,15),'#ef9a19'),('Điều khiển',(0,16,208,23),'#d2f07a'),('Di chuyển con trỏ',(136,25,205,41),'#fff39a'),('Tập luyện',(168,98,193,111),'#232c19')],
51:[('Từ điển bộ sưu tập',(18,7,80,27),'#713923'),('Xem từ điển theo tác phẩm',(19,32,101,48),'#dd589e'),('Xem trước ô Sự kiện',(20,54,119,68),'#39aee5')],
}

def label(c,new,text,box,bg):
    # Owner-approved raster UI convention: white ink, black outline. This
    # changes image lettering only, never the approved game font resources.
    w,h=box[2]-box[0],box[3]-box[1];scale=4
    options=[]
    for face in [c.font,c.font.parent/'NotoSansCondensed-SemiBold.ttf',c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf']:
        for px in range(min(20,h),3,-1):
            stroke=2 if px<=9 else 3 if px<=13 else 4
            f=ImageFont.truetype(str(face),px*scale)
            lines=wrap_words(text,f,(w-1)*scale-2*stroke)
            if lines is None:continue
            bounds=[f.getbbox(x,anchor='ls',stroke_width=stroke)for x in lines]
            gap=2;total=sum(x[3]-x[1]for x in bounds)+(len(lines)-1)*gap
            if total>h*scale-2 or max(x[2]-x[0]for x in bounds)>w*scale-2:continue
            im=Image.new('RGBA',(w*scale,h*scale));d=ImageDraw.Draw(im);y=(h*scale-total)/2
            for line,bb in zip(lines,bounds):
                x=(w*scale-(bb[2]-bb[0]))/2-bb[0]
                d.text((x,y-bb[1]),line,font=f,anchor='ls',fill='white',stroke_width=stroke,stroke_fill='black')
                y+=bb[3]-bb[1]+gap
            im=im.resize((w,h),Image.Resampling.LANCZOS)
            options.append((im,dict(font_pixels=px,font_face=face.name,lines=lines,fill='#ffffff',outline='#000000',outline_native_pixels=stroke/scale,style='white_black_outline')))
            break
    if not options:raise ValueError((text,box))
    im,d=max(options,key=lambda x:x[1]['font_pixels'])
    ImageDraw.Draw(new).rectangle((box[0],box[1],box[2]-1,box[3]-1),fill=bg)
    new.alpha_composite(im,(box[0],box[1]));return d

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate)
    FIELDS[7]=[(text,tuple(round(v*([150/128,90/77][j%2]))for j,v in enumerate(box)),bg)for text,box,bg in FIELDS[1]]
    for n,fields in FIELDS.items():
        ident=f'FFF-MANUAL-IMG-{n:03d}';old,_=c.source(ident);new=old.copy();details=[]
        for text,box,bg in fields:details.append(dict(text=text,rectangle=box,**label(c,new,text,box,bg)))
        # Full display labels use tiny abbreviations only at the screenshot's
        # authored input hint scale; B/A artwork itself is outside these fields.
        if n not in {5,9,11,19,20,42,44,48,49}:
            if n in {1,7,35}:label(c,new,'Về',(0,old.height-9,12,old.height),'#2461a5')
            elif n in {4,6,38,41,47,51}:label(c,new,'Về',(0,old.height-10,14,old.height),'#2461a5')
        accepts={1:(112,69,120,77),7:(132,81,142,90),6:(132,81,142,90),35:(112,69,120,77),41:(185,116,201,128),45:(133,81,142,90),46:(133,81,142,90),51:(133,81,142,90)}
        if n in accepts:label(c,new,'OK',accepts[n],'#d3473b')
        c.put(ident,new,'private-manual-caption-retouch' ,dict(runtime_capture=False,packaged_in_luma=False,caption_fields=details,full_controls_in_manual_text=True,art_outside_caption_rectangles_retained=True))
    ident='FFF-MANUAL-IMG-005';old,_=c.source(ident);new=old.copy()
    text=c.translations[ident]['vi'];d=label(c,new,text,(3,28,100,50),'white')
    label(c,new,'Hả?!',(13,3,36,11),'white')
    c.put(ident,new,'private-manual-balloon-retouch',dict(runtime_capture=False,packaged_in_luma=False,caption_rectangle=[3,28,100,50],**d))
    print(json.dumps(c.flush('CP027_MANUAL_APPROVED'),ensure_ascii=False))

if __name__=='__main__':main()

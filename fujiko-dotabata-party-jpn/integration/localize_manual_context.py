"""Remaining manual figures. Private artifacts, not runtime screenshots."""
import argparse,json
from PIL import Image
from asset_pipeline import Candidate
from localize_manual_approved import label

FIELDS={
0:[('Đôrêmon',(7,44,36,54),'#8be4ed')],
12:[('Chọn sức mạnh đồng đội muốn dùng.',(0,0,128,10),'#a4273b'),('Sức mạnh đồng đội',(75,10,126,17),'#fff1ce'),('Hỗ trợ',(78,46,121,54),'#e9993c'),('OK',(112,70,120,77),'#d74645')],
2:[('Nhận đồng đội lấp lánh!',(16,0,141,13),'#edb6d4'),('Nôbita',(66,13,88,22),'#31579d'),('TA',(20,37,62,68),'#a67c46'),('DA!',(103,37,145,68),'#a67c46')],
8:[('ô',(20,4,34,17),'#fff45d'),('Đi tiếp',(110,4,137,17),'#db403a')],
10:[('Hỗ trợ',(1,43,32,55),'#ed6aaa'),('Xúc xắc +2',(40,25,112,44),'white')],
28:[('Bạn muốn tải dữ liệu lưu này không?',(4,59,122,71),'white'),('Không',(1,70,15,77),'#2362a7'),('Có',(110,70,120,77),'#d74645')],
29:[('Chọn sức mạnh đồng đội muốn dùng.',(1,0,211,14),'#a4273b'),('Nôbita',(4,17,49,29),'#ffe1ad'),('Xuka',(4,31,49,43),'#ef9e32'),('Sức mạnh đồng đội',(113,17,210,33),'#ffc58c'),('Dịch chuyển đến ô Đồng đội kế tiếp.',(113,35,210,69),'#fff8db'),('Hỗ trợ',(113,76,175,89),'#ee9f40'),('Về',(0,117,17,128),'#2668a7'),('Dùng sức mạnh đồng đội!',(147,116,201,128),'#df542c')],
36:[('Tuyển thành viên',(1,0,127,9),'#255ab9'),('Đang tìm thành viên…',(45,43,122,56),'white'),('Về',(0,67,13,77),'#2961a1')],
37:[('Hãy chọn nhóm',(0,0,128,10),'#255ab9'),('Tạo nhóm mới',(9,17,61,47),'#fff0ed'),('Tạo nhóm mới',(67,17,120,47),'#eeeeee'),('Về',(0,68,12,77),'#2961a1'),('OK',(112,68,120,77),'#df5044')],
43:[('Xem bản đồ',(159,0,197,14),'#e76560'),('Xúc xắc',(15,110,54,127),'#ef6f7b'),('Đồng đội',(63,110,100,127),'#ebaa4e'),('Vật phẩm',(111,110,149,127),'#e7c747'),('Khác',(160,110,199,127),'#4cb0cf')],
52:[('Hãy chọn tác phẩm',(8,0,145,11),'#b23c1d'),('Siêu nhân Pacman',(20,12,141,23),'#f69dc4'),('Cuốn từ điển kỳ bí',(20,25,141,36),'#f69dc4'),('Siêu nhân Mami',(20,38,141,49),'#f69dc4'),('Chuột Chinba',(20,51,141,62),'#f69dc4'),('21Emon',(20,64,141,75),'#f69dc4'),('Về',(0,80,14,90),'#2265a7'),('OK',(133,80,142,90),'#d64a3f')]
}
# Retouch only the title field of each original manual overview. Preserve its
# camera, board state and surrounding artwork; never substitute another scene.
OVERVIEWS={30:(2149,722),31:(2152,718),32:(2150,720),33:(2151,719),34:(2154,723)}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate);edited={}
    for n,fields in FIELDS.items():
        ident=f'FFF-MANUAL-IMG-{n:03d}';old,_=c.source(ident);new=old.copy();details=[]
        for text,box,bg in fields:details.append(dict(text=text,rectangle=box,**label(c,new,text,box,bg)))
        if n==36:
            # Bottom screen: source user-chosen player names remain names.
            label(c,new,'Thành viên',(1,78,127,88),'#255ab9')
        if n==28:
            from formats import darc
            from texture_codec import decode
            title=c.out/'luma/titles/0004000000144700/romfs/data/UI/TitleUp_00.nwlyt'
            logo=next(decode(b)[0]for name,b,_ in darc(title.read_bytes())if name=='timg/logo_logo.bclim')
            # Small example-save preview uses the approved title, not the old JP logo.
            new.paste('#b1a184',(20,2,69,29));logo.thumbnail((48,25));new.alpha_composite(logo,(20,3))
        method='context-private-manual-retouch';extra={}
        if n in {0,12}:
            extra=dict(partial_translation=True,unreadable_source_text_preserved=True,reason='Do not invent old prototype dialogue or substitute a different selected character')
        c.put(ident,new,method,dict(runtime_capture=False,packaged_in_luma=False,caption_fields=details,**extra));edited[n]=new
    for n,(bgid,titleid)in OVERVIEWS.items():
        ident=f'FFF-MANUAL-IMG-{n:03d}';old,_=c.source(ident)
        new=old.copy()
        text=c.translations[ident]['vi']
        detail=label(c,new,text,(9,15,144,74),'#254e65')
        label(c,new,'Về',(0,80,14,90),'#2961a1');label(c,new,'OK',(133,80,142,90),'#d64a3f')
        c.put(ident,new,'context-private-manual-native-overview',dict(runtime_capture=False,packaged_in_luma=False,source_scene_not_replaced=True,localized_native_title=f'FFF-IMG-{titleid:04d}',caption_rectangle=[9,15,144,74],**detail))
    print(json.dumps(c.flush('CP027_MANUAL_CONTEXT'),ensure_ascii=False))

if __name__=='__main__':main()

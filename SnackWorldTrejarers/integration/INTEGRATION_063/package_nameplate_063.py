"""A cumulative Luma package. No emulator launch, controls, or save writes."""
from pathlib import Path
import hashlib,json,shutil,zipfile
R=Path(__file__).resolve().parent;OUT=R/'full-063';REL=R/'release'

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
    return h.hexdigest()

def main():
    qa=json.loads((OUT/'VERIFICATION.json').read_text(encoding='utf8'))
    assert qa['records_read_back']==32067 and qa['all_four_approved_fonts_byte_identical'] and qa['cfg_pointer_key_and_non_text_metadata_verified']
    tree=OUT/'LUMA';title=tree/'luma/titles/00040000001C1800';romfs=title/'romfs';romfs.mkdir(parents=True,exist_ok=True)
    manifest=[]
    for kind,name in [('base','archive_a.fa'),('update','archive_u.fa')]:
        source=OUT/kind/'archive_a.fa';report=json.loads((OUT/f'{kind}_ARC0.json').read_text(encoding='utf8'))
        assert digest(source)==report['sha256'] and report['all_selected_and_unselected_payloads_verified']
        dest=romfs/name;shutil.copyfile(source,dest);assert digest(dest)==report['sha256']
        manifest.append(dict(path=dest.relative_to(tree).as_posix(),sha256=report['sha256'],bytes=dest.stat().st_size))
    ips=R/'pilot-luma/luma/titles/00040000001C1800/code.ips'
    assert digest(ips)=='2234410891e3b4ffa057aef2d41b5374baa36ee736e3a428bc5eac06d989a415'
    shutil.copyfile(ips,title/'code.ips');assert digest(title/'code.ips')==digest(ips)
    shutil.copyfile(R/'font-source/OFL.txt',tree/'FONT_LICENSE.txt')
    shutil.copyfile(R.parent/'Xenoblade3D-Switch-KiemTra-20261123/font-source/OFL-NotoSans.txt',tree/'FONT_LICENSE_NOTO.txt')
    guide='''SNACK WORLD — VOTRI VALLEY — CP063 CĂN DÒNG
Gói đầy đủ, thay CP060/CP061/CP062. Dùng bản English + update English v3.2 của dự án.
Title ID: 00040000001C1800.

3DS / 2DS (Luma):
1. Tắt game. Sao lưu thư mục patch cũ của riêng Snack World.
2. Thay luma/titles/00040000001C1800 trên thẻ bằng thư mục trong ZIP này.
3. Giữ SELECT khi bật máy, bật Enable game patching, nhấn START để lưu.
Không xóa game hoặc save. Không cần cài thêm CIA font.

Azahar:
Nhấp phải game > Open Mods Location. Chép code.ips và romfs trong
luma/titles/00040000001C1800 vào đó, thay patch cũ.
Thoát hẳn rồi mở lại game; tải save trong game, không dùng save state cũ.

CP063 giữ nguyên cả bốn file font CP060, ảnh và credit tiêu đề.
Nâng bảng tên trên khung lên thêm 12 pixel. Trường hợp game đặt tên
dưới khung: nới khoảng cách ra dưới 12 pixel để không che lời thoại.
Áp dụng hàm chung cho thoại sự kiện, NPC và nhiều khung cùng lúc.
Giữ nguyên văn bản, ảnh, font và code.ips của CP062.
Đã kiểm tra cấu trúc và đọc lại 32.067 bản ghi. Chưa kiểm thử trong game
hay trên máy 3DS thật; chủ máy tự kiểm thử bản này.
'''
    (tree/'HUONG_DAN.txt').write_bytes(('\ufeff'+guide.replace('\n','\r\n')).encode('utf8'))
    (tree/'MANIFEST.json').write_text(json.dumps(dict(checkpoint='CP063',parent='CP062',title_id='00040000001C1800',font_unchanged=True,files=manifest,runtime_verified=False),ensure_ascii=False,indent=2),encoding='utf8')
    shutil.copyfile(OUT/'VERIFICATION.json',tree/'KIEM_TRA_DU_LIEU.json')
    REL.mkdir(exist_ok=True);target=REL/'SnackWorld-VietHoa-VotriValley-CP063-Luma.zip';temporary=target.with_suffix('.zip.tmp')
    files=sorted(p for p in tree.rglob('*') if p.is_file())
    with zipfile.ZipFile(temporary,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for p in files:z.write(p,p.relative_to(tree).as_posix())
    with zipfile.ZipFile(temporary) as z:
        assert z.testzip() is None
        for p in files:
            h=hashlib.sha256()
            with z.open(p.relative_to(tree).as_posix()) as f:
                for chunk in iter(lambda:f.read(4*1024*1024),b''):h.update(chunk)
            assert h.hexdigest()==digest(p)
    temporary.replace(target)
    shutil.copyfile(tree/'HUONG_DAN.txt',REL/'HUONG_DAN_SNACK_WORLD_CP063.txt')
    result=dict(zip=str(target),bytes=target.stat().st_size,sha256=digest(target),zip_crc_and_members_verified=True,font_unchanged=True,changed_records=qa['changed_text_records'],records_read_back=32067,runtime_verified=False,hardware_verified=False)
    (REL/'CP063_RELEASE_VERIFIED.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(result,ensure_ascii=False),flush=True)
if __name__=='__main__':main()

from pathlib import Path
import shutil,json,hashlib,subprocess
R=Path(__file__).resolve().parent;OUT=R/'full-059';dest=OUT/'PRIVATE_LUMA_TEST';title=dest/'luma/titles/00040000001C1800';romfs=title/'romfs';romfs.mkdir(parents=True,exist_ok=True);manifest=[]
for kind,name in [('base','archive_a.fa'),('update','archive_u.fa')]:
 src=OUT/kind/'archive_a.fa';p=romfs/name;shutil.copyfile(src,p);h=hashlib.sha256(src.read_bytes()).hexdigest();assert h==hashlib.sha256(p.read_bytes()).hexdigest();manifest.append(dict(path=str(p.relative_to(dest)),sha256=h,bytes=p.stat().st_size))
src=R/'pilot-luma/luma/titles/00040000001C1800/code.ips';shutil.copyfile(src,title/'code.ips');assert hashlib.sha256(src.read_bytes()).hexdigest()=='2234410891e3b4ffa057aef2d41b5374baa36ee736e3a428bc5eac06d989a415'
shutil.copyfile(R/'font-source/OFL.txt',dest/'FONT_LICENSE.txt')
shutil.copyfile(R.parent/'Xenoblade3D-Switch-KiemTra-20261123/font-source/OFL-NotoSans.txt',dest/'FONT_LICENSE_NOTO.txt')
(dest/'HUONG_DAN.txt').write_text('SNACK WORLD - CP059 - BẢN KIỂM THỬ\nViệt hóa bởi Votri Valley\n\nCần đúng game 00040000001C1800 và update English v3.2 đã dùng trong dự án.\n\n3DS (Luma):\n1. Chép thư mục luma trong gói vào gốc thẻ SD.\n2. Bật Enable game patching trong cấu hình Luma.\n3. Khởi động lại game. Không chép lẫn patch cũ của game.\n\nAzahar:\nChép code.ips và romfs từ luma/titles/00040000001C1800 vào thư mục mod của game.\nThoát game rồi mở lại để nạp bản mới.\n\nFont đã nhúng sẵn: không cần cài font, CIA font hay Shared Font Tool.\nĐã áp dụng đủ 32.067 bản ghi, gồm tệp tên nhân vật đã sửa cấu trúc. Đã thống nhất tên boss tiếng Anh trong 194 bản ghi. Còn ảnh/chú thích hướng dẫn chưa Việt hóa hết.\nChưa kiểm thử trọn game hoặc xác nhận bản CP059 trên máy 3DS thật.\nGói cục bộ chứa archive game; chưa phải gói delta để đăng công khai.\n',encoding='utf8')
(dest/'MANIFEST.json').write_text(json.dumps(dict(title_id='00040000001C1800',update_version=5264,runtime_verified=False,private_test_payload=True,files=manifest),indent=2),encoding='utf8')
# Update the isolated test profile only while its executable is not running.
probe=subprocess.run(['powershell','-NoProfile','-Command',"@(Get-Process -Name SnackWorld-Test -ErrorAction SilentlyContinue).Count"],capture_output=True,text=True,check=True)
installed=False
if probe.stdout.strip()=='0':
 mod=R/'azahar-pilot/user/load/mods/00040000001C1800';mod.mkdir(parents=True,exist_ok=True);shutil.copyfile(title/'code.ips',mod/'code.ips');(mod/'romfs').mkdir(exist_ok=True)
 for name in ['archive_a.fa','archive_u.fa']:
  shutil.copyfile(romfs/name,mod/'romfs'/name);assert hashlib.sha256((mod/'romfs'/name).read_bytes()).hexdigest()==hashlib.sha256((romfs/name).read_bytes()).hexdigest()
 installed=True
(OUT/'INSTALL_STATUS.json').write_text(json.dumps(dict(isolated_azahar_updated=installed,reason='installed with emulator closed' if installed else 'emulator was running; private Luma tree is ready'),indent=2),encoding='utf8');print('Private Luma tree verified; isolated profile updated:',installed)

# CP026 — ảnh trong game, giữ logo đã duyệt

Đây là mốc tích hợp tài nguyên, chưa phải bản phát hành đã kiểm thử chơi.

- Giữ 2.358 bản ghi chính từ CP024, không dịch lại; ba font nhúng giống CP025 từng byte.
- 597/617 ảnh đã chốt bản dịch hiện có trong tài nguyên game chính. CP025 có 78 ảnh;
  CP026 bổ sung 519 ID khác nhau. Đếm ID duy nhất, không cộng các stage ghi thay thế.
- Phục hồi đủ câu của FFF-IMG-0803 bằng UV của OtherMenu_00:
  なかまを見たいプレイヤーを選んでください → Chọn người chơi để xem đồng đội.
  Câu này được theo dõi riêng vì trước đó nằm trong nhóm cần xác minh ngữ cảnh.
- 20 ảnh đã chốt còn lại thuộc manual; chưa chèn vào Luma.
- Trong 123 ảnh cần ngữ cảnh: 3 mảnh logo thay theo thiết kế chủ dự án,
  1 câu được khôi phục như trên, 119 ID vẫn chưa chốt toàn bộ nội dung.
- Logo Tinh Hoa Hội Tụ và credit Việt hóa bởi Votri Valley giữ nguyên ba native member
  so với CP025. Không sửa animation, tọa độ pane, UV hoặc ExeFS.

## Cách kiểm

Đọc nguồn từng ảnh và đối chiếu native giải mã trước khi sửa. Chỉ thay vùng chữ,
đo chữ và xuống dòng theo kích thước thật; các caption hẹp dùng Noto cùng họ ở
75% hoặc 62,5% width. Các ảnh này không thay font thoại đã nhúng. Một số sprite
rất nhỏ dùng cỡ 5–7px và cần kiểm độ rõ trên máy thật. Icon bùa dùng nhãn rút gọn
“Bùa an”; tên vật phẩm đầy đủ “Bùa bình an” giữ trong bảng văn bản.

Tài nguyên DARC/BCLIM giữ format/kích thước/padding; CGFX giữ vị trí/độ dài vùng
texture, cập nhật cả mipmap đã có. Giữ block ETC không bị sửa. Đọc lại từ file
native cuối của mọi reference, không chỉ xem PNG trung gian. Ảnh hướng dẫn là
retouch từ tài nguyên nguồn, không phải ảnh chụp của phiên game đã kiểm thử.

Chạy build_cp026.py vào thư mục mới, rồi audit_cp026.py. Báo cáo ở đây chỉ gồm
metadata; PNG và tài nguyên game gốc không đưa lên repository.

## Chưa hoàn tất

119 ảnh cần xác minh (chữ ghép qua animation, ảnh hướng dẫn nhỏ, biển trong atlas
thành phố và chữ truyện chưa đọc chắc); 20 ảnh manual đã có dịch; đường nhúng
font/cài manual riêng. 8 layout fallback, 11 code xref vẫn theo nguyên tắc chỉ
sửa khi có bằng chứng runtime. Chưa kiểm boot/chơi/24 minigame/save/multiplayer
hoặc máy 3DS thật, chưa xác nhận hết tràn chữ. Không gọi đây là bản hoàn thiện.

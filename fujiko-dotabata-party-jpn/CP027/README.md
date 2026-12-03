# CP027 — chữ trắng viền đen và hoàn thiện nhóm ảnh có ngữ cảnh

Tái sử dụng toàn bộ 2.358 bản ghi chính CP024; không dịch lại từ đầu. Đã đọc lại
2.504 chuỗi BTXT, giữ nhãn, biến thể, descriptor và mã điều khiển nguồn. Ba font
nhúng và ba thành phần logo Tinh Hoa Hội Tụ giữ nguyên từng byte so với CP025.

## Ảnh và menu

- Đọc lại 681 ID ảnh từ tài nguyên game cuối; 36 ID ảnh manual được lưu riêng.
- 222 trường chữ raster trong nhóm screenshot/menu/biển/nút mới dùng chữ trắng,
  viền đen 0,5–1 pixel theo cỡ chữ. Không thay font thoại đã duyệt.
- Sáu nút Xác nhận được sửa thành một dòng sau khi thấy nút cũ ngắt dòng quá
  nhỏ trong màn hình chọn nhân vật. Giữ nguyên icon và kích thước pane.
- Menu Khác được đối chiếu UV gốc: Thông tin đồng đội / Hướng dẫn / Lưu và tạm
  dừng. Ba ảnh screenshot liên quan giữ biểu tượng nút bấm đúng byte ảnh nguồn.
- Hiệu ứng chữ ghép được xác định theo pane/animation chung, giữ nguyên bố cục
  và animation. Không thay riêng một mảnh dựa trên suy đoán âm đọc.
- Các ảnh hướng dẫn có khung giữ camera, điểm số và trạng thái riêng của ảnh
  gốc; chỉ retouch trường chữ, không thay bằng ảnh chụp từ tình huống khác.
- 223 layout và 770 animation trong game giữ nguyên. 50 model chỉ thay payload
  texture cùng mipmap; phần nhị phân ngoài các payload đó giữ nguyên.
- 20 ID được ghi rõ là artwork/ký hiệu/hướng dẫn kỹ thuật giữ nguồn. Không tính
  chúng thành ảnh đã dịch.

## Giới hạn chưa được đóng

Manual là content riêng, không được nạp bằng thư mục romfs Luma của game chính.
62 layout/1.671 ô và 36 ảnh đã được repack vào Manual.bcma riêng, đọc lại đủ
236 thành phần từ năm DARC nén LZ10. Đã kiểm decoder độc lập cho năm archive
và sáu ca biên/overlap/dữ liệu ngẫu nhiên. Không đưa file này vào gói Luma.
Đường nhúng font riêng
và cài manual chưa được xác minh. Hai ảnh FFF-MANUAL-IMG-000 và 012 còn chữ rất
nhỏ từ prototype; chỉ dịch phần xác định chắc, giữ phần chưa đọc được thay vì
bịa câu hoặc đổi sang ảnh nhân vật khác.

Phim mở đầu Movie/3DS01.moflex còn chữ Nhật ghép trong video. Các kiểm tra file
không chứng minh phim đã Việt hóa hoặc gameplay đã ổn định. Kiểm thử 6 bàn,
24 minigame, save/load, multiplayer và máy thật phải được ghi riêng theo kết
quả thực tế. Chưa gọi đây là bản hoàn thiện 100% hoặc share-ready.

## Tái tạo và kiểm chứng

Chạy build_cp027.py vào thư mục mới, sau đó audit_cp027.py. Candidate tạo
CP027_FINAL_NATIVE_QA.json, INTEGRATION_STATUS.json và LUMA_MANIFEST.json.
Các báo cáo chỉ phản ánh đúng cấp độ kiểm tra đã thực hiện. Không đưa CIA/CXI,
khóa máy, font game gốc, ảnh nguồn, hồ sơ giả lập hoặc save lên repository.

Phần manual được tạo bởi repack_manual_private.py, không thay font hệ thống.
Tham khảo đường CFA riêng trong [bcmatools](https://github.com/LiquidFenrir/bcmatools#usage).
Phim có thể nghiên cứu tiếp bằng [MoflexTool](https://github.com/koori0831/MoflexTool);
chưa thực hiện encode thay phim, không suy ra tương thích Fujiko từ game khác.

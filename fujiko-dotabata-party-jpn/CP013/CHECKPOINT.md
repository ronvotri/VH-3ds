# Fujiko Dotabata Party — CP013

- Tiếp tục ưu tiên hình ảnh, tạm gác manual. Main giữ nguyên 2358/2358 ID từ CP012.
- Đã xem trực tiếp 300 PNG nguồn FFF-IMG-1620–1919: 68 đã chép/dịch, 2 cần kiểm ngữ cảnh, 156 không chữ, 74 giữ ký hiệu. Lũy kế 1920/3355 (57,23%): 401 đã chép/dịch, 98 cần kiểm, 1174 không chữ, 247 giữ ký hiệu.
- Nội dung: hướng dẫn minigame, tiếng tượng thanh, nấu mì đúng 3:00.00, cứu Chippo, đếm người ngoài hành tinh giơ tay, ghi nhớ thứ tự, làm người tuyết, 14 thẻ ghép cặp (giữ nguyên điểm cộng/trừ), 6 logo tác phẩm. Tên nhân vật đối chiếu bản dịch CP007–009. Nhãn 32x32 dùng Koro/Emon viết tắt, cần thử độ vừa chữ; nhãn thứ tự ghép số cần chỉnh layout. Các hiệu ứng tượng thanh dựa trên ngữ cảnh và vẫn cần kiểm animation.
- IMG_1702 cần chụp lại screenshot Việt sau khi vá; IMG_1763 đọc được bong bóng nhưng chữ tượng thanh lớn chưa chốt. Cả hai giữ trạng thái CAN_KIEM_NGU_CANH. Chưa chỉnh pixel PNG.
- QA: 300 kích thước PNG khớp danh mục nguồn, 1920 ID ảnh hợp nhất đúng thứ tự và đường dẫn, không trùng. 2358 ID main giữ nguyên byte-for-byte. Blob SHA 4e7dc9a2a48406753d2d067db3942d8ff616ac29 đã đọc lại từ GitHub và khớp cục bộ tại commit 1f3daad77c1ac554e3f4a246ca87184ee3c81feb.
- Chưa sửa texture, repack, vá font, dịch pane manual hoặc kiểm thử game. Không coi tiến độ rà ảnh là tiến độ vẽ lại texture.

## Nối CP014
Tiếp FFF-IMG-1920. Dùng CONSOLIDATED_IMAGE.jsonl (1920 ID) và CONSOLIDATED_MAIN.jsonl (2358 ID) trong ZIP CP013; không nạp trùng bản hợp nhất và batch cũ. Còn 1435 ảnh (675 UI, 666 model/effect, 94 manual image). Đọc PNG gốc trước khi phân loại, giữ tên tuổi thơ và thuật ngữ đã thống nhất; kiểm atlas, nhãn ghép, animation và screenshot trước khi vẽ lại.

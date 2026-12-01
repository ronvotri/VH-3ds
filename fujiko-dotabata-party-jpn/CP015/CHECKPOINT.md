# Fujiko Dotabata Party — CP015

- Hoàn tất rà nhóm 2595 ảnh UI; tiếp tục ưu tiên hình ảnh, tạm gác manual. Main giữ nguyên 2358/2358 ID từ CP014.
- Đã xem trực tiếp 375 PNG nguồn FFF-IMG-2220–2594: 92 đã chép/dịch, 22 cần kiểm ngữ cảnh, 186 không chữ, 75 giữ ký hiệu. Lũy kế 2595/3355 (77,35%): 524 đã chép/dịch, 123 cần kiểm, 1565 không chữ, 383 giữ ký hiệu.
- Nội dung: độ khó COM, chế độ chơi, chọn màn, thiết lập lượt, sảnh nhiều người chơi, cảnh báo bản quyền, chú thích kỷ niệm 80 năm, nhãn tên nhân vật. Giữ nguyên thương hiệu, bản quyền, nút điều khiển và số. Tên màn đối chiếu IMG_0718–0723; tên game theo StoryFirstPlay.btxt.
- 22 ID chưa chốt có trong QA_ANH.json. Ảnh xem trước và screenshot có biển hiệu hoặc chữ nhỏ cần đối chiếu mô hình/chụp lại; bùa 2535 cần kiểm texture lớn. Logo 2584–2586 phải xử lý cùng layout/animation; không tự tách hay đổi kích thước. Chưa chỉnh pixel PNG.
- QA: kiểm toàn bộ manifest CP014, 375 kích thước PNG khớp nguồn, 2595 ID hợp nhất duy nhất đúng thứ tự và đường dẫn. Main 2358 ID giữ nguyên byte-for-byte. Blob SHA ea133f6a92a497a1c289bb22453ef5efe3aaf8b9 đọc lại từ GitHub và khớp cục bộ tại commit 4fb723b65c7b87c4ec1c0432fc678e9b4875388d.
- Chưa vẽ lại texture, repack, vá font, dịch pane manual hay test runtime. Rà đủ UI không đồng nghĩa Việt hóa xong texture.

## Nối CP016
Tiếp FFF-MODEL-0000 trong MODEL_PNG (666 texture model/effect); sau đó FFF-MANUAL-IMG-000–093 (94 ảnh manual). Dùng CONSOLIDATED_IMAGE.jsonl (2595 ID) và CONSOLIDATED_MAIN.jsonl (2358 ID) trong ZIP CP015, không nạp trùng các batch cũ. Còn 760 ảnh. Đọc PNG gốc, đối chiếu references và UV, đặc biệt biển hiệu Thị trấn Bạn bè, Thị trấn Kẻ xấu và Nhà máy Robot đã ghi chờ ở nhóm UI. Không thay nhãn thương hiệu hoặc chữ/số nhận diện. Sau khi rà đủ, xử lý danh sách cần kiểm và bàn giao việc vẽ texture cho Codex.

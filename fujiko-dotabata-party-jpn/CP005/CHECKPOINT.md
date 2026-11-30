# Fujiko Dotabata Party — CP005

- Main: 200 ID mới từ CAN_DICH/01_HOI_THOAI_08.jsonl và 09; 192 dòng nội dung dịch, 8 tên kỹ thuật Route... giữ nguyên. Lũy kế 988/2358 ID (41,90%); 900/1106 hội thoại, 88/88 hướng dẫn minigame; còn 1370 ID chính.
- Áp dụng văn phong Gen Z và tên tuổi thơ 8x–9x theo VAN_PHONG_VA_TEN_KIM_DONG.md. Giữ CP001–004; HIEU_DINH/MAIN_OVERLAY.jsonl sửa 1 ID CP004 cho đồng nhất từ chồn (タヌキ), ưu tiên cách gọi tuổi thơ trong tình huống gây cười.
- Ảnh 0320–0399: 80 ID đã rà; 6 đã chép/dịch, 6 cần kiểm, 66 không chữ, 2 giữ ký hiệu. Lũy kế 400/3355: 35 đã chép/dịch, 25 cần kiểm, 331 không chữ, 9 giữ ký hiệu. Các ảnh 0320, 0321, 0335, 0336, 0374, 0377 chưa chốt; cần xem ngữ cảnh/animation hoặc xác minh tên bản cũ. Chưa chỉnh sửa PNG.
- Validator Codex: 200 ID mới hợp lệ, 988 ID hợp nhất hợp lệ; 0 lỗi thẻ/ID, 0 thay đổi số cần rà. Không trùng ID; 400 ID ảnh hợp nhất có trong danh mục nguồn.
- 4 file kết quả GitHub đã khớp blob SHA cục bộ: 08 b328c6c17928e0bae42fc0b6e564eabd0a19e64e; 09 246925dbec107d866392a2e8028a8bf492f35324; ảnh 155ed1e06e2e2fa97fde380878a633b8f7445e6a; overlay cbd06b19b80106e0ce5757e9408f48866956e98c.
- Giữ chơi chữ Wiener/Winner, Frog/Flag/ofuro/Hula trong Route04Demo04; bản Việt có giải thích ngắn. Cần thử độ dài trong game; không rút gọn tới mất câu đùa. Cách gọi Takahata, Sakura Mami, Mặt nạ Sư tử vẫn cần đối chiếu ấn bản cũ. Chưa xác minh speaker runtime.
- Manual, CAN_RA_SOAT, chỉnh texture, vá font, repack và kiểm thử game chưa hoàn thành.

## Nối CP006
Tiếp CAN_DICH/01_HOI_THOAI_10.jsonl và FFF-IMG-0400. Dùng CONSOLIDATED_MAIN.jsonl (988 ID đã áp dụng overlay CP003 và CP005), CONSOLIDATED_IMAGE.jsonl (400 ID). Không nạp lại các batch cũ nếu đã dùng bản hợp nhất. Khi ghép các thư mục GitHub theo checkpoint, ưu tiên overlay CP003 và CP005 sau các bản dịch gốc theo ID. Chạy validator Codex sau mỗi batch.

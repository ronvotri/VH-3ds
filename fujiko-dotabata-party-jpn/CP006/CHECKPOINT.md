# Fujiko Dotabata Party — CP006

- Main: 206 ID mới từ CAN_DICH/01_HOI_THOAI_10–12.jsonl, gồm 199 mục dịch và 7 chuỗi Route kỹ thuật giữ nguyên. Lũy kế 1194/2358 (50,64%), đủ 1106/1106 ID nhóm hội thoại và 88/88 hướng dẫn minigame. Còn 1164 ID chính: bộ sưu tập 421, nhân vật/năng lực 351, sự kiện/bàn cờ 257, giao diện/khác 135.
- Áp dụng tên tuổi thơ 8x–9x, thoại vui Gen Z theo VAN_PHONG_VA_TEN_KIM_DONG.md. Không ghi đè CP001–005 và overlay đã có.
- Ảnh 0400–0479: 80 ID mới, 10 đã chép/dịch, 6 cần kiểm ngữ cảnh, 64 không chữ. Lũy kế 480/3355: 45 đã chép/dịch, 31 cần kiểm, 395 không chữ, 9 giữ ký hiệu. Các ảnh 0415, 0416, 0468, 0475, 0477, 0479 chưa chốt. Chưa sửa texture.
- Validator Codex: 206 ID mới và 1194 ID hợp nhất hợp lệ; 0 lỗi ID/thẻ, 0 thay đổi số, không trùng ID. Đối chiếu 1106 ID hội thoại với nguồn CAN_DICH đã đủ. 480 ID ảnh có trong danh mục nguồn.
- Bốn file kết quả GitHub khớp blob SHA cục bộ: 10 5aeea86c8a81a2ab4c6a60128993aeeb23bddb66; 11 e4dbf32f5bb22edf6fb12089453480c93cbbbe33; 12 b2da60432f5b63689d1b2eb8aa1b971d2f365d0d; ảnh 9609f6fc7f734323bcbc6f9f2cc594a434a68115.
- Tên phụ Eri, Wandayu, Kiteretsusai, Dobinson, Roboat, Booby, Gonsuke chưa xác minh ấn bản Việt cũ. Đối chiếu tên riêng Booby với cách gọi Pacman Số 2 trong bộ sưu tập. Một số lời thoại và xưng hô chưa xác minh speaker runtime. Hai nhãn thử nghiệm được dịch như văn bản hiển thị, cần kiểm chúng có được dùng khi chạy không.
- Chưa dịch manual, nhóm CAN_RA_SOAT, chưa chỉnh texture, vá font, repack hoặc test trong game.

## Nối CP007
Tiếp CAN_DICH/03_BO_SUU_TAP_01.jsonl và FFF-IMG-0480. Dùng CONSOLIDATED_MAIN.jsonl (1194 ID, đã áp dụng overlay CP003 và CP005) và CONSOLIDATED_IMAGE.jsonl (480 ID). Không nạp lại các batch cũ cùng bản hợp nhất. Giữ tên nhất quán với thoại nhưng phân biệt tên tác phẩm, nhân vật và bảo bối; ghi rõ tên ấn bản Việt cũ chưa xác minh. Chạy validator Codex mỗi batch.

# Fujiko Dotabata Party — CP022 / MANUAL COMPLETE

- Kế thừa CP021 (68e5b432635bebf60d443cce755bf25030761f84). Hoàn thành Page_014–017: 389 ô (208 large, 181 small), 348 chuỗi thay đổi, 41 giữ nguyên. Theo chương: 014 minigame 108; 015 kết nối cục bộ 93; 016 bộ sưu tập 102; 017 hỗ trợ 86.
- Đủ 1671/1671 ID manual, hợp nhất tám overlay CP019–022. Dùng CONSOLIDATED_MANUAL.jsonl riêng, không đọc đồng thời với các overlay để tránh trùng.
- Validator gốc chạy trên overlay CP022: Valid 385, Errors 4 (empty vi), Missing 1286. Bốn ô nguồn chỉ chứa U+3000 để căn lề, giữ nguyên chính xác: Page_016_large_0@0000213c, @00002458; Page_016_small_0@000025d8, @0000287c. Không coi đây là lỗi dịch hoặc điền chữ giả. 14 cảnh báo số do ký hiệu thứ tự tròn; kiểm NFKC cả hai phía không sai lệch.
- Kiểm hợp nhất trực tiếp từ tám blob GitHub: 1671 ID duy nhất, fingerprint ID 8fcaf2bf và fingerprint metadata (ID, thứ tự token, số NFKC, số newline cuối) 098a671e, đều khớp nguồn manual cục bộ; đúng 4 ô trống U+3000. Đây là kiểm chữ ký toàn bộ, không phải đã chạy validator Python gốc trên file hợp nhất cục bộ.
- 339 ô CP022 vượt vùng đệm theo ước tính UTF-16LE + NUL, lưu trong MANUAL_BUFFER_REVIEW_CP022.jsonl ở ZIP. Không cắt nghĩa ép buffer.
- Giữ tên cũ, thuật ngữ CP019–021, xu C. Tạm dùng “Máy quay viên nang”, “Từ điển bộ sưu tập” và “Xem trước ô sự kiện”; cần đối chiếu nhãn UI ảnh khi tích hợp. Giữ số điện thoại, giờ hỗ trợ, URL, mã khảo sát theo manual lịch sử; không xác minh chúng còn hoạt động.
- Blob delta: large da711bcc1c179e3f76498461c2844fe8d1127413; small 166dcf6e1bd35d478ecbb9e31f9254de561821e4 (khớp SHA bản cục bộ). Hợp nhất ffe734d3954fe2cb7f8bb0a3c73f7f6835a47578.
- MANUAL_SOURCE.jsonl SHA256 dfe0af61c9b97adf08df4afc978894893c5a83af5d76136e153b214a8c2fce96.
- Không sửa CP001–021, main 2358 ID, ảnh, font, ROM hay texture. Chưa repack, chưa kiểm game.

## Bước tiếp theo

Rà CAN_RA_SOAT theo phạm vi DOC_TRUOC.txt, phân loại text hiển thị / debug / placeholder / khóa kỹ thuật, không tự gộp vào main. Chuẩn bị bộ bàn giao Codex gồm bản dịch chính, manual hợp nhất, overlay ảnh, danh sách 123 ảnh chờ xác minh, ngoại lệ validator và cảnh báo buffer; không coi 100% manual là 100% patch.

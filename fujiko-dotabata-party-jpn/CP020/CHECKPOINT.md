# Fujiko Dotabata Party — CP020

- Kế thừa CP019 (18f27ed0529817a192567fc11bf35c5c0ab0948e). Dịch tiếp Page_005–009, cả large (200 ID) và small (174 ID).
- Xử lý 374 ID mới: 366 chuỗi thay đổi, 8 chuỗi ký hiệu/mã giữ nguyên. Tích lũy 948/1671 (56,73%), còn 723 ID.
- Theo chương: 005 điều khiển 65; 006 luật chơi 46; 007 giao diện 76; 008 thao tác/bản đồ 80; 009 ô bàn cờ 107.
- Giữ các thuật ngữ CP009: đồng đội lấp lánh, điểm F, ô Kết bạn, thưởng dừng đúng ô, Đôrêmini: Tắm sạch nào!, Lưu và tạm dừng. Biên tập theo cụm pane và từng cỡ chữ.
- Validator gốc trên overlay: Valid 374, Errors 0, Missing 1297 (bao gồm 574 ID CP019; overlay độc lập). Không cảnh báo số. So sánh số chuẩn hóa NFKC, thứ tự mã điều khiển và newline cuối: không sai lệch. CP019 xác minh 574 ID duy nhất, fingerprint ID khớp phạm vi nguồn; CP020 không giao ID CP019.
- Ước tính 347 ô vượt reserved_bytes (UTF-16LE + NUL); danh sách riêng trong ZIP CP020, không phải kết quả kiểm tra bố cục thực tế. Không cắt nghĩa để ép buffer.
- MANUAL_SOURCE.jsonl SHA256 dfe0af61c9b97adf08df4afc978894893c5a83af5d76136e153b214a8c2fce96.
- LARGE_005_009.jsonl blob 353e15cc30f9498c6fbef5f0472c81168b3d6792; SMALL_005_009.jsonl blob c802b79aaec3d53af593476520312630a2978705. Cả hai SHA khớp bản cục bộ.
- Không sửa bản dịch chính 2358 ID, ảnh, CP001–019, font, texture hay ROM. Chưa repack/test game.

## Nối CP021
Tiếp Page_010 trở đi của cả JPN_ja_large và JPN_ja_small trong ZIP nguồn Fujiko-DotabataParty-JPN-BoTaiLieu-VietHoa-20261130.zip. Chỉ gộp các overlay CP019 và CP020 theo ID; không dịch lại. Còn 723 ID manual. Đọc theo cụm câu, tôn trọng mã {C0}… và số liệu. Gói CP020 là delta, cần giữ CP019 và các gói trước để bàn giao Codex.

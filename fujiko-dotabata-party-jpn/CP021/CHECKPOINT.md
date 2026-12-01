# Fujiko Dotabata Party — CP021

- Kế thừa CP020 (b93a99103d2cf29ace5b27fb98be53b622d24b1c). Dịch Page_010–013: 178 ID large và 156 ID small.
- Xử lý 334 ID (326 chuỗi thay đổi, 8 ký hiệu giữ nguyên). Tích lũy 1282/1671 (76,72%); còn 389 ID.
- Theo chương: 010 sức mạnh đồng đội 119; 011 minigame/chung kết 50; 012 giới thiệu màn chơi 68; 013 thiết lập Party tự do 97.
- Tên 5 màn chơi đối chiếu CP001–002/CP009. Giữ đồng đội lấp lánh, Hỗ trợ, Phản đòn, điểm F, Đôrêmini: Tắm sạch nào!, Combo và xu C. Hai nhãn số người chơi “1 người”/“Chơi cùng nhau” và nhãn “Chơi chế độ khác” cần đối chiếu UI khi tích hợp. Nút luyện tập trong câu nguồn không có token; mô tả “Nhấn nút trên hình” để không đoán nút cụ thể.
- Validator gốc: Valid 334, Errors 0, Missing 1337 (overlay riêng, bao gồm 948 mục cũ). 14 cảnh báo số do ký hiệu ①–⑥, kiểm chuẩn hóa NFKC ở cả hai phía không sai lệch. Kiểm ID, token, newline cuối: không lỗi. CP019–020 xác minh 948 ID duy nhất, fingerprint b08eee5c đúng phạm vi nguồn; overlay CP021 gồm 334 ID riêng (a07f2959).
- 320 ô ước tính vượt reserved_bytes khi mã hóa UTF-16LE + NUL; danh sách MANUAL_BUFFER_REVIEW_CP021.jsonl trong ZIP. Đây không phải kiểm tra độ vừa khung hoặc test game.
- MANUAL_SOURCE.jsonl SHA256 dfe0af61c9b97adf08df4afc978894893c5a83af5d76136e153b214a8c2fce96.
- LARGE_010_013.jsonl blob 1c04d6642d71c945efef5deb123ae4116ea49acd; SMALL_010_013.jsonl blob 82a6a64bf45435e6e69f3c4f4a55c408a0febad4; đều khớp blob SHA1 tính cục bộ.
- Không sửa bản dịch chính 2358 ID, ảnh, checkpoint cũ, font, texture, ROM. Chưa repack/test runtime.

## Nối CP022

Dịch 389 ID còn lại Page_014–017 (108 + 93 + 102 + 86), cả hai cỡ chữ. ZIP CP021 là delta, kèm nguồn manual và PENDING_CP022.json. Dùng CP019/020/021 trên GitHub để gộp đủ, không dịch lại. Sau khi đủ 1671 ID chạy validator hợp nhất và bàn giao Codex; không tuyên bố đã vá game.

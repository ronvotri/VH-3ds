# Fujiko Dotabata Party — CP011

- Tiếp tục ưu tiên rà soát và dịch chữ trên ảnh; tạm gác manual. Main giữ nguyên 2358/2358 ID từ CP010.
- Đã xem trực tiếp 300 PNG nguồn FFF-IMG-1020–1319: 55 đã chép/dịch, 17 cần kiểm ngữ cảnh/bố cục, 194 không chứa chữ, 34 giữ ký hiệu. Lũy kế 1320/3355 (39,34%): 243 đã chép/dịch, 75 cần kiểm, 901 không chữ, 101 giữ nguyên ký hiệu.
- Nhóm mới gồm logo 6 tác phẩm, thông báo nhận đồng đội và du hành thời gian, máy quay thưởng, từ điển bộ sưu tập, nhãn thứ hạng và thống kê cuối trận. Giữ tên tuổi thơ, thuật ngữ CP009. Chưa sửa pixel PNG.
- Cần kiểm các mảnh chữ 1033/1035 (ジャン), 1072/1074 (trợ từ の và nhãn lượt), 1118/1132 (ガシャ), 1248–1257 (chúc mừng, hạng 1, vô địch); ghép theo layout/animation thay vì dịch từng ký tự. 1085/1086 là ảnh mẫu truyện, 1318/1319 là screenshot cần kiểm hoặc chụp lại sau khi vá. Các ID chờ có trong QA_ANH.json.
- QA: 300 kích thước PNG mới khớp danh mục nguồn, 1320 ID hợp nhất duy nhất đúng thứ tự và đường dẫn, 2358 ID main giữ nguyên byte-for-byte. Blob SHA GitHub 240bd1cb7a7fe2afe9fdb81b296e0a5e69df0abf đã đọc lại và khớp dữ liệu cục bộ (commit 24008871906e5f5d20f37deec998ea19955ba58e).
- Chưa chỉnh texture, repack, vá font, kiểm thử runtime hay dịch pane manual.

## Nối CP012
Tiếp FFF-IMG-1320. Dùng CONSOLIDATED_IMAGE.jsonl (1320 ID) và CONSOLIDATED_MAIN.jsonl (2358 ID) trong ZIP CP011; không nạp trùng bản hợp nhất với batch cũ. Còn 2035 ảnh trong danh mục (1275 UI, 666 model, 94 manual image). Giữ nguyên ký hiệu, đọc trực tiếp PNG, ưu tiên tên tuổi thơ và thuật ngữ đã thống nhất. Đối chiếu UV/layout khi xử lý ảnh chia mảnh và giữ nguyên số, nút điều khiển.

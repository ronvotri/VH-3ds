# Fujiko Dotabata Party — CP012

- Tiếp tục ưu tiên rà và dịch chữ trên ảnh; manual chưa làm. Main giữ nguyên 2358/2358 ID từ CP011.
- Đã xem 300 PNG nguồn FFF-IMG-1320–1619: 90 đã chép/dịch, 21 cần kiểm ngữ cảnh, 117 không chứa chữ, 72 giữ ký hiệu. Lũy kế 1620/3355 (48,29%): 333 đã chép/dịch, 96 cần kiểm, 1018 không chữ, 173 giữ ký hiệu.
- Đối chiếu tiêu đề minigame với MinigameName.btxt, 6 kỹ năng đặc biệt với SkillSelectText.btxt, tên tuổi thơ với CP007–009. Dịch nhãn xếp hạng, thắng/thua, điều khiển, Combo, lời thoại trong ảnh Hyonhyoro 1617–1619. Giữ biểu tượng nút, số và điểm F.
- 21 ảnh chưa chốt được ghi trong QA_ANH.json; chủ yếu là screenshot có chữ nhỏ/bị cắt hoặc hiệu ứng cần chụp lại sau khi vá. Những ảnh có lời dịch nhưng chứa nhãn ghép hoặc screenshot vẫn cần kiểm bố cục runtime. Không thay pixel PNG trong checkpoint này.
- QA: 300 kích thước PNG mới khớp danh mục, 1620 ID hợp nhất duy nhất đúng thứ tự và đường dẫn. 2358 bản ghi main giữ nguyên byte-for-byte. Dữ liệu ảnh GitHub tại commit f51144eaea8ff92104004dc7c14439cef697d5f1 được đọc lại, blob SHA 1a5cd52a1475fa192f7e1d2ac44ecfac1bd5d3f2 khớp file cục bộ.
- Chưa vẽ lại texture, repack, vá font, dịch pane manual hay kiểm thử game.

## Nối CP013
Tiếp FFF-IMG-1620. Dùng CONSOLIDATED_IMAGE.jsonl (1620 ID) và CONSOLIDATED_MAIN.jsonl (2358 ID) trong ZIP CP012; không nạp trùng bản hợp nhất và batch cũ. Còn 1735 ảnh (975 UI, 666 model/effect, 94 manual image). Giữ tên tuổi thơ và thuật ngữ đã thống nhất; đọc PNG gốc trước khi phân loại, kiểm atlas/animation và screenshot trước khi vẽ lại.

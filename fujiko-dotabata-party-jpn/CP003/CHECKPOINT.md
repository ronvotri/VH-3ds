# Fujiko Dotabata Party — CP003

- Main: 200 ID mới từ 01_HOI_THOAI_04/05, trong đó 197 lời thoại và 3 chuỗi kỹ thuật Route04Demo01/02/03 giữ nguyên. Lũy kế 588/2358 ID đã xử lý (24,94%), 500/1106 hội thoại, 88/88 hướng dẫn minigame; còn 1770 ID chính.
- Đã áp dụng văn phong hài hước Gen Z và tên tuổi thơ 8x–9x theo VAN_PHONG_VA_TEN_KIM_DONG.md ở commit 310e9e9f5acea06f4f8deaff72c7d04f28368d60.
- Hiệu đính 388 bản ghi cũ: 38 bản ghi thay đổi (21 đổi tên, 17 sửa văn phong), 5 nhãn ảnh thay đổi. Giữ nguyên CP001/002; overlay ưu tiên hơn bản cũ theo ID. Không dịch tên mã kỹ thuật.
- Ảnh 0160–0239: 80 ID mới, gồm 7 đã chép/dịch, 3 cần ngữ cảnh, 69 không chữ, 1 giữ ký hiệu. Lũy kế 240/3355: 28 đã chép/dịch, 13 cần ngữ cảnh, 192 không chữ, 7 giữ ký hiệu. IMG_0169 còn bong bóng nhỏ trong khung xem trước chưa đọc rõ; không coi đã dịch hết.
- Validator Codex: CP003 200 hợp lệ; bản hợp nhất 588 hợp lệ; 0 lỗi ID/thứ tự thẻ, 0 thay đổi số. 5 file GitHub đã đối chiếu đúng blob SHA với dữ liệu cục bộ.
- Chưa xác minh speaker runtime, tên khoa pháp, nhà trọ Tsuzure, Birdman, Perko và các tên phụ trong ấn bản cũ. Tên dự kiến được ghi trong THUAT_NGU_BO_SUNG.tsv. Không dùng tên dự kiến làm bằng chứng tên chính thức.
- Ba ID kỹ thuật cần kiểm đường gọi: Route02Demo01.btxt#00000, Route02Demo02.btxt#00000, Route02Demo03.btxt#00000; giữ nguyên source trong vi.
- Chưa dịch manual, chỉnh texture, vá font, repack, test runtime.

## Nối CP004
Tiếp CAN_DICH/01_HOI_THOAI_06.jsonl và FFF-IMG-0240. Đọc CP003, áp dụng quy chuẩn tên tuổi thơ. Khi hợp nhất các checkpoint dùng CP001 -> CP002 -> CP003/KET_QUA_MAIN -> CP003/HIEU_DINH/MAIN_OVERLAY (sau cùng). Trong ZIP, CONSOLIDATED_MAIN.jsonl đã hợp nhất 588 ID; không nạp đồng thời file này với các batch/overlay. Với ảnh, CP003/HIEU_DINH/IMAGE_OVERLAY ghi đè theo ID. Giữ source, ID và mã điều khiển. Chạy lại validator.

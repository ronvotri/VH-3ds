# Fujiko Dotabata Party — CP004

- Main: 200 ID mới từ CAN_DICH/01_HOI_THOAI_06.jsonl và 07; 192 dòng nội dung dịch, 8 tên kỹ thuật Route... giữ nguyên. Lũy kế 788/2358 (33,42%); 700/1106 hội thoại, 88/88 hướng dẫn minigame; còn 1570 ID chính.
- Áp dụng văn phong Gen Z và tên tuổi thơ 8x–9x theo VAN_PHONG_VA_TEN_KIM_DONG.md (310e9e9f5acea06f4f8deaff72c7d04f28368d60). Giữ CP001–003 và overlay CP003.
- Ảnh 0240–0319: 80 ID đã rà, 1 đã chép/dịch, 6 cần kiểm ngữ cảnh hoặc độ đọc rõ, 73 không chữ. Lũy kế 320/3355: 29 đã chép/dịch, 19 cần kiểm, 265 không chữ, 7 giữ ký hiệu. Các ảnh 0253, 0255, 0261, 0263, 0285, 0292 chưa chốt; không coi chữ chưa đọc rõ là đã dịch.
- Validator Codex: 200 ID mới hợp lệ; 788 ID hợp nhất hợp lệ; 0 lỗi thẻ/ID, 0 thay đổi số cần rà. Không trùng ID giữa checkpoint; 320 ID ảnh hợp nhất tồn tại trong danh mục nguồn.
- Ba file kết quả GitHub đã khớp blob SHA cục bộ: 06 d94007bab49e1b893dd728d89ca8bd12a70cf13f; 07 00fb0948c7481356077593e1403b0cb3641f4149; ảnh 7505e080f9a9f6ee7d6bebd845053af684e00584.
- Tên Korosuke, Kiteretsu, Konpoko, tên phát minh Lối tắt Thiên Cẩu/Nước nặn hình và cách gọi động vật cần đối chiếu ấn bản Việt cũ. Không khẳng định tên chính thức nếu chưa có căn cứ. Chưa xác minh speaker trong runtime.
- Manual, nhóm CAN_RA_SOAT, chỉnh texture, vá font, repack và kiểm thử game chưa hoàn thành.

## Nối CP005
Tiếp CAN_DICH/01_HOI_THOAI_08.jsonl và ảnh FFF-IMG-0320. Khi hợp nhất dùng CP001, CP002, CP003/KET_QUA_MAIN, CP003/HIEU_DINH/MAIN_OVERLAY, rồi CP004/KET_QUA_MAIN; hoặc dùng CONSOLIDATED_MAIN.jsonl trong ZIP CP004 (788 ID) mà không nạp lại các batch cũ. Tương tự CONSOLIDATED_IMAGE.jsonl đã áp dụng overlay ảnh (320 ID). Tiếp tục chạy validator Codex.

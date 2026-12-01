# Fujiko Dotabata Party — CP023 / CAN_RA_SOAT

Kế thừa CP022 (d9932ac8548bf7ac6d97c1fe6d9afa0f69d48ce5). Đọc đủ 5 file CAN_RA_SOAT trong ZIP nguồn, đối chiếu SHA-256 bản giải nén với ZIP. Rà 419 bản ghi, không thiếu hoặc trùng vị trí nguồn.

- Layout 194: 123 số/ký hiệu, 63 mẫu thiết kế, 8 ô chứa nội dung có nghĩa được chuẩn bị bản dịch dự phòng riêng. Không tự áp dụng; cần thấy chúng xuất hiện ở runtime. Cả 8 bản dịch dự phòng đều vượt text buffer gốc theo ước tính UTF-16LE + NUL.
- ICDB 24: toàn bộ là debugGameName; đối chiếu MinigameName.btxt đã dịch ở CP009. 22 chuỗi trùng nguyên văn, 2 biến thể debug khác tên hiển thị (minigame 11 và 12). Giữ nguyên ICDB.
- BTXT 146: 144 mục CharaDispTest trong PlanTest.btxt, giữ nguyên; 2 ô Operate1/Operate3 rỗng của MGEx14.btxt giữ rỗng. Operate2 đã thuộc main. Không xác nhận PlanTest không bao giờ chạy.
- Code 44: 33 nghi nhiễu dữ liệu, 11 chứa cụm có nghĩa cần xref. Không patch code theo heuristic.
- Lua 11: giữ nguyên khóa hướng CP932 右/左.
- 0 mục được phép tự động patch từ CAN_RA_SOAT. Không sửa main 2358 ID, manual 1671 ID, ảnh 3355 ID hay checkpoint trước.
- LAYOUT_FALLBACK_ONLY_IF_VISIBLE.jsonl có 8 ID; đối chiếu câu Sub50Cutin, tên Thành phố thú nhồi bông đã dùng ở CollectionText và tên công ty trong credit. Không đặt trong thư mục dịch chính.
- REVIEW_INDEX.json chỉ mục hóa đủ 419 dòng theo số bản ghi 1-based và hash nguồn. Gói ZIP CP023 có REVIEW_ALL_419.jsonl chi tiết, ICDB_DISPLAY_CROSSREF.jsonl, QA_CP023.json, script tái tạo báo cáo.
- Chưa có game tích hợp, chưa xác minh runtime, chưa vá font, texture hay repack.

## CP024 — Chuẩn bị bàn giao Codex

Hợp nhất main theo thứ tự overlay đã duyệt, xác minh đủ 2358 ID; manual dùng CP022 consolidated 1671 ID. Chuẩn bị bảng chữ ảnh 617 bản dịch, 2129 ảnh không chữ, 486 giữ ký hiệu, 123 ảnh cần xác minh. Kèm rà CAN_RA_SOAT, ngoại lệ validator, buffer review, hướng dẫn tên tuổi thơ, font audit và checklist tích hợp. Phân biệt dữ liệu đã dịch với patch chơi được. Kiểm tra tên ô Đối đầu/ô đấu và nhãn Bộ sưu tập khi ghép UI.

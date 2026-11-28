# Snack World: Trejarers — FINAL POLISH 032

Rà toàn bộ 32.067 ID ở mức tĩnh, tập trung chuỗi còn ký tự Nhật/tiếng Anh, không lặp rà 109 nhóm của 031. Thêm 6 ID có đủ ngữ cảnh; tổng 218 ID tích lũy trên QA049 (140 Base / 78 Update). Giữ 37 chuỗi Nhật vì là placeholder/test/unused từ nguồn, chưa thể xác nhận hiển thị. Không dịch hàng loạt tên, item, Skill, Mana hoặc nhạc.

- Base SHA-256 đã tính lại: `77c11605dc8e6b8b2b452892652afdc38a2b215ba7620acce44c07d98e191809`.
- CRC của ZIP entry JSONL, 32.067 ID duy nhất, guard source/raw_hex/old_vi, metadata và thứ tự ID: đạt.
- 0 sai khác chuỗi tag dạng góc giữa nguồn và VI sau áp overlay; 0 ký tự U+FFFD. Có 8447 ID khác mẫu xuống dòng nguồn/VI từ dữ liệu hiện có; không mặc định là lỗi và không sửa hàng loạt.
- `delta_032.json`: 6 thay đổi mới, để truy vết.
- `consolidated_029_032_overlay.json`: overlay tích lũy dùng một lần trên QA049 nguyên gốc.
- `residual_review_032.json`: thống kê và inventory ứng viên, không đánh đồng tất cả ứng viên với lỗi chưa dịch.

## Xuất bản tích hợp

Từ thư mục integration, ghép QA049 bằng script có sẵn, giải nén vào thư mục làm việc rồi chạy:

```sh
python FINAL_POLISH_030/apply_consolidated.py /path/QA049_FULL_32067.jsonl /path/QA049_POLISH032.jsonl --overlay FINAL_POLISH_032/consolidated_029_032_overlay.json
```

Đợt 032 đã áp overlay và xác minh dữ liệu thật trong bộ nhớ; chưa chạy Python export, chưa xuất JSONL thành file. Không khôi phục được POLISH 028. Emily/Glace/Doran, nút Start Quest, placeholder xuất hiện hay không và renderer/font vẫn cần xác minh. Chưa phải bản vá chơi được.

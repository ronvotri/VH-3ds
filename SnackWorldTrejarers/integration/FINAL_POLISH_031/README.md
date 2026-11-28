# Snack World: Trejarers — FINAL POLISH 031

Rà đủ 109 nhóm khác biệt còn lại (263 ID). Chỉnh 16 ID trong 13 nhóm; giữ 93 nhóm vì khác biệt hợp lý; tạm treo 3 nhóm có vấn đề UI/font/mapping tên. Sau đợt này, 105 nhóm vẫn có chuỗi VI khác nhau; đó không phải số lỗi chưa sửa. Các khác biệt bố cục và ngôi xưng hợp lý được giữ.

- Base QA049: 32,067 unique IDs, SHA-256 `77c11605dc8e6b8b2b452892652afdc38a2b215ba7620acce44c07d98e191809`.
- 212 ID trong overlay tích lũy 029–031 (136 Base / 76 Update); 0 ID mới chồng với overlay trước.
- `delta_031.json`: thay đổi so với 029–030, chỉ để truy vết, không dùng trực tiếp với applier QA049.
- `consolidated_029_031_overlay.json`: overlay tích lũy, dùng một lần duy nhất trên QA049 nguyên gốc.
- `review_109_groups.json`: từng nhóm, lý do, ID và thống kê QA.

## Xuất JSONL

Từ thư mục integration, sau khi ghép QA049 và giải nén sang thư mục làm việc:

```sh
python FINAL_POLISH_030/apply_consolidated.py /path/QA049_FULL_32067.jsonl /path/QA049_POLISH031.jsonl --overlay FINAL_POLISH_031/consolidated_029_031_overlay.json
````

QA031 đã hợp nhất dữ liệu thật trong bộ nhớ, kiểm tra guard, metadata, thứ tự ID, raw_hex, token và xuống dòng đối với 16 thay đổi mới. Chưa chạy script Python cũ trong môi trường này; chưa xuất file JSONL để tải về, chưa làm font hoặc bản vá chạy trên 3DS. POLISH 028 chưa khôi phục; tên Emily/Glace/Doran và các trường hợp renderer/format đã đánh dấu từ trước chưa xác minh. Không tự thay đổi các tên này.

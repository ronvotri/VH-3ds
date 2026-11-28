# Snack World: Trejarers — FINAL POLISH 033

Tiếp từ commit 6cd2e7821930bc55937abebb29b0c7f0cc52c883. Đọc lại JSONL thực tế (32.067 ID) bằng 11 phần ZIP đầu, xác minh CRC của entry, áp 218 guard cũ. Chỉnh 70 ID thuộc 30 nhóm thoại dài; không trùng overlay cũ. Tổng overlay 288 ID (192 Base / 96 Update). Không sửa metadata, source, raw_hex hoặc thứ tự. Giữ tag, biến, số, biểu tượng tim và mẫu ngắt dòng các dòng đã chỉnh. Rà 293 ID ứng viên Latin từ 032; không dịch cưỡng ép tên/thuật ngữ/tiếng kêu.

Lọc độ dài theo số code point (không phải pixel): 525 ID / 267 nhóm trước, 460 ID / 240 nhóm sau. Danh sách còn lại dùng cho kiểm thử runtime, không mặc định là lỗi. 0 sai khác chuỗi tag góc, 0 U+FFFD. Emily/Glace/Doran giữ nguyên; chưa xác minh spelling từ asset độc lập. Start Quest: 0 dòng menu có chuỗi khớp nguồn/VI; chưa xác minh nhãn hình ảnh.

- delta_033.json: thay đổi đợt này, guard old_vi là bản 032.
- consolidated_029_033_overlay.json: overlay tích lũy, áp một lần trên QA049 nguyên gốc.
- review_033.json: số liệu, danh sách ưu tiên runtime, kết quả rà inventory 032.

## Xuất JSONL

Từ thư mục integration:

```sh
python QA049/assemble_qa049.py
# Giải nén ZIP đã tạo vào thư mục làm việc riêng, rồi:
python FINAL_POLISH_030/apply_consolidated.py /path/QA049_FULL_32067.jsonl /path/QA049_POLISH033.jsonl --overlay FINAL_POLISH_033/consolidated_029_033_overlay.json
```

Chưa chạy Python export trong phiên 033: container không truy cập GitHub trực tiếp. Chưa kiểm tra toàn ZIP hay font/renderer/CFG/repack/3DS. POLISH 028 vẫn thiếu ZIP; không giả định 173 sửa đổi ấy đã hợp nhất. Ưu tiên xuất dữ liệu, pilot và runtime thay vì lặp polish theo chỉ số ký tự.

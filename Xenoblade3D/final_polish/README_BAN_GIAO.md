# Xenoblade Chronicles 3D USA — Votri Valley
## FINAL POLISH 001 | 01/12/2026

Title ID: `000400000F700100` · Nintendo 3DS USA.
Repo: https://github.com/ronvotri/VH-3ds/tree/xenoblade-3d
Base text review: `0ba1ff924b06ca16c7d6b51aebb7f3e6039dc685` (CLOUD_CP040).

**Đây là gói chuyển giao dữ liệu văn bản, không phải patch cài máy.** Không có ROM/CIA, binary gốc, font, texture thực tế hoặc toolchain build trong gói này.

### Trạng thái
- Đã đưa đủ 36.876/36.876 mục vào quy trình rà văn bản (24.067 SB, 3.993 caption, 8.816 BDAT). 9.506 mục khóa giữ nguyên.
- 496/496 batch gốc khớp SHA-256 với CP040: 486 bản đã chạy lại validator tại môi trường hiện tại; 10 batch đầu xác minh byte SHA-256 qua GitHub connector, chưa chạy lại validator gốc cục bộ.
- FINAL_POLISH_001 có 95 key chỉnh sửa riêng (52 SB, 43 BDAT; 36 batch), không sửa bản gốc. Đã kiểm tra cấu trúc của cả 95 bản thay thế. 94 đã kiểm tra với bản kết quả local; Dorothy đã đối chiếu bản kết quả 0003 trên GitHub và validator với source.
- Dorothy (sb:0101c3am.sb:341) được giải quyết dựa trên biến thể 324 và lời thoại 330; vẫn còn 1 mục NEEDS_CONTEXT (Dregs). Sau khi áp dụng overlay và xác nhận full integration, số mục không còn vướng context dự kiến 36.875/36.876. Không dùng con số này để tuyên bố patch chạy ổn.

### Nội dung ZIP
- `Xenoblade3D_ChuyenGiao_Cloud_20261129.zip`: snapshot gốc, 519 checksum, manifest 496 batch, locked, validator và các báo cáo tham chiếu.
- `results/0011.jsonl` đến `0496.jsonl`: 486 batch nguyên trạng, đã đối chiếu hash.
- `CHECKPOINT_CLOUD_CP040.json`: ledger nguyên trạng. Không sửa ledger để làm cho dữ liệu khớp giả tạo.
- `FINAL_POLISH_001.jsonl`: overlay bổ sung; mỗi dòng có key, batch, SHA-256 text trước/sau và một row thay thế theo schema validator. Không đặt overlay vào `results/`.
- `prepare_handoff.py`: ghép và kiểm tra text-only; Python 3.9+ (khuyến nghị 3.11+), thư viện chuẩn.
- `LOCAL_VALIDATION.json`, `POLISH_STATS.json`: kết quả kiểm tra đợt này.
- `GLOSSARY.tsv`, `QA_NOTES.md`, `LOCKED_TERM_REVIEW.tsv`, `TERM_CANDIDATES.tsv`, `DIVERGENT_VARIANTS_REVIEW.json`, `IMAGE_OCR_QUEUE.json`: quy ước, danh mục QA, không phải danh sách lỗi chắc chắn. Danh mục term và variant dựa trên 36.120 mục local trước overlay; 756 mục đầu đã đối chiếu hash và tìm các cụm cần chú ý qua GitHub, chưa xuất danh mục local.

### Codex — làm trên máy local, không sửa CP040
1. Giữ nguyên source và thư mục results gốc. Kiểm tra repo đang dùng đúng `ronvotri/VH-3ds`, nhánh `xenoblade-3d`. Nếu chưa clone: `git clone --branch xenoblade-3d https://github.com/ronvotri/VH-3ds.git VH-3ds`. Đảm bảo commit CP040 có trong lịch sử clone.
2. Giải nén gói này. Từ thư mục giải nén chạy `python prepare_handoff.py --repo "DUONG_DAN_REPO_VH-3ds" --out effective_text` (đổi đường dẫn repo thành đường dẫn thật). Script ưu tiên 486 bản có sẵn và tự lấy 0001–0010 bằng `git show` ở commit CP040; kiểm tra SHA-256 496 batch, 519 source hash, ID/metadata, locked, 95 hash trước/sau và validator. Thiếu file hoặc lệch hash thì dừng, không xuất dữ liệu tích hợp. Có thể thay `--results` bằng thư mục `Xenoblade3D/results` đã có đủ 496 batch.
3. Chỉ tiếp tục khi báo cáo `VALIDATION_REPORT.json` xác nhận đúng 496/496 batch, 95 overlay, 36.876 key và 9.506 locked. `effective_text/results/` chứa các batch hiệu lực; `effective_text/effective_text.jsonl` chứa chuỗi hiển thị đã dựng theo key. Không dùng bản JSONL này như binary game. Không tạo lại snapshot bằng prepare_vi_restyle.py, không dùng Gemma, không đưa dữ liệu Switch vào cấu trúc 3DS.
4. Đối chiếu `QA_NOTES.md`: giải quyết Dregs, xác minh các nhãn trên bản đồ và các ngoại lệ locked. Muốn sửa locked phải có phê duyệt riêng, giữ lịch sử thay đổi.
5. Tích hợp vào pipeline local hiện có đúng bản USA CP013. Kiểm tra SB native bytecode, điều khiển/nhánh, BDAT schema + ID/số và REV/caption; xây fsize.dat bằng công cụ dự án, không tự suy đoán format. Đo thật bằng font trong game (292px, tối đa 3 dòng/trang theo handoff gốc). Xem nguồn texture thật trước khi chỉnh ảnh. Không sửa code.ips, font, binary khi chưa xác định công cụ/mục đích. Không đóng gói ROM/CIA thương mại.
6. Build thử riêng, kiểm thử giả lập và New 3DS/2DS XL thực tế, lưu báo cáo ảnh/screen và lỗi tràn chữ, crash, save/load. Chỉ đánh dấu patch_ready khi các gate local thực sự pass.

### Phạm vi kiểm thử trong phiên Cloud
Script đã chạy `--audit-available` và kiểm tra fail-closed khi thiếu 10 batch; chưa chạy full integration vì bản byte của 0001–0010 không thể materialize vào môi trường hiện tại. GitHub có đầy đủ các batch này. Không tuyên bố đã dựng patch hoặc test game.

# Snack World: Trejarers — INTEGRATION 050

## Kết quả thực tế

Nguồn: commit 416c1517a3c9620bf4759ce7fe45aa0dd2d9ee8e, nhánh vh/snack-world-trejarers.
Đã đọc 17 phần ZIP QA049, xác minh SHA-256 toàn ZIP và CRC của 24 entry. Đã hợp nhất toàn bộ JSONL trong bộ nhớ JavaScript: 32.067 ID duy nhất (18.896 Base / 13.171 Update), 1.868 cặp file/phiên bản, 288 guard source/raw_hex/old_vi hợp lệ. Không đổi metadata hay thứ tự ID. SHA-256 đầu ra JavaScript: 59890d439ac893cd9de370e5e9c4fa38dabe2367f60c9cf74beaa2a30e71dab8 (33.645.604 byte). Không lưu toàn JSONL lên GitHub để tránh nhân bản snapshot.
- verified_export_050.json: báo cáo kiểm tra dữ liệu thực, thống kê và hash.
- pilot_050.jsonl: 123 bản ghi của đủ 7 file CFG pilot, giữ cả metadata; không có ID thuộc overlay 029–033 trong pilot.
- export_050.py: tái lập export từ các file đã lưu trên nhánh, kiểm tra digest và chỉ cho phép thay vi tại ID có guard. Từ chối ghi đè đầu ra.
- Python wrapper đã kiểm tra cú pháp và hàm validate với 8 tình huống mô phỏng: dữ liệu 32.067 dòng hợp lệ, sai hash dataset, sai hash pilot, trùng overlay, sửa metadata, sửa dòng ngoài overlay, guard sai, sai thành phần pilot. Chưa chạy end-to-end Python trên ZIP thật vì container không có truy cập mạng GitHub. Hash Python dự kiến phải trùng hash JS; nếu không, script dừng, không xuất bản. Không coi kiểm thử giả lập là kiểm thử binary.

## Tạo file JSONL cục bộ

Từ thư mục SnackWorldTrejarers/integration, với Python 3.9+:

```sh
python INTEGRATION_050/export_050.py --output ./sw050_export
```

Đầu ra: QA049_FULL_32067.jsonl (gốc không chỉnh), QA049_POLISH033.jsonl (bản hợp nhất), source_manifest.json, pilot_manifest.json, pilot_050.jsonl, export_report.json. Thư mục đầu ra phải chưa tồn tại. Cần clone đúng nhánh trước khi chạy.

## Kiểm tra nguồn binary

Preflight cũ cố ý chỉ nhận SHA-256 QA049 nguyên gốc. Không sửa manifest để ép bản đã polish vượt qua kiểm tra. Dùng bản gốc cho bước xác minh nguồn, sau đó dùng bản hợp nhất đã qua export guard cho trình nhập thử. Các thống kê độ dài trong manifest gốc chưa được cập nhật theo POLISH 033 ngoài báo cáo pilot; không dùng chúng để quyết định kích thước vùng ghi.

```sh
python qa049_preflight.py --dataset ./sw050_export/QA049_FULL_32067.jsonl --manifest ./sw050_export/source_manifest.json --base /path/to/base --update /path/to/update --report ./sw050_export/preflight_result.json
```

Cần nguồn Base/Update đúng hash (archive_a.fa đã giải nén hoặc 7 CFG pilot), và fnt/ft_nrm.xf, fnt/ft_sml.xf từ hai phiên bản. Chạy round-trip không sửa text trước; kiểm tra reference, header, alignment, pool tail và container trước khi nhập 123 dòng. Không ghi đè ROM nguồn.

## Blocker

POLISH 028 (173 ID) và ZIP nguồn ban đầu chưa tìm lại được trong các file truy cập. Không suy ra delta từ số liệu. 9.975 bản ghi có đích UTF-8 dài hơn raw source; 3.440 bản ghi vi khác source nhưng chưa có reference được nhận diện. Đây là chỉ báo kỹ thuật, không phải số lỗi xác nhận. Emily/Glace/Doran giữ nguyên, chưa xác minh tên chính thức. CFG importer, font, renderer, ARC0 repack và runtime chưa được xác minh. Chưa tạo bản vá chơi được.

# Fujiko Dotabata Party (JPN 3DS) — CP024 FINAL HANDOFF

Game: Fujiko F. Fujio Characters Daishuugou! SF Dotabata Party!!
Title ID 0004000000144700; product CTR-P-BFPJ.
Dữ liệu dịch cho Codex, KHÔNG PHẢI patch/CIA đã test. Snapshot nguồn dịch CP023 a4f5473b0eb26ae21240c4a45412397e5edbfe97 trên nhánh vh/fujiko-dotabata-party-jpn.

## Chỉ nạp ba file hợp nhất
- KET_QUA_MAIN/CONSOLIDATED_MAIN.jsonl: 2358 bản ghi, đã áp 39 bản ghi hiệu đính CP003/005; giữ ID.
- KET_QUA_MANUAL/CONSOLIDATED_MANUAL.jsonl: 1671 ô, gồm 4 ô U+3000 căn lề cố ý giữ nguyên.
- KET_QUA_ANH/CONSOLIDATED_IMAGE.jsonl: 3355 ID, 617 có bản dịch, 2129 không chữ, 486 giữ ký hiệu, 123 chưa chốt. Các file trong DANH_SACH_THAM_CHIEU là tập con, KHÔNG nạp thêm như overlay.
- CAN_RA_SOAT: chỉ mục đầy đủ 419 bản ghi theo dòng nguồn; 8 fallback chỉ khi thấy runtime; 11 code cần xref. Không tự động patch bất kỳ bản ghi thuộc nhóm này.

## Đầu vào gốc trên PC
Dùng lại Fujiko-DotabataParty-JPN-BoTaiLieu-VietHoa-20261130.zip (SHA256 2ea67aaaa1333e22f15b74d6a0f4327609f3fcd6b02ab6e9f2223c70143d78ff), gói AnhCanRaSoat-20261130.zip, và dump game đã trích trước đây. Không có ROM, font nhị phân, PNG gốc trong gói kết quả dịch này. Không cần ghép hay tải bất kỳ ZIP CP001–023 nào. Nguồn đã được Codex chuẩn bị trước đó; nếu thất lạc, khôi phục từ game gốc. Ghép metadata theo ID từ KY_THUAT/BTXT_SOURCE.jsonl, KY_THUAT/MANUAL_SOURCE.jsonl, DICH_ANH/IMAGE_REVIEW.jsonl, giữ references, raw_hex, controls, path, offset. Đọc DOC_TRUOC.txt, KY_THUAT/DUONG_DI_REPACK.txt, BAO_CAO/FONT_AUDIT.json trong ZIP nguồn.

## Quy tắc bắt buộc
Bảo toàn ID, mã C0... theo thứ tự, biến, số, mã kỹ thuật, metadata. Giữ tên tuổi thơ 8x–9x như quy chuẩn. Không dịch lại 4029 mục đã có. Không rút câu chỉ để vừa buffer; mở rộng/rebuild có kiểm bounds. Tạm giữ tên phụ và credit Nhật chưa xác minh.

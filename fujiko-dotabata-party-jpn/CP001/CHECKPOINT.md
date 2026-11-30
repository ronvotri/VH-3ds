# Fujiko F. Fujio Characters Daishuugou! SF Dotabata Party!! — CP001
Việt hóa bởi Votri Valley. Japan / CTR-P-BFPJ / Title ID 0004000000144700.
Ngày 30/11/2026. Đây là dữ liệu dịch, chưa phải patch.

## Tiến độ
- Main: 188/2358 (100 hội thoại, 88 hướng dẫn minigame). Còn 2170.
- Ảnh: 80/3355 (IMG_0000–0079): 18 đã chép/dịch, 6 cần kiểm ngữ cảnh, 53 không chữ, 3 giữ ký hiệu. Chưa chỉnh texture.
- Manual: 0/1671. CAN_RA_SOAT: chưa xử lý, giữ riêng.
- Validator gốc: 188 hợp lệ, 0 lỗi ID/mã điều khiển, 0 thay đổi số cần rà. Đối chiếu ID ảnh: 0 trùng, 0 ID lạ.
- Git blob SHA đối chiếu với kết quả local:
  - 01_HOI_THOAI_01.jsonl: 6ef2b87adb7a245278c333a5c854d1fc91eafa36
  - 02_HUONG_DAN_MINIGAME_01.jsonl: 45b238a7a169609e2b3098d801c52215449bf98d
  - IMAGE_REVIEW.jsonl: af5c3b8e6e0fd66ab6487a307f1787b33d52a8dd
  - THUAT_NGU.tsv: 42f3d75d830e19a72b26276d296dee89fa2ba365
- MGEx14 có ID không liên tục (00000, 00001, 00002, 00004, 00006); đã sửa bản đồng bộ GitHub để trùng khớp ID nguồn.
- Nguồn gốc mô tả ngưỡng xúc xắc ở OpeningStage01#00021 và #00024 vừa >= vừa <=; giữ ý gốc, cần test trường hợp bằng ngưỡng.
- Tên Roman hóa và một số bảo bối trong THUAT_NGU.tsv là dự kiến, chưa xác minh tên phát hành Việt Nam. Giữ giọng vui tươi, không áp văn phong Gen Z của dự án khác.
- Các ảnh cần kiểm: IMG_0028, 0029, 0038, 0043, 0052, 0072. Các ID còn lại chưa xem, không tự điền.
- Chưa vá font, repack, build hoặc test runtime. Không đưa ROM, nguồn tài nguyên nhị phân hoặc ZIP ảnh lên GitHub công khai.

## Nối phiên
1. Mở 2 ZIP nguồn ngày 30/11/2026, đọc QUY_TAC_DICH.txt.
2. Tiếp CAN_DICH/01_HOI_THOAI_02.jsonl, giữ cả 188 ID đã dịch; nhóm minigame không dịch lại.
3. Tiếp HINH_ANH/CONTACT/PAGE_003.jpg từ FFF-IMG-0080; mở PNG gốc trước khi chép chữ.
4. Sau main, xử lý manual riêng. Rà PlanTest/layout/debug riêng, không dịch khóa Lua.
5. Chạy validator sau mỗi checkpoint, đối chiếu ID nguồn chứ không tự sinh ID.

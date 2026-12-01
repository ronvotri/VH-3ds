# QA trước khi build (FINAL POLISH 001)

## P0 — bắt buộc
- Xác minh 10 batch 0001–0010 bằng commit CP040 và validator gốc ngay khi local lấy được bytes. SHA-256 đã kiểm tra trên GitHub; riêng 0005 có kết quả đọc lần đầu lệch, đọc lại raw khớp `fadaa9421c2dac630e8568c325bb1af386cd857a81e67c3c91f82b54b2e7911a`, cùng blob `439eb22f495c5bf931c85df80f5e1a5782dbf2b8` từ CP002. Không thay nội dung hoặc ledger.
- `bdat:BTL_skilllist:98:rvs_caption`: nguồn Anh và Việt đều là `Dregs`, hàng liền trước là caption của hiệu ứng kỹ năng. Chưa có metadata xác định vai trò hiển thị hoặc placeholder; không tự dịch thành Cặn Bã/Tạp Chất hay tên kỹ năng. Kiểm tra BTL_skilllist thực tế và chỗ dùng ID 98; nếu nội bộ không hiển thị thì KEEP có lý do, nếu hiển thị thì dịch theo chức năng. Vẫn là NEEDS_CONTEXT.
- Các thay đổi mới không ghi đè locked. `LOCKED_TERM_REVIEW.tsv` chỉ là đề xuất xem lại; phải có duyệt riêng. Ví dụ Topple trong caption, Gai trong Aura Rage, tinh thần chiến đấu trong hội thoại. Không sửa hàng loạt.
- Validator text-only không đo độ rộng glyph, không xác minh flow điều khiển của ROM hay nghĩa gameplay. Cần đo bằng font và giới hạn 292px / tối đa 3 dòng mỗi trang; chú ý các trang khôi phục từ native_english và nhánh lựa chọn.
- Kiểm tra lại báo cáo audit cũ CP014_INTERNAL_STRING_CHANGES, CP014_MIXED_ENGLISH, CP014_UNCHANGED_ENGLISH. Chúng thuộc baseline cũ, không phải lỗi chắc chắn của bản hiệu lực. Không đổi `cylinder_name`, `rlt_job` hoặc field nội bộ khi chưa rõ vai trò.

## P1 — thuật ngữ, bối cảnh
- Art/Đặc Kỹ: dùng Art cho ordinary Art; Đặc Kỹ cho Talent Art theo thoại khóa. Các tên Art/Skill/Item/Monster vẫn giữ English. Spike dùng Phản Kích trong gameplay; gai vật lý không đổi. Tension dùng khí thế (căng thẳng đời thường không đổi). Affinity dùng độ tương hợp khi nói về cơ chế; thân thiết tự nhiên trong thoại, Burst Affinity và Battle Start Affinity giữ thuật ngữ riêng.
- Kiểm tra tên trên bản đồ local: San Hô Cạn (Hovering Reef), Tượng Sororal, Xưởng Ngọc, Ngã Ba Watchpoint, Lăng Mộ High Entia, Tay Rời, Khu Phế Liệu Bạc/Bãi Phế Liệu, Quận Judicial, Ngón Tay 2/4, Mái Bãi Tập. Không mặc định tên dịch tạm là nhãn map đã duyệt.
- Cấp bậc quân sự cần so sánh với NPC/metadata, đặc biệt Lieutenant/Raoul, Crown Princess/Trữ Đế, Regent/Quan Nhiếp Chính. Không gán một nghĩa cho mọi cảnh.
- `DIVERGENT_VARIANTS_REVIEW.json`: các cặp nguồn Việt/Anh giống hệt nhưng bản hiệu lực khác nhau; không tự động coi là lỗi. Có thể cùng câu ở NPC khác, quan hệ khác hoặc khác xuống dòng. 6 nhóm mô tả Replica Monado đã đồng nhất có chọn lọc; các khác biệt còn lại chỉ là ứng viên rà.
- Chuỗi menu/thông báo Wii có trong dữ liệu 3DS: xác minh có được gọi ở runtime hay không; không đổi hệ máy bằng suy đoán.

## P1 — ảnh
- ALL_IMAGES.json của gói gốc chứa 2.921 mục texture; 736 mục có kết quả OCR, thuộc 241 đường dẫn. OCR có thể nhận nhầm số, ký hiệu, icon. `IMAGE_OCR_QUEUE.json` là danh sách kiểm tra; không có pixel thật, không xác nhận 736 ảnh cần Việt hóa.
- Ưu tiên tutorial, menu common/partystate/passiveskill/artslist, title, battle hints, collection và các nhãn map có chữ hiển thị. Mở từng texture thực tế, đối chiếu hash gốc, bảo toàn kích thước, palette/alpha, compression, container offsets. Không chỉnh chữ chỉ từ OCR.

## P2 — nghiệm thu local
- Chạy validator text đầy đủ sau overlay; kiểm tra khóa, số bản ghi, field, numeric/ID, schema, tag/branch, font glyph, fsize.dat và patch output.
- Kiểm thử fresh save và save cũ, khởi động, menu/battle, Tâm Sự (đủ nhánh), nhiệm vụ liên hoàn, chuỗi tấn công, di cư Thuộc Địa 6, trao đổi đồ, cuối game, caption cutscene, ngắt dòng và text box.
- Không tự phát hành khi còn lỗi crash, tràn chữ nghiêm trọng, sai điều kiện nhiệm vụ, lỗi font hoặc chưa kiểm thử thiết bị thật.

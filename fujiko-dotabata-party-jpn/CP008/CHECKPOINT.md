# Fujiko Dotabata Party — CP008

- Main: 351 ID mới từ CAN_DICH/04_NHAN_VAT_NANG_LUC_01–04.jsonl. Hoàn thành toàn bộ nhóm nhân vật/năng lực, gồm 67 đồng đội (268 mục mô tả, tên nguồn truyện, lời kích hoạt và scout; 67 tên nhân vật; 16 thông báo/điều khiển). Lũy kế 1966/2358 (83,38%); còn 392 ID chính: sự kiện/bàn cờ 257, giao diện/khác 135.
- Giữ CP001–007 và overlay trước đó. Dùng đúng tên tuổi thơ đã chốt, đồng nhất tên trong bộ sưu tập. Lời kích hoạt dí dỏm, không đổi cơ chế, số lượng hoặc điều kiện. Ô Kết bạn (フレンドメーカーマス) là thuật ngữ dự kiến, cần đối chiếu nhóm bàn cờ ở CP009; tên phụ chưa xác minh bản Việt cũ tiếp tục ghi là tạm.
- Ảnh 0560–0639: 80 ID đã xem từ PNG nguồn, 5 đã chép/dịch, 11 cần kiểm ngữ cảnh/animation, 56 không chữ, 8 giữ ký hiệu. Lũy kế 640/3355: 55 đã chép/dịch, 46 cần kiểm, 521 không chữ, 18 giữ ký hiệu. Các mảnh 0566, 0567, 0571–0573, 0601–0604, 0618, 0620 chưa chốt; không thay từng chữ rời trước khi kiểm animation. Chưa chỉnh PNG.
- Validator Codex: 351 ID mới và 1966 ID hợp nhất hợp lệ; 0 lỗi ID/thẻ, 0 cảnh báo số. Đối chiếu danh sách ID mỗi batch đúng thứ tự nguồn, không trùng ID giữa checkpoint. 640 ID ảnh hợp nhất có trong danh mục nguồn. Năm file kết quả đã đọc lại trên GitHub và khớp blob SHA cục bộ.
- Blob SHA Git: batch 01 a94a832ae2b76b8810cb01dcfa3fed9306098371; 02 38cce4a8439634ed8fe02b410a878be6b1e1052a; 03 855d22a1d9cd957e604cb887096baf6595f5b0c9; 04 9309fdb77afde99df39c20e873dfc7ea24a00027; ảnh 88d1231fa3a3c7d79eb64635c5acca68bbf350ca.
- Chưa xác minh người nói hoặc độ dài UI trong game. Manual, CAN_RA_SOAT, sửa texture, vá font, repack và kiểm thử game chưa hoàn thành.

## Nối CP009
Tiếp CAN_DICH/05_SU_KIEN_VA_BAN_CO_01.jsonl và FFF-IMG-0640. Ưu tiên hoàn tất 257 sự kiện/bàn cờ và 135 giao diện/khác. Dùng CONSOLIDATED_MAIN.jsonl (1966 ID) và CONSOLIDATED_IMAGE.jsonl (640 ID), không nạp trùng các batch/overlay cũ. Đối chiếu tên ô, vật phẩm, sức mạnh đồng đội và minigame với bản đã dịch. Chạy validator sau mỗi nhóm; không sửa mã kỹ thuật.

# Fujiko Dotabata Party — CP007

- Main: hoàn thành nhóm bộ sưu tập, 421 ID mới từ CAN_DICH/03_BO_SUU_TAP_01–05.jsonl. Lũy kế 1615/2358 (68,49%); hội thoại 1106/1106, minigame 88/88, bộ sưu tập 421/421. Còn 743: nhân vật/năng lực 351, sự kiện/bàn cờ 257, giao diện/khác 135.
- Giữ CP001–006 và các overlay trước đó. Áp dụng tên tuổi thơ 8x–9x; lời giới thiệu nhân vật vui tươi, nhãn UI gọn, không thêm tình tiết.
- Ảnh 0480–0559: 80 ID mới, 5 đã chép/dịch, 4 cần kiểm ngữ cảnh, 70 không chữ, 1 giữ ký hiệu. Lũy kế 560/3355: 50 đã chép/dịch, 35 cần kiểm, 465 không chữ, 10 giữ ký hiệu. Chưa chốt IMG_0502, 0507, 0509, 0558. Chưa chỉnh texture.
- Validator Codex: 421 ID mới và 1615 ID hợp nhất hợp lệ; 0 lỗi ID/thẻ, 0 cảnh báo số sau rà số viết bằng chữ Nhật, không trùng ID. Đối chiếu đúng toàn bộ ID bộ sưu tập trong ZIP nguồn. Sáu file kết quả GitHub khớp blob SHA cục bộ.
- SHA Git: batch 01 64c20f7112d8d602ce0b809e285e43b84228f0e9; 02 8f7075616ae3859b0a73ca3832522a14ef276d1e; 03 4dea28357df65c53db88816c74c5327c606ccf85; 04 93b8dfd149b0ca6d350a12993621d79b34077a7f; 05 868f547273ea209875754413893f22e031ec1ba9; ảnh e01d8b26070ed35c61dec397aa7022291d03ec79.
- Tựa truyện dài ưu tiên các tên quen thuộc thời 1990–2000. Một số tên có nguồn trực tiếp từ NXB, một số có tư liệu cộng đồng; không khẳng định mọi tên là tựa chính thức của mọi ấn bản. Các tựa truyện ngắn, tên bảo bối hiếm và nhân vật phụ chưa xác minh ấn bản cũ là bản dịch/roman hóa dự kiến; cần rà trước phát hành. Tên đầy đủ của một số nhân vật Đôrêmon còn giữ họ/tên Nhật bên cạnh biệt danh tuổi thơ. Kiểm độ dài các hồ sơ và tiêu đề trên màn hình 3DS.
- Chưa dịch manual, CAN_RA_SOAT; chưa chỉnh texture, vá font, repack, test runtime.

## Nguồn đối chiếu tên cũ
- https://nxbkimdong.myharavan.com/blogs/su-kien/ai-con-nho-nhung-cuon-truyen-tranh-doremon-dau-tien-o-viet-nam-khong-g
- https://nhandan.vn/hanh-trinh-32-nam-chu-meo-may-doraemon-den-voi-tre-em-viet-nam-post832110.html
- https://vnexpress.net/32-nam-truyen-tranh-doraemon-den-viet-nam-4794109-p2.html
- https://dovanbinh.violet.vn/entry/showprint/entry_id/5901560 (danh sách cộng đồng)
- https://rungbachduong.wordpress.com/2007/01/04/doraemon-part-7-truyen-dai-tinh-hoa-cua-doraemon-p-1/ (tư liệu độc giả cũ)
- https://nlv.gov.vn/dmdocuments/tmqg-2009_Phan2.pdf (thư mục 2009, tên Thành phố thú nhồi bông và Lạc vào thế giới côn trùng; tra lại bản in khi cần)

## Nối CP008
Tiếp CAN_DICH/04_NHAN_VAT_NANG_LUC_01.jsonl và FFF-IMG-0560. Dùng CONSOLIDATED_MAIN.jsonl (1615 ID) và CONSOLIDATED_IMAGE.jsonl (560 ID) trong ZIP CP007, không nạp trùng các batch cũ. Đối chiếu tên trong CollectionText.btxt và THUAT_NGU_BO_SUNG.tsv; phân biệt tên nhân vật, tên tác phẩm, tên kỹ thuật. Giữ nguyên mọi biến và thông số kỹ năng, chạy validator.

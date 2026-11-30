# Fujiko Dotabata Party — CP010

- Theo yêu cầu mới, ưu tiên rà soát và dịch chữ trên hình ảnh; tạm gác manual. Main CP009 giữ nguyên 2358/2358 ID.
- Rà trực tiếp 300 PNG nguồn FFF-IMG-0720–1019: 123 đã chép/dịch, 2 cần kiểm ngữ cảnh, 133 không chứa chữ, 42 giữ nguyên ký hiệu. Lũy kế 1020/3355 (30,40%): 188 đã chép/dịch, 58 cần kiểm, 707 không chữ, 67 giữ nguyên ký hiệu.
- Hoàn thành danh sách chữ của 4 logo màn chơi 3–6, nhãn kỹ năng/hiệu ứng, menu/nút bấm và đủ 67 nhãn tên đồng đội IMG_0875–1007 (các ID lẻ). Tên đồng đội đối chiếu trực tiếp với SubCharaName.btxt nguồn và bản dịch CP008/CP009. Tên phụ chưa xác minh bản Việt cũ giữ theo quy chuẩn hiện tại; không coi tên dự kiến là tên đã xác minh.
- IMG_0759 là họa tiết có nét bị cắt; chưa xác định có chữ hay chỉ là nền. IMG_0803 là atlas chữ bị cắt; cần đối chiếu vùng UV/bố cục để khôi phục câu đầy đủ. Không đoán phần thiếu. Giữ số, chữ F/SF, COM, biểu tượng A/B, ký hiệu trang phục; ưu tiên dịch nhãn chữ rõ và kiểm độ dài khi vẽ.
- QA: 300 PNG mới đã đối chiếu kích thước nguồn; 1020 ID hợp nhất duy nhất, đúng đường dẫn PNG trong danh mục; các mục chép/dịch mới có chữ nguồn và bản Việt. Blob SHA dữ liệu GitHub 4d1ecd47deb85b801bc83c968a450cd7d5e7f1d0 khớp bản cục bộ.
- Chỉ hoàn thành tài liệu dịch và phân loại ảnh, chưa sửa pixel/texture, repack, font hoặc test runtime. Manual chưa làm.

## Nối CP011
Tiếp FFF-IMG-1020 trở đi. Ưu tiên các texture UI có chữ, tiếp tục theo thứ tự ID. Sau FFF-IMG-2594 còn 666 FFF-MODEL và 94 FFF-MANUAL-IMG, không bỏ sót chữ tượng thanh và screenshot. Dùng CONSOLIDATED_IMAGE.jsonl (1020 ID) trong ZIP CP010 và CONSOLIDATED_MAIN.jsonl (2358 ID, nguyên vẹn từ CP009); không nạp trùng bản hợp nhất và batch cũ. Giữ tên tuổi thơ 8x–9x và thuật ngữ CP009; đọc PNG nguồn trước khi phân loại. Chưa cần chuyển sang dịch pane manual cho tới khi hoàn tất ưu tiên ảnh.

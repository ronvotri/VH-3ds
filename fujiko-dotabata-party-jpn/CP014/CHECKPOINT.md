# Fujiko Dotabata Party — CP014

- Tiếp tục ưu tiên hình ảnh, tạm gác manual. Main giữ nguyên 2358/2358 ID từ CP013.
- Đã xem trực tiếp 300 PNG nguồn FFF-IMG-1920–2219: 31 đã chép/dịch, 3 cần kiểm ngữ cảnh, 205 không chứa chữ, 61 giữ ký hiệu. Lũy kế 2220/3355 (66,17%): 432 đã chép/dịch, 101 cần kiểm, 1379 không chữ, 308 giữ ký hiệu.
- Nội dung mới: 6 logo tác phẩm trong trò ghép thẻ, nhãn đếm lượt, tên 6 nhân vật, thẻ đi trước/đi sau, màn chọn nhân vật và nút điều khiển. Giữ nguyên sprite, biểu tượng trang phục, nút và chữ số. Logo nhỏ 58x28, nhãn tên 64x24 và sức mạnh đồng đội 84x28 cần kiểm bố cục khi vẽ lại; không cắt mất nghĩa hoặc tự đổi kích thước texture.
- 3 ảnh chờ kiểm tra: IMG_2152, IMG_2153, IMG_2154 (biển hiệu nhỏ trong phong cảnh; IMG_2154 đọc được TOY, các chữ còn lại chưa xác nhận). Chưa sửa pixel PNG.
- QA: 300 kích thước PNG mới khớp danh mục, 2220 ID ảnh hợp nhất đúng thứ tự và đường dẫn, không trùng. 2358 bản ghi main giữ nguyên byte-for-byte. Blob SHA a469b0a81491ec1786e9ec26e9d0b402b8cb2b12 đã đọc lại từ GitHub và khớp cục bộ tại commit 9836c7d83de92a046b3c4a9e78e9ac7ae4bbc85f.
- Chưa sửa texture, repack, vá font, dịch pane manual hoặc kiểm thử game. Không coi tiến độ rà ảnh là tiến độ vẽ lại texture.

## Nối CP015
Tiếp FFF-IMG-2220. Dùng CONSOLIDATED_IMAGE.jsonl (2220 ID) và CONSOLIDATED_MAIN.jsonl (2358 ID) trong ZIP CP014; không nạp trùng bản hợp nhất và batch cũ. Còn 1135 ảnh (375 UI, 666 model/effect, 94 manual image). Ưu tiên hoàn tất 375 ảnh UI, đọc PNG gốc trước khi phân loại, giữ tên tuổi thơ và thuật ngữ đã thống nhất. Kiểm atlas, nhãn ghép, animation và screenshot trước khi vẽ lại.

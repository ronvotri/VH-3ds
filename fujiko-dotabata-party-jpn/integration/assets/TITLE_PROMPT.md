# Logo tiêu đề — yêu cầu và nguồn

Chủ dự án yêu cầu vẽ lại theo ảnh mẫu có chữ “Tinh Hoa Hội Tụ!”.
Ảnh được tạo bằng công cụ imagegen tích hợp, nền trong suốt. Đây là logo riêng,
không phải ảnh chụp đã chạy trong game; hình nhân vật gốc được giữ trong game.

Prompt đã dùng:

> Use case: text-localization / logo-brand. Edit target is Image 1: the Japanese logo and overlaid tiny credit. Image 2 is the user's approved style reference, particularly the beautiful Vietnamese wordmark at its bottom, NOT a request to redraw its characters. Create a replacement standalone Nintendo 3DS title logo on TRUE TRANSPARENT BACKGROUND. Remove the gray rectangle, ALL Japanese lettering, and the old tiny overlapping credit. Redraw the wordmark in the same joyful polished comic game-logo style as the bottom of Image 2: puffy white cloud backing, cyan border, heavy dark navy outline, thick clean rounded slanted lettering, cyan blue for 'Tinh Hoa', sunny yellow/orange for 'Hội Tụ', magenta exclamation, subtle comic halftone accents and a couple small yellow stars. Layout compact horizontal approximately 2.1:1, no tall poster, no characters, no background scene, no console mockup, no new objects besides the cloud/star logo elements. Exact text: top small dark-blue heading 'Fujiko F. Fujio:'; center by far largest 'Tinh Hoa Hội Tụ!'; below on its own clearly separated red ribbon, exact white text 'Việt hóa bởi Votri Valley'. Correct Vietnamese accents must be clear, centered and unclipped. The ribbon replaces the reference's generic 'Việt Hóa' wording. Full logo including ribbon within canvas with generous transparent edge margins, no cropped edges. Make readable at the final small 296x144 pixel game size: broad simple strokes, avoid tiny fine decoration, credit should have its own solid contrasting backing and never overlap the title. Do not include any other text, do not include 'SF', English Translation, watermarks, Japanese or extra slogans.

File `TinhHoaHoiTu-title-v1.png` có SHA256
`5020c12bb0261d72aa6d640c050162285f8b0ba992be602bc123a3c31ef7a32f`.
Để giữ độ chính xác, không dựng lại ảnh bằng prompt khi build; dùng đúng PNG đã lưu.

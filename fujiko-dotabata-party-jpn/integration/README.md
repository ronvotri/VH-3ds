# Tích hợp hiện tại: CP027

Xem [CP027/README.md](../CP027/README.md) để biết tiến độ hiện tại.
Build mới: `python integration/build_cp027.py --project "DU_AN_GOC" --out "THU_MUC_MOI"`.
Các mục CP025 dưới đây được giữ làm lịch sử kỹ thuật, không phải số liệu hiện tại.

# CP025 — tích hợp kỹ thuật từ dữ liệu CP024

**Chưa phải bản Việt hóa hoàn chỉnh hoặc bản đã test game.**

Đã chèn 2.358 bản ghi chính vào 485 BTXT; kiểm toàn bộ 486 BTXT/2.504 chuỗi,
giữ 146 mục thử nghiệm/rỗng. Writer nối pool và cập nhật pointer, không đoán
ý nghĩa descriptor hoặc ghi tràn buffer. No-op trả đúng byte nguồn; parse và
đọc lại toàn bộ chuỗi, nhãn, biến thể, descriptor và control sau khi ghi.

Ba CFNT trong game đã bổ sung đủ 134 chữ Việt hoa/thường. Giữ các glyph Nhật,
icon và mapping gốc; main/bold sử dụng Noto Sans SemiBold cho cùng một bộ Latin.
Minifont giữ các glyph cũ. TTF và giấy phép SIL OFL nằm trong assets/font.
Không cần Shared Font Tool cho ba font game này. Font nhỏ vẫn cần kiểm độ rõ
ở kích thước thật. Không sửa font hệ thống hay ExeFS.

78 ảnh chữ đơn đã được dựng theo whitelist có kiểm tra nguồn. Giữ kích thước,
format RGBA4/RGBA8/LA8, alpha và padding; chèn lại vào 36 DARC. Không áp dụng
whitelist này cho hình truyện, nút có icon, ảnh chụp UI hoặc logo nhiều mảnh.
Ảnh 0725 là ETC1A4, chưa chèn để tránh tự đổi format. Các PNG nguồn không bị sửa.

Logo mới **Tinh Hoa Hội Tụ!** theo mẫu chủ dự án, kèm **Việt hóa bởi Votri Valley**
đã chèn vào resource logo 296×144. Hai mảnh chữ Nhật chồng phía trước được làm
trong suốt. Layout, animation, hình nhân vật, nền và copyright giữ nguyên.
Xem prompt/nguồn trong assets/TITLE_PROMPT.md. Cần kiểm animation trong game.

Manual: 1.671 ô đã được kiểm ID/control/số (NFKC cả hai phía), 4 ô U+3000 giữ
đúng ID. 62 layout đã mở rộng buffer và đọc lại; 1.438 ô vượt buffer nguồn.
Chỉ lưu trong private-manual-layouts của candidate, **không** đưa vào Luma:
manual là content riêng và hiện dùng cbf_std.bcfnt của hệ thống. Chưa xác minh
đường nhúng font riêng và cài manual; không công bố manual đã Việt hóa chạy được.

## Build

Python 3, dependencies trong requirements.txt. Cung cấp thư mục dự án gốc đã
bóc sẵn gồm local-original, ban_giao và khao_sat. Công cụ đọc dump chủ sở hữu,
không chứa ROM, boot9, OTP hoặc font gốc. Chỉ dùng ba CONSOLIDATED của CP024.

```powershell
python integration/build_all.py --project "DUONG_DAN_DU_AN_GOC" --out "THU_MUC_CANDIDATE_MOI"
```

Thư mục đích phải chưa tồn tại. Luma/Title ID: 0004000000144700.
Không coi kết quả build là bản phát hành đã kiểm thử.

## Còn phải làm

- Còn 539/617 ảnh đã dịch chưa chèn (gồm hình truyện, ảnh UI cần chụp lại,
  manual và model); trong 123 ảnh chờ, ba fragment tiêu đề được thay bằng thiết
  kế mới theo yêu cầu chủ dự án, 120 ảnh còn cần kiểm. Không cộng logo mới vào
  số 78 ảnh dịch đã chèn để che phần thiếu; ba fragment cũ được theo dõi riêng.
- 8 layout fallback và 11 code xref của CP023 vẫn chưa tự động sửa.
- Kiểm boot/new game/menu, 6 bàn, 24 minigame, thắng/thua, collection,
  save/load, overflow, multiplayer và máy thật. Chưa thực hiện kiểm runtime.
- Cần kiểm font/word-wrap và bố cục thực, không suy ra từ ảnh preview dựng tĩnh.

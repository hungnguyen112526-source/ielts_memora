# IELTS Memora — hệ thống thiết kế (nguồn sự thật duy nhất)

Khóa bởi Hallmark (`redesign: full`, phạm vi `app`). UI/UX Pro Max chỉ dùng để tra cứu (ux, chart, typography), không dùng `--design-system`.

## Nền tảng
- **Thương hiệu:** xanh `oklch(54.6% 0.215 263)` (từ `assets/logo.svg`). Giữ nguyên.
- **Font:** Be Vietnam Pro cho cả tiêu đề và nội dung (có bộ chữ Việt). Tiêu đề 700, tracking −0.02em.
- **Chế độ sáng/tối:** `light-dark()` trong `assets/tokens.css`; engine khai báo riêng trong `engine/reader/index.html` (chạy trong iframe) nhưng cùng bảng màu.
- **Khoảng cách:** bội số của 4px. **Bán kính:** thẻ 20px, ô nhập/nút 12px, pill chỉ cho nút và nhãn.

## Quy tắc cứng
1. Không màu viết cứng ngoài token (kể cả `#fff`). Test `tests/test_ui_assets.py` kiểm tra.
2. Chuyển động chỉ `transform`/`opacity` (thanh tiến độ dùng `clip-path`). Mọi `@keyframes` phải có đường lui `prefers-reduced-motion`.
3. Màn làm bài giữ yên tĩnh: chỉ có hộp thoại, đồng hồ nhịp ở giai đoạn cuối và số kết quả đếm tăng.
4. Không nhãn in hoa giãn chữ, không chữ gradient, không bịa lời chứng thực.
5. Không dựa vào font biểu tượng cho thành phần mình tự vẽ (dùng SVG/CSS).
6. Biểu đồ đường chỉ vẽ từ 4 lần làm trở lên; ít hơn dùng thẻ số. Luôn kèm câu tóm tắt cho trình đọc màn hình.

## Tương thích
Streamlit `>=1.52,<2`. Không dùng tham số chỉ có ở bản mới (ví dụ `key` của `st.expander`). Kiểm tra bằng `AppTest` trên bản thấp nhất và mới nhất.

## Lệnh kiểm tra
`pytest -q tests` · `node tests/engine_smoke.js` · `sloplint` (Hallmark) trên `assets/memora.css`, `assets/tokens.css`, `engine/reader/index.html`.

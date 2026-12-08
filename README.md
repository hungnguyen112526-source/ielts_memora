# IELTS Memora

Web luyện IELTS bằng Streamlit: Ngữ pháp, Reading, Listening, Writing, Speaking, có đăng nhập và lưu tiến độ theo tài khoản.

## Chạy thử

```bash
pip install -r requirements.txt
streamlit run app.py
```

Lần đầu mở web, bấm **Tạo tài khoản**. Dữ liệu người dùng nằm trong file `memora.db` (SQLite, tự tạo).
Muốn đặt file ở chỗ khác: `MEMORA_DB=/duong/dan/memora.db streamlit run app.py`.

Giao diện làm bài dùng Tailwind CSS đã build sẵn (`engine/reader/tailwind.css`) và font Be Vietnam Pro từ Google Fonts (không tải được thì dùng font hệ thống). Bảng màu Tailwind của engine đọc từ biến `--c-*` (`tools/tailwind/palette.js`, `input.css`). Sửa class trong `engine/reader/index.html` thì chạy lại `tools/tailwind/build.sh` (cần Node).

Giao diện chung: token màu/font ở `assets/tokens.css`, quy tắc CSS ở `assets/memora.css` (nạp bởi `core/ui.py`), màu theme Streamlit ở `.streamlit/config.toml`; logo ở `assets/`. Màn làm bài chiếm trọn chiều cao cửa sổ, các nút Danh sách đề / Đề trước / Đề sau nằm ngay trong header của engine. Yêu cầu Streamlit từ 1.52.

## Cấu trúc

```
app.py                  Điều hướng + chặn chưa đăng nhập
views/                  Mỗi mục một file: home, reading, grammar, listening, writing, speaking, account
core/
  db.py                 SQLite: tài khoản, phiên đăng nhập, tiến độ, lịch sử làm bài
  auth.py               Đăng ký, đăng nhập, phiên, đổi mật khẩu
  session.py            Trạng thái đăng nhập trong Streamlit + cookie ghi nhớ
  catalog.py            Danh mục đề (tự quét thư mục data/)
  scoring.py            Chấm điểm (cả đề / một passage) + quy đổi band (chạy ở server)
  migrate.py            Nâng cấp dữ liệu cũ (chế độ passage tuần tự đã bỏ), tự chạy khi khởi động
  exam_events.py        Xử lý sự kiện engine gửi về (lưu tiến độ, chấm điểm ở server, không ghi đè bài đã nộp)
  reader_component.py   Nối Streamlit với engine làm bài
engine/reader/          Engine làm bài (giao diện từ cam21: chia đôi, highlight, timer…)
engine/cookie_bridge/   Component vô hình để ghi cookie đăng nhập
data/reading/           Dữ liệu đề (xem bên dưới)
tools/                  validate.py, build_catalog.py, tailwind/ (build CSS cho engine)
tests/                  pytest: chấm điểm, migration, sự kiện bài thi (python -m pytest tests); engine_smoke.js: test engine bằng jsdom
data/explanations/      Lời giải từng câu (tùy chọn): <id đề>.json = {"1": "...", ...}, hiện sau khi nộp bài
```

## Thêm đề Reading

Mỗi đề là **một file JSON**, đặt vào đúng thư mục:

```
data/reading/<mục>/<bộ>/series.json        # {"id","title","description","badge","order"}
data/reading/<mục>/<bộ>/test-<số>.json
```

`<mục>` là một trong `band_4_5`, `band_5_6_5`, `orange`, `vol` (mục **Recent Actual Test**, giữ tên thư mục `vol`; khai báo trong `data/reading/categories.json`).
Ví dụ bộ có sẵn: `data/reading/orange/orange-21/`.

**Band 4–5.0 và Band 5–6.5 chia theo chủ đề**: mỗi chủ đề là một "bộ" (thư mục) có sẵn `series.json`:
`education`, `environment`, `work-careers`, `government-criminal-justice`, `science-technology`, `health`, `entertainment`,
`society-culture`, `economics`, `other-topics`, `travel-transportation`. Thêm đề vào đúng thư mục chủ đề, ví dụ
`data/reading/band_4_5/education/test-1.json` với `"category": "band_4_5"`, `"series": "education"`. Trang Reading của hai mục này có
ô **Chọn chủ đề** (kèm số đề). Bật/tắt bằng `"filterByTopic": true` trong `categories.json`.

Danh mục tự cập nhật khi bạn thêm, sửa hoặc xóa file, không cần sửa code. Trước khi dùng, chạy:

```bash
python tools/validate.py
```

Công cụ này kiểm tra thiếu đáp án, câu bị sót hoặc dư, id trùng, thư mục không khớp, dạng câu hỏi lạ.

### Các trường chính của một đề

| Trường | Ý nghĩa |
|---|---|
| `id` | Duy nhất, ví dụ `orange-22-test-1` |
| `series`, `category` | Phải khớp tên thư mục |
| `title`, `summary`, `subtitle` | Tên đề, mô tả ngắn, dòng phụ trong header |
| `durationMin`, `totalQuestions` | Thời gian (phút) và số câu. Đề ngắn hơn 40 câu vẫn chạy |
| `bandTable` | (tuỳ chọn) bảng quy đổi riêng, ví dụ `[[10,"5.0"],[5,"4.0"]]`, mặc định là bảng Academic 40 câu |
| `passages[]` | `label`, `title`, `paragraphs`, `groups[]`, `qRange` (câu đầu, câu cuối) |
| `answers` | `{"1": ["mining"], "8": ["TRUE"], ...}`, mỗi câu có thể có nhiều đáp án chấp nhận |
| `pairQuestions` | (tuỳ chọn) nhóm câu chọn 2, 3 hoặc 4 đáp án, thứ tự nào cũng đúng: `[20, 21, ["B","D"]]` hoặc `[24, 25, 26, ["A","C","E"]]` |

Chỗ điền từ viết là `{{số câu}}` trong văn bản. Các dạng câu hỏi hiện có:
`tfng`, `mcq`, `multi2` (chọn 2/3/4 đáp án, khai báo bằng `qPair`), `matching`, `notes`, `summary_box`, `summary_text`, `table`, `flowchart`.
Muốn thêm dạng mới, thêm một nhánh render trong `renderQuestions` của `engine/reader/index.html` và tên dạng vào `KNOWN_TYPES` trong `tools/validate.py`.

Giữ cho file nhẹ: một đề một file, ảnh để file riêng và ghi đường dẫn, không nhúng base64.

## Cách làm bài hoạt động (đã tối ưu)

- **Đáp án không gửi xuống trình duyệt khi đang làm.** Đề gửi cho engine không có `answers` / `pairQuestions`; chỉ sau khi nộp, server chấm rồi gửi đáp án + lời giải xuống. Mở lại bài đã nộp ("Xem lại") thì nhận ngay.
- **Không mất bài khi đóng tab / F5 / chuyển trang.** Mọi thay đổi được ghi vào `localStorage` của trình duyệt ngay, song song với autosave lên server (tối đa mỗi ~12 giây). Lần mở sau, nếu bản nháp mới hơn bản trên server thì được khôi phục.
- **Bấm làm đề vào thẳng bài thi** (nút dùng `on_click`), khung engine ẩn đến khi nhận được đề nên không còn màn hình trống chen giữa.
- **Autosave không còn làm màn hình tối lại.** Streamlit làm mờ phần tử cũ khi script chạy lại; màn làm bài tắt hiệu ứng này (`EXAM_CSS`) và mỗi lần chạy lại chỉ còn 1 truy vấn DB (dữ liệu mở đề đọc một lần).
- Lưu tiến độ dùng `save_progress_if_open`: một câu SQL, không bao giờ ghi đè bài đã nộp (kể cả khi hai sự kiện đến lộn thứ tự).
- Tạm dừng đồng hồ sẽ che bài; bấm "Tiếp tục làm bài" để làm tiếp.
- Tài khoản bị khóa/xóa bị đăng xuất sau tối đa ~60 giây.

## Đăng nhập

- Mật khẩu được băm bằng PBKDF2-SHA256 (310.000 vòng, salt riêng cho mỗi người). Không lưu mật khẩu gốc.
- Sai mật khẩu 5 lần trong 10 phút thì tạm khóa tên đăng nhập đó.
- Khi đăng nhập, web đặt cookie `memora_session` (14 ngày) để **tải lại trang vẫn còn đăng nhập**. Server chỉ lưu bản băm của mã phiên. Đăng xuất hoặc đổi mật khẩu sẽ hủy phiên.
- Điểm số được **chấm lại ở server** từ đáp án người dùng gửi lên, không tin điểm do trình duyệt báo.
- Khi đưa lên mạng, hãy chạy sau HTTPS. Cookie được ghi bằng JavaScript nên không có cờ HttpOnly; đây là giới hạn của Streamlit.
- Chưa có quên mật khẩu qua email. Cần thì thêm sau (cần gửi mail).

## Làm bài Reading

- Mỗi đề làm được **cả đề** (đồng hồ chung, nộp một lần, có band) hoặc **từng passage lẻ** (nút P1/P2/P3 trên thẻ đề): chỉ hiện passage đó, đồng hồ riêng (mặc định bằng thời gian đề chia số passage), nộp là chấm ngay, hiện số câu đúng và độ chính xác. Passage lẻ **không quy band**. Mỗi passage lẻ có tiến độ và lịch sử riêng, không ảnh hưởng điểm cả đề.
- Khi bấm làm, hộp thiết lập hiện ra để chọn thời gian (preset, tùy chọn 1–180 phút, hoặc không giới hạn: đếm lên). Đồng hồ tính theo giờ thật nên không chậm khi chuyển tab.
- Nộp bài trắng (0 câu trả lời) không được ghi vào thống kê.
- Highlight có 3 màu (vàng, cam, đỏ), lưu theo từng passage nên đổi passage hay tải lại vẫn còn. Bấm vào vùng đã highlight để xóa.
- Thanh giữa bài đọc và câu hỏi kéo được (bấm đúp để về mặc định); độ rộng được nhớ theo tài khoản.
- Trạng thái làm bài (`reading_progress.state_json`) gồm: `answers`, `scope`, `limit`, `spent`, `passage`, `hl`. Khóa lưu: `<id đề>` cho cả đề, `<id đề>#p<n>` cho passage lẻ. Lượt làm (`reading_attempts`) có cột `scope` (`full`, `p1`..`pN`). Bản lưu cũ (chế độ passage tuần tự, hoặc chỉ có `timeLeft`) được chuyển tự động.
- Chấm điểm bỏ dấu câu ở hai đầu và coi gạch nối như khoảng trắng (`Mining.` = `mining`, `well-being` = `well being`).

## Lưu dữ liệu bền (bắt buộc khi chạy trên Streamlit Cloud)

Ổ đĩa của Streamlit Cloud là **tạm**: mỗi lần app khởi động lại, file `memora.db` (tài khoản, tiến độ, điểm) bị xóa. Để dữ liệu không mất, dùng PostgreSQL miễn phí bên ngoài:

1. Tạo tài khoản ở https://neon.tech (hoặc Supabase), tạo một project, sao chép **connection string** dạng `postgresql://user:matkhau@host/dbname?sslmode=require`.
2. Streamlit Cloud → app → **Settings → Secrets**, dán (khóa đặt ở đầu file, trước mọi mục `[...]`):
   ```toml
   DATABASE_URL = "postgresql://user:matkhau@host/dbname?sslmode=require"
   ADMIN_USERNAMES = ["phihung"]
   ```
3. Lưu và Reboot. Bảng được tạo tự động. Trang Quản trị sẽ báo "Dữ liệu đang lưu ở PostgreSQL".

Không đặt `DATABASE_URL` thì app dùng SQLite như cũ (phù hợp chạy trên máy cá nhân). Biến này chỉ chứa mật khẩu cơ sở dữ liệu, không đưa nó lên GitHub. Chạy test cả hai chế độ: `TEST_DATABASE_URL=postgresql://... python -m pytest tests`.

## Sao lưu

Sao lưu file `memora.db` (và thư mục `data/` nếu bạn sửa đề). Trang **Quản trị** có nút tải bản sao lưu. Lưu ý: trên Streamlit Community Cloud ổ đĩa là tạm, file `memora.db` có thể mất khi app khởi động lại, hãy tải sao lưu thường xuyên hoặc đặt `MEMORA_DB` trỏ tới ổ đĩa bền.

## Việc chưa làm

Ngữ pháp, Listening, Writing, Speaking mới có trang giữ chỗ, chờ tài liệu.
Lời giải mới có cho 30 đề (Band 4–5.0/5–6.5 Education và Environment, Orange 18/19). Thêm lời giải cho đề khác: tạo `data/explanations/<id đề>.json`, rồi chạy `python tools/validate.py`.

Test engine (cần Node): `cd /tmp && npm i jsdom@24 && JSDOM_PATH=/tmp/node_modules/jsdom node <repo>/tests/engine_smoke.js <repo>`.

## Giao diện và quản trị

- Bố cục, nút, thẻ, menu thu gọn: `core/ui.py` và `app.py`. Màu nằm ở `LIGHT` / `DARK` đầu `core/ui.py` và `.streamlit/config.toml`.
- Giao diện sáng/tối: menu ⋮ góc trên phải → Settings → Theme.
- Sidebar là danh sách phẳng; mục **Reading** mở ra 4 mục con (khai báo trong `data/reading/categories.json`). Khối tài khoản và Đăng xuất nằm cuối sidebar.
- **Tài khoản quản trị**: khai báo tên đăng nhập quản trị trong Streamlit Cloud → Settings → Secrets, ví dụ
  `ADMIN_USERNAMES = ["phihung"]` (hoặc biến môi trường `MEMORA_ADMINS=phihung`). Tài khoản đó đăng ký bình thường,
  khi đăng nhập sẽ thấy mục **Quản trị** (khóa/mở khóa, đặt lại mật khẩu, xóa tài khoản).

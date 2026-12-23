# GameVault-KHCNGD — hệ thống chạy thử theo kiến trúc ba tầng

Hiện thực thiết kế trong báo cáo v02 của nhóm 9, lớp 174433. Mã nguồn do Claude (AI) viết:
nếu nộp hoặc trình bày, hãy ghi vào phần khai báo AI. Toàn bộ dữ liệu là mô phỏng.

## Bản demo trên web
<https://nguyenha3006.github.io/Game-Vault-FED/> chạy ngay trong trình duyệt (Pyodide), dùng lại mã
`server/control`, `entity.py`, `repository.py`; FastAPI được thay bằng bộ định tuyến nhỏ, SQL Server thay bằng
SQLite, mật khẩu băm đơn giản hơn. Đây **không phải** bản triển khai ba tầng thật: mỗi người xem có dữ liệu riêng
lưu trong trình duyệt. Mã demo ở `web_demo/`, trang đã dựng ở nhánh `gh-pages`.

## Chạy bản ba tầng trên máy
Cần: Python 3.10 (`fastapi`, `uvicorn`, `python-multipart`, `pyodbc`), SQL Server trên máy
(đăng nhập Windows) và "ODBC Driver 18 for SQL Server".

    pip install fastapi uvicorn python-multipart pyodbc

Bấm đúp `chay.bat` rồi mở http://127.0.0.1:8026. Lần đầu tự tạo CSDL `GameVault`.

- Xóa dữ liệu và tạo lại: `py -3.10 database\khoi_tao.py --reset` (tắt máy chủ trước).
- Kiểm thử: `py -3.10 test\kiem_thu.py` (dùng CSDL riêng `GameVault_Test`).
- SQL Server tên khác (ví dụ `.\SQLEXPRESS`): đặt biến môi trường `GAMEVAULT_SERVER`.

## Tài khoản demo (mật khẩu chung: `Demo@2026`)
| Email (@khcngd.test) | Vai trò |
|---|---|
| admin | Quản trị viên |
| gva, gvb | Giảng viên A (học phần HP01), B (HP02) |
| svx, s01 … s40 | Sinh viên |

## Ba tầng
| Tầng (ARC-01) | Mã nguồn |
|---|---|
| Người dùng: giao diện (boundary) | `client/app.js` — mỗi màn hình là một hàm `ManHinh...` |
| Ứng dụng: API, phiên, phân quyền | `server/main.py` |
| Ứng dụng: bộ điều khiển (control) | `server/control/` — 15 lớp `...Controller` |
| Ứng dụng: nghiệp vụ (entity) | `server/entity.py` |
| Ứng dụng: truy cập dữ liệu (repository) | `server/repository.py` |
| Dữ liệu: CSDL quan hệ | `database/schema.sql` (SQL Server) |
| Dữ liệu: kho tệp game | thư mục `kho_tep/` |
| Dữ liệu: dịch vụ email | giả lập, ghi ra `hop_thu_gia_lap/` |

Ví dụ luồng UC-05: `ManHinhChiTietGame` → `TaiGameController.taiGame` → `Game.kiemTraDaDang`,
`LuotTai.timLuotGanNhat / ghiLuot` → `KhoDuLieu` → bảng `LuotTai`.

## Chỗ khác với thiết kế hoặc chưa làm
- Chỉ báo cáo được game, chưa báo cáo được bình luận (REQ-12).
- Chưa có thẻ game (REQ-14 có nhắc "thẻ", sơ đồ lớp không có lớp này).
- Chạy HTTP trên máy cá nhân, chưa có HTTPS; chỉ kiểm tra cấu trúc tệp, chưa quét virus (REQ-16).
- Email chỉ giả lập. Chưa đo hiệu năng (REQ-17), chưa có sao lưu tự động (REQ-19).
- REQ-21 (đăng nhập một lần, chơi HTML5 trong trình duyệt) để giai đoạn sau.
- Giới hạn 200 MB, 5 phút, miền email `khcngd.test`... là giả định của nhóm.

"""Tạo CSDL GameVault và nạp dữ liệu MÔ PHỎNG (không phải dữ liệu thật của khoa).

    python database/khoi_tao.py           tạo nếu chưa có
    python database/khoi_tao.py --reset   xóa CSDL GameVault* và kho tệp rồi tạo lại
"""
import io
import shutil
import sys
import zipfile
from datetime import date, datetime, timedelta
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC / 'server'))

import pyodbc  # noqa: E402

import cau_hinh  # noqa: E402
from db import CSDL, chuoi_ket_noi  # noqa: E402
from repository import KhoDuLieu  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from tro_choi import trang_game  # noqa: E402
from tien_ich import KhoTep, bam_mat_khau  # noqa: E402

MAT_KHAU_DEMO = 'Demo@2026'      # chỉ dùng cho bản chạy thử trên máy


def tao_zip(ten):
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w') as z:
        z.writestr('doc_toi.txt', f'Game mẫu "{ten}": giải nén rồi mở index.html bằng trình duyệt.')
        z.writestr('index.html', trang_game(ten))
    b.seek(0)
    return b


def nap_du_lieu(kho):
    mk = bam_mat_khau(MAT_KHAU_DEMO)

    def nguoi(ten, email, vai_tro, trang_thai='HoatDong', **them):
        return kho.them_nguoi_dung(hoTen=ten, email=f'{email}@khcngd.test', matKhauHash=mk, vaiTro=vai_tro,
                                   trangThai=trang_thai, **them)

    qtv = nguoi('Quản trị viên T', 'admin', 'QUAN_TRI', capQuyen=1)
    nguoi('Quản trị viên U (đã khóa)', 'admin.u', 'QUAN_TRI', 'BiKhoa', capQuyen=1)
    gv_a = nguoi('Giảng viên A', 'gva', 'GIANG_VIEN', maGV='GVA', boMon='Công nghệ giáo dục')
    gv_b = nguoi('Giảng viên B', 'gvb', 'GIANG_VIEN', maGV='GVB', boMon='Công nghệ giáo dục')
    sv_x = nguoi('Sinh viên X', 'svx', 'SINH_VIEN', mssv='20240000', lop='CNGD-01')
    sv = [nguoi(f'Sinh viên S{i:02d}', f's{i:02d}', 'SINH_VIEN', mssv=f'202400{i:02d}', lop='CNGD-01')
          for i in range(1, 41)]

    kho.db.them('LopHocPhan', maHP='HP01', tenHP='Thiết kế trò chơi học tập', hocKy='2026.1', maGV=gv_a)
    kho.db.them('LopHocPhan', maHP='HP02', tenHP='Công nghệ dạy học', hocKy='2026.1', maGV=gv_b)
    for s in sv:
        kho.db.lenh('INSERT INTO SinhVien_HocPhan VALUES (?,?)', 'HP01', s)
    for s in sv[:15] + [sv_x]:
        kho.db.lenh('INSERT INTO SinhVien_HocPhan VALUES (?,?)', 'HP02', s)

    tl = {t: kho.them_danh_muc('TheLoai', t) for t in ('Đố vui', 'Mô phỏng', 'Giải đố', 'Nhập vai', 'Thẻ bài')}
    mh = {m: kho.them_danh_muc('MonHoc', m) for m in ('Toán', 'Tin học', 'Vật lý', 'Tiếng Anh', 'Kỹ năng sống')}

    def game(ten, the_loai, mon, nguoi_dang, trang_thai, mo_ta, do_tuoi='18+', nguoi_duyet=None):
        ma = kho.them_game(tenGame=ten, moTa=mo_ta, mucTieuHocTap=f'Củng cố kiến thức môn {mon} qua trò chơi.',
                           huongDan='Tải xuống, giải nén rồi mở tệp index.html bằng trình duyệt.', doTuoi=do_tuoi, maTL=tl[the_loai],
                           maMH=mh[mon], trangThai=trang_thai, maNguoiDang=nguoi_dang, maNguoiDuyet=nguoi_duyet)
        ten_tep, kich_thuoc, duoi = KhoTep().luu(tao_zip(ten), 'game.zip')
        pb = kho.them_phien_ban(maGame=ma, soPhienBan='1.0', duongDanTep=ten_tep, tenTepGoc=f'game_{ma}.zip',
                                dungLuong=kich_thuoc, dinhDang=duoi, ghiChu='',
                                trangThai='ChoDuyet' if trang_thai in ('ChoDuyet', 'Nhap') else 'DaDuyet',
                                ngayTao=datetime.now() - timedelta(days=30))
        return ma, pb

    g_toan = game('Đua xe phân số', 'Đố vui', 'Toán', gv_a, 'DaDang', 'Trả lời phân số để tăng tốc.', '6-10',
                  nguoi_duyet=gv_b)
    g_tin = game('Mê cung thuật toán', 'Giải đố', 'Tin học', gv_b, 'DaDang', 'Lập trình kéo thả để thoát mê cung.',
                 '11-15', nguoi_duyet=gv_a)
    g_ly = game('Phòng thí nghiệm mạch điện', 'Mô phỏng', 'Vật lý', sv_x, 'DaDang', 'Lắp mạch điện ảo.', '11-15',
                nguoi_duyet=gv_a)
    game('Từ vựng phiêu lưu', 'Nhập vai', 'Tiếng Anh', sv[0], 'DaDang', 'Học từ vựng qua nhiệm vụ.', '6-10',
         nguoi_duyet=gv_b)
    game('Thẻ bài an toàn mạng', 'Thẻ bài', 'Tin học', gv_a, 'ChoDuyet', 'Nhận biết lừa đảo trực tuyến.')
    game('Bản nháp của X', 'Đố vui', 'Kỹ năng sống', sv_x, 'Nhap', 'Đang làm dở.')
    g_bc = game('Game bị báo cáo', 'Đố vui', 'Kỹ năng sống', sv[1], 'DaDang', 'Nội dung nghi sao chép.',
                nguoi_duyet=gv_a)

    def luot_tai(nguoi_tai, g):
        kho.db.them('LuotTai', maND=nguoi_tai, maPB=g[1], thoiGian=datetime.now() - timedelta(days=2))
        kho.tang_luot_tai(g[0])

    for s in sv[:28]:
        luot_tai(s, g_toan)
    for s in sv[:5]:
        luot_tai(s, g_toan)          # 33 lượt tải nhưng 28 sinh viên
    for s in sv[:12]:
        luot_tai(s, g_tin)
    luot_tai(sv_x, g_tin)
    for s in sv[:3]:
        luot_tai(s, g_ly)

    kho.them_danh_gia(sv[0], g_toan[0], 4)
    kho.them_danh_gia(sv[1], g_toan[0], 3)
    kho.tinh_lai_diem_tb(g_toan[0])
    kho.them_binh_luan(sv[0], g_toan[0], 'Câu hỏi vừa sức, chơi vui.')

    kho.db.them('GiaoGame', maHP='HP01', maGame=g_toan[0], ngayGiao=date.today(),
                hanHoanThanh=date.today() + timedelta(days=14), trangThai='DangHieuLuc')
    kho.them_bao_cao(g_bc[0], sv[2], 'Sao chép game của người khác')
    kho.them_thong_bao(qtv, 'Có báo cáo vi phạm mới cho game "Game bị báo cáo"')


def main():
    ten = cau_hinh.CSDL
    if not (ten.startswith('GameVault') and ten.replace('_', '').isalnum()):
        sys.exit('Tên CSDL phải bắt đầu bằng GameVault (tránh đụng CSDL khác)')
    chu = pyodbc.connect(chuoi_ket_noi('master'), autocommit=True)
    co = chu.cursor().execute('SELECT DB_ID(?)', ten).fetchone()[0] is not None
    if co and '--reset' in sys.argv:
        chu.cursor().execute(f'ALTER DATABASE [{ten}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE')
        chu.cursor().execute(f'DROP DATABASE [{ten}]')
        shutil.rmtree(cau_hinh.KHO_TEP, ignore_errors=True)
        shutil.rmtree(cau_hinh.HOP_THU, ignore_errors=True)
        co = False
    if co:
        print(f'CSDL {ten} đã có, giữ nguyên.')
        return
    chu.cursor().execute(f'CREATE DATABASE [{ten}]')
    chu.close()
    db = CSDL()
    try:
        # NVARCHAR dùng Unicode nên tiếng Việt lưu đúng
        for lenh in (GOC / 'database' / 'schema.sql').read_text(encoding='utf-8').split(';\n'):
            if lenh.strip():
                db.lenh(lenh)
        nap_du_lieu(KhoDuLieu(db))
        db.commit()
    finally:
        db.dong()
    print(f'Đã tạo CSDL {ten} với dữ liệu mô phỏng.')


if __name__ == '__main__':
    main()

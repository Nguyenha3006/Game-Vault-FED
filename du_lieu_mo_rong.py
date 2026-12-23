"""Dữ liệu MÔ PHỎNG bổ sung cho bản demo (không phải dữ liệu thật của khoa).

Chạy sau khoi_tao.nap_du_lieu. Tách riêng để bộ kiểm thử vẫn dùng đúng bộ dữ liệu nhỏ,
và kịch bản trong báo cáo (HP01: 40 sinh viên, 28 người đã tải "Đua xe phân số") giữ nguyên.
"""
import random
from datetime import date, datetime, timedelta

from khoi_tao import MAT_KHAU_DEMO, tao_zip
from tien_ich import KhoTep, bam_mat_khau

HO = ['Nguyễn', 'Trần', 'Lê', 'Phạm', 'Hoàng', 'Vũ', 'Đặng', 'Bùi', 'Đỗ', 'Ngô']
DEM = ['Minh', 'Thu', 'Gia', 'Khánh', 'Ngọc', 'Quang', 'Bảo', 'Thanh', 'Hải', 'Phương', 'Đức']
TEN = ['An', 'Bình', 'Chi', 'Dũng', 'Giang', 'Hân', 'Khôi', 'Linh', 'Mai', 'Nam', 'Oanh', 'Phúc', 'Quân', 'Sơn', 'Trang', 'Vy']

# (tên, thể loại, môn, độ tuổi, mô tả)
GAME_MOI = [
    ('Đấu trường bảng cửu chương', 'Đố vui', 'Toán', '6-10', 'Trả lời nhanh phép nhân để về đích.'),
    ('Thám tử hình học', 'Giải đố', 'Toán', '11-15', 'Nhận diện hình qua các manh mối.'),
    ('Chợ phiên tiền Việt', 'Mô phỏng', 'Toán', '6-10', 'Tính tiền, trả tiền thừa khi đi chợ.'),
    ('Biệt đội gỡ lỗi', 'Giải đố', 'Tin học', '11-15', 'Tìm chỗ sai trong đoạn lệnh.'),
    ('Nhà thám hiểm Internet', 'Nhập vai', 'Tin học', '11-15', 'Chọn cách ứng xử an toàn trên mạng.'),
    ('Vòng quanh Hệ Mặt Trời', 'Đố vui', 'Vật lý', '11-15', 'Du hành và trả lời câu hỏi về các hành tinh.'),
    ('Lực và chuyển động', 'Mô phỏng', 'Vật lý', '11-15', 'Dự đoán vật chuyển động ra sao.'),
    ('English Shopping Day', 'Nhập vai', 'Tiếng Anh', '11-15', 'Luyện mẫu câu mua sắm.'),
    ('Ghép thì động từ', 'Thẻ bài', 'Tiếng Anh', '11-15', 'Chọn đúng thì cho câu.'),
    ('Quản lý thời gian', 'Đố vui', 'Kỹ năng sống', '18+', 'Sắp xếp việc học hợp lý.'),
    ('Sơ cứu cơ bản', 'Thẻ bài', 'Kỹ năng sống', '11-15', 'Xử lý tình huống thường gặp.'),
    ('Thiết kế luật chơi', 'Đố vui', 'Tin học', '18+', 'Ôn các yếu tố của một game học tập.'),
]

# học phần: (mã, tên, giảng viên, chỉ số sinh viên)
HOC_PHAN = [
    ('HP03', 'Đa phương tiện trong giáo dục', 'gva', range(20, 75)),
    ('HP04', 'Phương pháp dạy học Toán', 'gva', range(60, 95)),
    ('HP05', 'Tiếng Anh chuyên ngành', 'gva', range(90, 120)),
    ('HP06', 'Đánh giá trong giáo dục', 'gva', range(0, 25)),      # cố ý chưa giao game nào
    ('HP07', 'Kỹ năng số cho giáo viên', 'gvb', range(40, 90)),
]

# (học phần, game, tỉ lệ đã tải, giao cách đây mấy ngày, hạn sau hôm nay mấy ngày, trạng thái)
GIAO = [
    ('HP01', 'Mê cung thuật toán', None, 20, 6, 'DangHieuLuc'),
    ('HP01', 'Thiết kế luật chơi', .925, 45, -10, 'DangHieuLuc'),
    ('HP01', 'Thám tử hình học', .55, 7, 12, 'DangHieuLuc'),
    ('HP01', 'Chợ phiên tiền Việt', .10, 1, 20, 'DangHieuLuc'),
    ('HP03', 'Nhà thám hiểm Internet', .80, 18, 3, 'DangHieuLuc'),
    ('HP03', 'Thiết kế luật chơi', .64, 12, 9, 'DangHieuLuc'),
    ('HP03', 'Biệt đội gỡ lỗi', 1.0, 50, -14, 'DangHieuLuc'),
    ('HP03', 'Quản lý thời gian', .22, 3, 18, 'DangHieuLuc'),
    ('HP04', 'Đua xe phân số', .71, 15, 5, 'DangHieuLuc'),
    ('HP04', 'Đấu trường bảng cửu chương', .91, 25, -2, 'DangHieuLuc'),
    ('HP04', 'Thám tử hình học', .34, 6, 14, 'DangHieuLuc'),
    ('HP04', 'Chợ phiên tiền Việt', 0, 9, 10, 'DaHuy'),
    ('HP05', 'English Shopping Day', .77, 14, 7, 'DangHieuLuc'),
    ('HP05', 'Ghép thì động từ', .47, 8, 11, 'DangHieuLuc'),
    ('HP05', 'Từ vựng phiêu lưu', .93, 40, -5, 'DangHieuLuc'),
    ('HP07', 'Nhà thám hiểm Internet', .58, 10, 8, 'DangHieuLuc'),
]


def them_du_lieu(kho):
    r = random.Random(174433)          # cố định để lần nào tạo cũng giống nhau
    mk = bam_mat_khau(MAT_KHAU_DEMO)
    db = kho.db
    ho_ten = r.sample([f'{a} {b} {c}' for a in HO for b in DEM for c in TEN], 120)

    ma_theo_email = {d['email'].split('@')[0]: d['maND'] for d in db.nhieu('SELECT maND, email FROM NguoiDung')}
    sv = [ma_theo_email[f's{i:02d}'] for i in range(1, 41)]
    for ma, ten in zip(sv, ho_ten):
        db.lenh('UPDATE NguoiDung SET hoTen=? WHERE maND=?', ten, ma)
    for i in range(41, 121):
        sv.append(kho.them_nguoi_dung(hoTen=ho_ten[i - 1], email=f's{i:02d}@khcngd.test', matKhauHash=mk,
                                      vaiTro='SINH_VIEN', trangThai='HoatDong', mssv=f'20240{i:03d}',
                                      lop=f'CNGD-0{2 if i <= 80 else 3}'))
    gv = {k: ma_theo_email[k] for k in ('gva', 'gvb')}
    lop = {'HP01': sv[:40]}
    for ma, ten, chu, chi_so in HOC_PHAN:
        db.them('LopHocPhan', maHP=ma, tenHP=ten, hocKy='2026.1', maGV=gv[chu])
        lop[ma] = [sv[i] for i in chi_so]
        for s in lop[ma]:
            db.lenh('INSERT INTO SinhVien_HocPhan VALUES (?,?)', ma, s)

    tl = {d['tenTL']: d['maTL'] for d in db.nhieu('SELECT * FROM TheLoai')}
    mh = {d['tenMH']: d['maMH'] for d in db.nhieu('SELECT * FROM MonHoc')}
    for k, (ten, the_loai, mon, tuoi, mo_ta) in enumerate(GAME_MOI):
        nguoi_dang = gv['gva'] if k % 3 == 0 else sv[k]
        ma = kho.them_game(tenGame=ten, moTa=mo_ta, mucTieuHocTap=f'Củng cố kiến thức môn {mon} qua trò chơi.',
                           huongDan='Tải xuống, giải nén rồi mở tệp index.html bằng trình duyệt.', doTuoi=tuoi,
                           maTL=tl[the_loai], maMH=mh[mon], trangThai='DaDang', maNguoiDang=nguoi_dang,
                           maNguoiDuyet=gv['gvb'])
        ten_tep, kich_thuoc, duoi = KhoTep().luu(tao_zip(ten), 'game.zip')
        kho.them_phien_ban(maGame=ma, soPhienBan='1.0', duongDanTep=ten_tep, tenTepGoc=f'game_{ma}.zip',
                           dungLuong=kich_thuoc, dinhDang=duoi, ghiChu='', trangThai='DaDuyet',
                           ngayTao=datetime.now() - timedelta(days=60 - k))

    game = {d['tenGame']: d['maGame'] for d in db.nhieu('SELECT maGame, tenGame FROM Game')}
    pb = {d['maGame']: d['maPB'] for d in db.nhieu('SELECT maGame, maPB FROM PhienBan')}

    def da_co(ma_game):
        return {d['maND'] for d in db.nhieu('SELECT l.maND FROM LuotTai l JOIN PhienBan p ON p.maPB=l.maPB '
                                            'WHERE p.maGame=?', ma_game)}

    def tai(nguoi, ma_game, truoc):
        db.them('LuotTai', maND=nguoi, maPB=pb[ma_game], thoiGian=datetime.now() - timedelta(days=truoc, hours=r.randint(1, 20)))
        kho.tang_luot_tai(ma_game)

    hom_nay = date.today()
    for ma_hp, ten, ti_le, truoc, han, trang_thai in GIAO:
        g = game[ten]
        db.them('GiaoGame', maHP=ma_hp, maGame=g, ngayGiao=hom_nay - timedelta(days=truoc),
                hanHoanThanh=hom_nay + timedelta(days=han), trangThai=trang_thai)
        if ti_le is None:
            continue
        ds, co = lop[ma_hp], da_co(g)
        da_tai = [s for s in ds if s in co]                  # đã tải từ trước thì vẫn tính
        them = r.sample([s for s in ds if s not in co], max(0, round(len(ds) * ti_le) - len(da_tai)))
        for s in them:
            tai(s, g, r.randint(0, max(0, truoc - 1)))
        for s in them[:len(them) // 8]:                      # vài người tải lại: chỉ tính một sinh viên
            tai(s, g, 0)

    loi_khen = ['Câu hỏi vừa sức, chơi vui.', 'Nên thêm mức khó hơn.', 'Lớp mình chơi rất hào hứng.',
                'Giao diện dễ hiểu.', 'Ôn bài trước khi kiểm tra khá ổn.', 'Muốn có thêm âm thanh.']
    for k, ten in enumerate([t[0] for t in GAME_MOI] + ['Mê cung thuật toán', 'Từ vựng phiêu lưu']):
        nguoi = [s for s in sv if s in da_co(game[ten])] or r.sample(sv, 4)
        for s in nguoi[:3 + k % 5]:
            if not db.mot('SELECT maDG FROM DanhGia WHERE maND=? AND maGame=?', s, game[ten]):
                kho.them_danh_gia(s, game[ten], r.choice([3, 4, 4, 5, 5]))
        kho.tinh_lai_diem_tb(game[ten])
        kho.them_binh_luan(nguoi[0], game[ten], loi_khen[k % len(loi_khen)])

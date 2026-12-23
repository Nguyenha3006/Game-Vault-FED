"""TRUY CẬP DỮ LIỆU (repository): mọi câu SQL của hệ thống nằm ở đây."""
from datetime import date, datetime


class KhoDuLieu:
    def __init__(self, db):
        self.db = db

    # ---- người dùng, phiên, thông báo, nhật ký
    def nguoi_dung(self, ma):
        return self.db.mot('SELECT * FROM NguoiDung WHERE maND=?', ma)

    def nguoi_dung_theo_email(self, email):
        return self.db.mot('SELECT * FROM NguoiDung WITH (UPDLOCK) WHERE email=?', email)

    def tat_ca_nguoi_dung(self):
        return self.db.nhieu('SELECT maND,hoTen,email,vaiTro,trangThai,mssv FROM NguoiDung ORDER BY vaiTro, maND')

    def them_nguoi_dung(self, **cot):
        return self.db.them('NguoiDung', **cot)

    def sua_nguoi_dung(self, ma, **cot):
        gan = ', '.join(f'{k}=?' for k in cot)
        self.db.lenh(f'UPDATE NguoiDung SET {gan} WHERE maND=?', *cot.values(), ma)

    def so_quan_tri_hoat_dong(self):
        return self.db.gia_tri("SELECT COUNT(*) FROM NguoiDung WITH (UPDLOCK, HOLDLOCK) "
                               "WHERE vaiTro='QUAN_TRI' AND trangThai='HoatDong'")

    def nguoi_duyet(self):
        return self.db.nhieu("SELECT maND FROM NguoiDung WHERE vaiTro IN ('GIANG_VIEN','QUAN_TRI') "
                             "AND trangThai='HoatDong'")

    def quan_tri_vien(self):
        return self.db.nhieu("SELECT maND FROM NguoiDung WHERE vaiTro='QUAN_TRI' AND trangThai='HoatDong'")

    def them_ma_xac_thuc(self, ma, ma_nd, het_han):
        self.db.lenh('INSERT INTO XacThucEmail VALUES (?,?,?)', ma, ma_nd, het_han)

    def ma_xac_thuc(self, ma):
        return self.db.mot('SELECT * FROM XacThucEmail WHERE ma=?', ma)

    def xoa_ma_xac_thuc(self, ma_nd):
        self.db.lenh('DELETE FROM XacThucEmail WHERE maND=?', ma_nd)

    def them_phien(self, ma, ma_nd, het_han):
        self.db.lenh('INSERT INTO PhienDangNhap VALUES (?,?,?,?)', ma, ma_nd, datetime.now(), het_han)

    def nguoi_dung_cua_phien(self, ma_phien):
        return self.db.mot("SELECT n.* FROM PhienDangNhap p JOIN NguoiDung n ON n.maND=p.maND "
                           "WHERE p.maPhien=? AND p.hetHan>? AND n.trangThai='HoatDong'", ma_phien, datetime.now())

    def xoa_phien(self, ma_phien):
        self.db.lenh('DELETE FROM PhienDangNhap WHERE maPhien=?', ma_phien)

    def xoa_moi_phien(self, ma_nd):
        self.db.lenh('DELETE FROM PhienDangNhap WHERE maND=?', ma_nd)

    def them_thong_bao(self, ma_nd, noi_dung):
        self.db.them('ThongBao', maND=ma_nd, noiDung=noi_dung[:500], thoiGian=datetime.now())

    def thong_bao(self, ma_nd):
        return self.db.nhieu('SELECT TOP 100 * FROM ThongBao WHERE maND=? ORDER BY maTB DESC', ma_nd)

    def danh_dau_da_doc(self, ma_nd):
        self.db.lenh('UPDATE ThongBao SET daDoc=1 WHERE maND=?', ma_nd)

    def them_nhat_ky(self, ma_nd, hanh_dong):
        self.db.them('NhatKy', maND=ma_nd, hanhDong=hanh_dong[:300], thoiGian=datetime.now())

    def nhat_ky(self):
        return self.db.nhieu('SELECT TOP 200 k.*, n.hoTen FROM NhatKy k JOIN NguoiDung n ON n.maND=k.maND '
                             'ORDER BY maNK DESC')

    # ---- danh mục (bang: 'TheLoai' hoặc 'MonHoc')
    _DM = {'TheLoai': ('maTL', 'tenTL'), 'MonHoc': ('maMH', 'tenMH')}

    def danh_muc(self, bang):
        ma, ten = self._DM[bang]
        return self.db.nhieu(f'SELECT d.{ma} AS ma, d.{ten} AS ten, '
                             f'(SELECT COUNT(*) FROM Game g WHERE g.{ma}=d.{ma}) AS soGame '
                             f'FROM {bang} d ORDER BY d.{ten}')

    def trung_ten_danh_muc(self, bang, ten, bo_qua):
        ma, cot = self._DM[bang]
        return self.db.mot(f'SELECT 1 AS co FROM {bang} WHERE {cot}=? AND {ma}<>?', ten, bo_qua or 0) is not None

    def them_danh_muc(self, bang, ten):
        return self.db.them(bang, **{self._DM[bang][1]: ten})

    def sua_danh_muc(self, bang, ma, ten):
        cot_ma, cot_ten = self._DM[bang]
        return self.db.lenh(f'UPDATE {bang} SET {cot_ten}=? WHERE {cot_ma}=?', ten, ma)

    def so_game_cua_danh_muc(self, bang, ma):
        return self.db.gia_tri(f'SELECT COUNT(*) FROM Game WHERE {self._DM[bang][0]}=?', ma)

    def xoa_danh_muc(self, bang, ma):
        return self.db.lenh(f'DELETE FROM {bang} WHERE {self._DM[bang][0]}=?', ma)

    # ---- game, phiên bản
    _GAME = ('SELECT g.*, t.tenTL, m.tenMH, n.hoTen AS tenNguoiDang FROM Game g '
             'LEFT JOIN TheLoai t ON t.maTL=g.maTL LEFT JOIN MonHoc m ON m.maMH=g.maMH '
             'JOIN NguoiDung n ON n.maND=g.maNguoiDang ')

    def game(self, ma):
        return self.db.mot(self._GAME + 'WHERE g.maGame=?', ma)

    def tim_game_da_dang(self, tu_khoa, ma_tl, ma_mh, do_tuoi, diem, trang, co_trang):
        dk, ts = ["g.trangThai='DaDang'"], []
        if tu_khoa:
            mau = '%' + tu_khoa.replace('[', '[[]').replace('%', '[%]').replace('_', '[_]') + '%'
            dk.append('(g.tenGame LIKE ? OR g.moTa LIKE ?)')
            ts += [mau, mau]
        for cot, gt in (('g.maTL=?', ma_tl), ('g.maMH=?', ma_mh), ('g.doTuoi=?', do_tuoi), ('g.diemTB>=?', diem)):
            if gt:
                dk.append(cot)
                ts.append(gt)
        where = 'WHERE ' + ' AND '.join(dk)
        tong = self.db.gia_tri(f'SELECT COUNT(*) FROM Game g {where}', *ts)
        ds = self.db.nhieu(self._GAME + where + ' ORDER BY g.luotTai DESC, g.maGame '
                           'OFFSET ? ROWS FETCH NEXT ? ROWS ONLY', *ts, (trang - 1) * co_trang, co_trang)
        return ds, tong

    def do_tuoi_hien_co(self):
        return [d['doTuoi'] for d in self.db.nhieu(
            "SELECT DISTINCT doTuoi FROM Game WHERE trangThai='DaDang' AND doTuoi<>'' ORDER BY doTuoi")]

    def game_theo_nguoi_dang(self, ma_nd):
        return self.db.nhieu(self._GAME + 'WHERE g.maNguoiDang=? ORDER BY g.maGame DESC', ma_nd)

    def game_cho_duyet(self):
        return self.db.nhieu(self._GAME + "WHERE g.trangThai='ChoDuyet' OR (g.trangThai='DaDang' AND EXISTS "
                             "(SELECT 1 FROM PhienBan p WHERE p.maGame=g.maGame AND p.trangThai='ChoDuyet')) "
                             'ORDER BY g.maGame')

    def them_game(self, **cot):
        return self.db.them('Game', **cot)

    def sua_game(self, ma, **cot):
        gan = ', '.join(f'{k}=?' for k in cot)
        self.db.lenh(f'UPDATE Game SET {gan} WHERE maGame=?', *cot.values(), ma)

    def tang_luot_tai(self, ma):
        self.db.lenh('UPDATE Game SET luotTai=luotTai+1 WHERE maGame=?', ma)

    def tinh_lai_diem_tb(self, ma):
        self.db.lenh('UPDATE Game SET diemTB=ISNULL((SELECT ROUND(AVG(CAST(soSao AS FLOAT)),2) FROM DanhGia '
                     'WHERE maGame=?),0) WHERE maGame=?', ma, ma)
        return self.db.gia_tri('SELECT diemTB FROM Game WHERE maGame=?', ma)

    def phien_ban(self, ma_pb):
        return self.db.mot('SELECT * FROM PhienBan WHERE maPB=?', ma_pb)

    def phien_ban_cua_game(self, ma_game):
        return self.db.nhieu('SELECT * FROM PhienBan WHERE maGame=? ORDER BY maPB DESC', ma_game)

    def ban_theo_trang_thai(self, ma_game, trang_thai):
        return self.db.mot('SELECT TOP 1 * FROM PhienBan WHERE maGame=? AND trangThai=? ORDER BY maPB DESC',
                           ma_game, trang_thai)

    def them_phien_ban(self, **cot):
        return self.db.them('PhienBan', **cot)

    def doi_trang_thai_phien_ban(self, ma_pb, trang_thai):
        self.db.lenh('UPDATE PhienBan SET trangThai=? WHERE maPB=?', trang_thai, ma_pb)

    def thay_the_ban_cu(self, ma_game, ma_pb_moi):
        self.db.lenh("UPDATE PhienBan SET trangThai='DaThayThe' WHERE maGame=? AND trangThai='DaDuyet' "
                     'AND maPB<>?', ma_game, ma_pb_moi)

    # ---- lượt tải, đánh giá, bình luận, yêu thích
    def luot_gan_nhat(self, ma_nd, ma_pb, tu_luc):
        return self.db.mot('SELECT TOP 1 * FROM LuotTai WITH (UPDLOCK, HOLDLOCK) WHERE maND=? AND maPB=? '
                           'AND thoiGian>? ORDER BY thoiGian DESC', ma_nd, ma_pb, tu_luc)

    def ghi_luot(self, ma_nd, ma_pb):
        self.db.them('LuotTai', maND=ma_nd, maPB=ma_pb, thoiGian=datetime.now())

    def da_tai(self, ma_nd, ma_game):
        return self.db.mot('SELECT TOP 1 1 AS co FROM LuotTai l JOIN PhienBan p ON p.maPB=l.maPB '
                           'WHERE l.maND=? AND p.maGame=?', ma_nd, ma_game) is not None

    def danh_gia_cua(self, ma_nd, ma_game):
        return self.db.mot('SELECT * FROM DanhGia WHERE maND=? AND maGame=?', ma_nd, ma_game)

    def them_danh_gia(self, ma_nd, ma_game, so_sao):
        self.db.them('DanhGia', maND=ma_nd, maGame=ma_game, soSao=so_sao, ngayDG=date.today())

    def sua_danh_gia(self, ma_dg, so_sao):
        self.db.lenh('UPDATE DanhGia SET soSao=?, ngayDG=? WHERE maDG=?', so_sao, date.today(), ma_dg)

    def ds_danh_gia(self, ma_game):
        return self.db.nhieu('SELECT d.soSao, d.ngayDG, n.hoTen FROM DanhGia d JOIN NguoiDung n ON n.maND=d.maND '
                             'WHERE d.maGame=? ORDER BY d.maDG DESC', ma_game)

    def them_binh_luan(self, ma_nd, ma_game, noi_dung):
        self.db.them('BinhLuan', maND=ma_nd, maGame=ma_game, noiDung=noi_dung, ngayBL=datetime.now())

    def ds_binh_luan(self, ma_game):
        return self.db.nhieu('SELECT b.noiDung, b.ngayBL, n.hoTen FROM BinhLuan b JOIN NguoiDung n '
                             'ON n.maND=b.maND WHERE b.maGame=? ORDER BY b.maBL DESC', ma_game)

    def da_yeu_thich(self, ma_nd, ma_game):
        return self.db.mot('SELECT 1 AS co FROM YeuThich WHERE maND=? AND maGame=?', ma_nd, ma_game) is not None

    def them_yeu_thich(self, ma_nd, ma_game):
        self.db.lenh('INSERT INTO YeuThich VALUES (?,?,?)', ma_nd, ma_game, date.today())

    def bo_yeu_thich(self, ma_nd, ma_game):
        self.db.lenh('DELETE FROM YeuThich WHERE maND=? AND maGame=?', ma_nd, ma_game)

    def game_yeu_thich(self, ma_nd):
        return self.db.nhieu(self._GAME + "JOIN YeuThich y ON y.maGame=g.maGame WHERE y.maND=? AND "
                             "g.trangThai='DaDang'", ma_nd)

    # ---- báo cáo vi phạm
    def bao_cao_dang_cho_cua(self, ma_nd, ma_game):
        return self.db.mot("SELECT 1 AS co FROM BaoCaoViPham WHERE maNguoiBaoCao=? AND maGame=? "
                           "AND trangThai='ChuaXuLy'", ma_nd, ma_game) is not None

    def them_bao_cao(self, ma_game, ma_nd, ly_do):
        return self.db.them('BaoCaoViPham', maGame=ma_game, maNguoiBaoCao=ma_nd, lyDo=ly_do,
                            trangThai='ChuaXuLy', ngayBC=datetime.now())

    def bao_cao(self, ma_bc):
        return self.db.mot('SELECT * FROM BaoCaoViPham WITH (UPDLOCK) WHERE maBC=?', ma_bc)

    def bao_cao_chua_xu_ly(self):
        return self.db.nhieu("SELECT b.*, g.tenGame, n.hoTen AS nguoiBaoCao FROM BaoCaoViPham b "
                             'JOIN Game g ON g.maGame=b.maGame JOIN NguoiDung n ON n.maND=b.maNguoiBaoCao '
                             "WHERE b.trangThai='ChuaXuLy' ORDER BY b.maBC")

    def xu_ly_bao_cao(self, ma_bc, trang_thai, ma_qtv):
        self.db.lenh('UPDATE BaoCaoViPham SET trangThai=?, maNguoiXuLy=? WHERE maBC=?', trang_thai, ma_qtv, ma_bc)

    # ---- học phần, giao game, thống kê
    def hoc_phan(self, ma_hp):
        return self.db.mot('SELECT * FROM LopHocPhan WHERE maHP=?', ma_hp)

    def hoc_phan_cua(self, ma_gv):
        return self.db.nhieu('SELECT h.*, (SELECT COUNT(*) FROM SinhVien_HocPhan s WHERE s.maHP=h.maHP) AS soSV '
                             'FROM LopHocPhan h WHERE h.maGV=?', ma_gv)

    def sinh_vien_hoc_phan(self, ma_hp):
        return self.db.nhieu('SELECT n.maND, n.hoTen, n.mssv FROM SinhVien_HocPhan s JOIN NguoiDung n '
                             'ON n.maND=s.maND WHERE s.maHP=? ORDER BY n.mssv', ma_hp)

    def them_giao_game(self, ma_hp, ma_game, han):
        return self.db.them('GiaoGame', maHP=ma_hp, maGame=ma_game, ngayGiao=date.today(), hanHoanThanh=han,
                            trangThai='DangHieuLuc')

    def giao_game(self, ma_giao):
        return self.db.mot('SELECT g.*, h.maGV FROM GiaoGame g JOIN LopHocPhan h ON h.maHP=g.maHP '
                           'WHERE maGiao=?', ma_giao)

    def giao_theo_hoc_phan(self, ma_hp):
        return self.db.nhieu('SELECT gg.*, g.tenGame FROM GiaoGame gg JOIN Game g ON g.maGame=gg.maGame '
                             'WHERE gg.maHP=? ORDER BY gg.maGiao DESC', ma_hp)

    def huy_giao(self, ma_giao):
        self.db.lenh("UPDATE GiaoGame SET trangThai='DaHuy' WHERE maGiao=?", ma_giao)

    def sinh_vien_da_tai(self, ma_hp, ma_game):
        return {d['maND'] for d in self.db.nhieu(
            'SELECT DISTINCT l.maND FROM LuotTai l JOIN PhienBan p ON p.maPB=l.maPB '
            'JOIN SinhVien_HocPhan s ON s.maND=l.maND WHERE s.maHP=? AND p.maGame=?', ma_hp, ma_game)}

    def thong_ke_he_thong(self):
        return {
            'soNguoiDung': self.db.gia_tri('SELECT COUNT(*) FROM NguoiDung'),
            'soGameDaDang': self.db.gia_tri("SELECT COUNT(*) FROM Game WHERE trangThai='DaDang'"),
            'tongLuotTai': self.db.gia_tri('SELECT COUNT(*) FROM LuotTai'),
            'noiBat': self.db.nhieu("SELECT TOP 5 maGame, tenGame, luotTai, diemTB FROM Game "
                                    "WHERE trangThai='DaDang' ORDER BY luotTai DESC, diemTB DESC"),
        }

"""NGHIỆP VỤ (entity): tên lớp và phương thức theo CD-01. Quy tắc nghiệp vụ nằm ở đây."""
import secrets
from datetime import date, datetime, timedelta

import cau_hinh
from tien_ich import LoiNghiepVu, bam_mat_khau, khop_mat_khau

TEN_TRANG_THAI = {'Nhap': 'Nháp', 'ChoDuyet': 'Chờ duyệt', 'DaDang': 'Đã đăng', 'BiTuChoi': 'Bị từ chối',
                  'DaAn': 'Đã ẩn'}


class ThucThe:
    def __init__(self, kho, du_lieu=None):
        self.kho = kho
        self.d = du_lieu or {}

    def __getattr__(self, ten):
        try:
            return self.__dict__['d'][ten]
        except KeyError:
            raise AttributeError(ten)


class NguoiDung(ThucThe):
    @classmethod
    def lay(cls, kho, ma):
        d = kho.nguoi_dung(ma)
        if not d:
            raise LoiNghiepVu('Không tìm thấy người dùng', 404)
        return cls(kho, d)

    @classmethod
    def timTheoEmail(cls, kho, email):
        d = kho.nguoi_dung_theo_email(email.strip().lower())
        return cls(kho, d) if d else None

    @staticmethod
    def kiemTraEmail(kho, email):
        if '@' not in email or email.split('@')[-1] not in cau_hinh.MIEN_EMAIL_TRUONG:
            raise LoiNghiepVu('Email phải thuộc miền của trường: @' + ', @'.join(cau_hinh.MIEN_EMAIL_TRUONG),
                              truong='email')
        if kho.nguoi_dung_theo_email(email):
            raise LoiNghiepVu('Email đã được đăng ký, hãy đăng nhập', 409, 'email')

    @classmethod
    def taoTaiKhoan(cls, kho, ho_ten, email, mat_khau):
        ma = kho.them_nguoi_dung(hoTen=ho_ten, email=email, matKhauHash=bam_mat_khau(mat_khau),
                                 vaiTro='SINH_VIEN', trangThai='ChoXacThuc')
        return cls.lay(kho, ma)

    def kichHoat(self):
        self.kho.sua_nguoi_dung(self.maND, trangThai='HoatDong')
        self.kho.xoa_ma_xac_thuc(self.maND)

    def moTamKhoaNeuHetHan(self):
        if self.trangThai == 'TamKhoa' and self.khoaDen and self.khoaDen <= datetime.now():
            self.kho.sua_nguoi_dung(self.maND, trangThai='HoatDong', soLanSai=0, khoaDen=None)
            self.d.update(trangThai='HoatDong', soLanSai=0, khoaDen=None)

    def kiemTraMatKhau(self, mat_khau):
        return khop_mat_khau(mat_khau, self.matKhauHash)

    def ghiNhanSai(self):
        so_lan = self.soLanSai + 1
        if so_lan >= cau_hinh.SO_LAN_SAI_TOI_DA:
            self.kho.sua_nguoi_dung(self.maND, soLanSai=so_lan, trangThai='TamKhoa',
                                    khoaDen=datetime.now() + timedelta(minutes=cau_hinh.PHUT_TAM_KHOA))
        else:
            self.kho.sua_nguoi_dung(self.maND, soLanSai=so_lan)
        return so_lan

    def laQuanTriCuoi(self):
        return (self.vaiTro == 'QUAN_TRI' and self.trangThai == 'HoatDong'
                and self.kho.so_quan_tri_hoat_dong() <= 1)

    def kiemTraDuocKhoa(self):
        if self.laQuanTriCuoi():
            raise LoiNghiepVu('Cần có ít nhất một Quản trị viên hoạt động', 409)

    def khoa(self):
        self.kho.sua_nguoi_dung(self.maND, trangThai='BiKhoa')

    def moKhoa(self):
        self.kho.sua_nguoi_dung(self.maND, trangThai='HoatDong', soLanSai=0, khoaDen=None)


class PhienDangNhap(ThucThe):
    def taoPhien(self, ma_nd):
        ma = secrets.token_hex(32)
        self.kho.them_phien(ma, ma_nd, datetime.now() + timedelta(hours=cau_hinh.GIO_PHIEN))
        return ma

    def huyTatCa(self, ma_nd):
        self.kho.xoa_moi_phien(ma_nd)


class ThongBao(ThucThe):
    def gui(self, ds_ma_nd, noi_dung):
        for ma in set(ds_ma_nd):
            self.kho.them_thong_bao(ma, noi_dung)


class NhatKy(ThucThe):
    def ghi(self, ma_nd, hanh_dong):
        self.kho.them_nhat_ky(ma_nd, hanh_dong)


class Game(ThucThe):
    @classmethod
    def lay(cls, kho, ma):
        d = kho.game(ma)
        if not d:
            raise LoiNghiepVu('Không tìm thấy game', 404)
        return cls(kho, d)

    @staticmethod
    def kiemTraThongTin(tt):
        thieu = {'tenGame': 'tên game', 'moTa': 'mô tả', 'maTL': 'thể loại', 'maMH': 'môn học'}
        loi = [ten for khoa, ten in thieu.items() if not tt.get(khoa)]
        if loi:
            raise LoiNghiepVu('Còn thiếu: ' + ', '.join(loi), truong=','.join(k for k in thieu if not tt.get(k)))

    def kiemTraChuSoHuu(self, ma_nd):
        if self.maNguoiDang != ma_nd:
            raise LoiNghiepVu('Bạn không phải người đăng game này', 403)

    def kiemTraNguoiDuyet(self, ma_nd):
        if self.maNguoiDang == ma_nd:
            raise LoiNghiepVu('Không được duyệt game của chính mình', 403)

    def kiemTraDaDang(self):
        if self.trangThai != 'DaDang':
            raise LoiNghiepVu(f'Game không khả dụng (trạng thái: {TEN_TRANG_THAI[self.trangThai]})', 409)

    def capNhatTrangThai(self, trang_thai, **them):
        self.kho.sua_game(self.maGame, trangThai=trang_thai, **them)
        self.d['trangThai'] = trang_thai

    def tinhLaiDiemTB(self):
        return self.kho.tinh_lai_diem_tb(self.maGame)

    def tangLuotTai(self):
        self.kho.tang_luot_tai(self.maGame)


class PhienBan(ThucThe):
    @classmethod
    def lay(cls, kho, ma):
        d = kho.phien_ban(ma)
        if not d:
            raise LoiNghiepVu('Không tìm thấy phiên bản', 404)
        return cls(kho, d)

    def tao(self, ma_game, so_phien_ban, tep, ten_goc, ghi_chu=''):
        ten, kich_thuoc, duoi = tep
        return self.kho.them_phien_ban(maGame=ma_game, soPhienBan=so_phien_ban, duongDanTep=ten,
                                       tenTepGoc=ten_goc[-255:], dungLuong=kich_thuoc, dinhDang=duoi,
                                       ghiChu=ghi_chu, trangThai='ChoDuyet', ngayTao=datetime.now())

    def capNhatTrangThai(self, trang_thai):
        self.kho.doi_trang_thai_phien_ban(self.maPB, trang_thai)


class LuotTai(ThucThe):
    def timLuotGanNhat(self, ma_nd, ma_pb):
        tu_luc = datetime.now() - timedelta(minutes=cau_hinh.CUA_SO_LUOT_TAI_PHUT)
        return self.kho.luot_gan_nhat(ma_nd, ma_pb, tu_luc)

    def ghiLuot(self, ma_nd, ma_pb):
        self.kho.ghi_luot(ma_nd, ma_pb)

    def daTai(self, ma_nd, ma_game):
        return self.kho.da_tai(ma_nd, ma_game)

    def demSinhVienDaTai(self, ma_hp, ma_game):
        return self.kho.sinh_vien_da_tai(ma_hp, ma_game)


class DanhGia(ThucThe):
    def taoHoacCapNhat(self, ma_nd, ma_game, so_sao):
        cu = self.kho.danh_gia_cua(ma_nd, ma_game)                 # timDanhGia
        if cu:
            self.kho.sua_danh_gia(cu['maDG'], so_sao)              # capNhatSoSao
        else:
            self.kho.them_danh_gia(ma_nd, ma_game, so_sao)         # taoMoi


class BinhLuan(ThucThe):
    @staticmethod
    def kiemTraTuCam(noi_dung):
        if any(t in noi_dung.lower() for t in cau_hinh.TU_CAM):
            raise LoiNghiepVu('Bình luận chứa từ bị cấm, đánh giá cũ được giữ nguyên', truong='noiDung')

    def gui(self, ma_nd, ma_game, noi_dung):
        self.kho.them_binh_luan(ma_nd, ma_game, noi_dung)


class BaoCaoViPham(ThucThe):
    def taoBaoCao(self, ma_game, ma_nd, ly_do):
        if self.kho.bao_cao_dang_cho_cua(ma_nd, ma_game):
            raise LoiNghiepVu('Bạn đã có một báo cáo đang chờ xử lý cho game này', 409)
        return self.kho.them_bao_cao(ma_game, ma_nd, ly_do)

    @classmethod
    def lay(cls, kho, ma):
        d = kho.bao_cao(ma)
        if not d:
            raise LoiNghiepVu('Không tìm thấy báo cáo', 404)
        return cls(kho, d)

    def kiemTraChuaXuLy(self):
        if self.trangThai != 'ChuaXuLy':
            raise LoiNghiepVu('Báo cáo đã được xử lý', 409)

    def xuLy(self, ket_qua, ma_qtv):
        self.kho.xu_ly_bao_cao(self.maBC, ket_qua, ma_qtv)


class LopHocPhan(ThucThe):
    @classmethod
    def lay(cls, kho, ma):
        d = kho.hoc_phan(ma)
        if not d:
            raise LoiNghiepVu('Không tìm thấy học phần', 404)
        return cls(kho, d)

    def kiemTraPhuTrach(self, ma_gv):
        if self.maGV != ma_gv:
            raise LoiNghiepVu('Bạn không phụ trách học phần này', 403)

    def layDanhSachSV(self):
        return self.kho.sinh_vien_hoc_phan(self.maHP)


class GiaoGame(ThucThe):
    def giao(self, ma_hp, ma_game, han):
        if han < date.today():
            raise LoiNghiepVu('Hạn hoàn thành không được trước ngày giao', truong='han')
        return self.kho.them_giao_game(ma_hp, ma_game, han)

    def huyGiao(self, ma_giao):
        self.kho.huy_giao(ma_giao)

"""UC-01 Đăng ký, UC-02 Đăng nhập, UC-13 Quản lý người dùng."""
import secrets
from datetime import datetime, timedelta

import cau_hinh
from control import Controller
from entity import NguoiDung, NhatKy, PhienDangNhap
from tien_ich import DichVuEmail, LoiNghiepVu


class DangKyController(Controller):
    def dangKy(self, ho_ten, email, mat_khau):
        email = email.strip().lower()
        if not ho_ten.strip():
            raise LoiNghiepVu('Hãy nhập họ tên', truong='hoTen')
        if len(mat_khau) < 8:
            raise LoiNghiepVu('Mật khẩu cần ít nhất 8 ký tự', truong='matKhau')
        NguoiDung.kiemTraEmail(self.kho, email)
        nd = NguoiDung.taoTaiKhoan(self.kho, ho_ten.strip(), email, mat_khau)
        self.guiEmailXacThuc(nd)

    def guiLai(self, email):
        nd = NguoiDung.timTheoEmail(self.kho, email)
        if nd and nd.trangThai == 'ChoXacThuc':
            self.kho.xoa_ma_xac_thuc(nd.maND)
            self.guiEmailXacThuc(nd)

    def guiEmailXacThuc(self, nd):
        ma = secrets.token_hex(24)
        self.kho.them_ma_xac_thuc(ma, nd.maND, datetime.now() + timedelta(hours=cau_hinh.GIO_LIEN_KET_XAC_THUC))
        DichVuEmail().gui(nd.email, 'Xác thực tài khoản GameVault',
                          f'Mở liên kết sau (còn hạn {cau_hinh.GIO_LIEN_KET_XAC_THUC} giờ):\n'
                          f'{cau_hinh.DIA_CHI}/#/xacthuc/{ma}')

    def xacThuc(self, ma):
        d = self.kho.ma_xac_thuc(ma)
        if not d or d['hetHan'] < datetime.now():
            raise LoiNghiepVu('Liên kết không hợp lệ hoặc đã hết hạn, hãy gửi lại email xác thực')
        NguoiDung.lay(self.kho, d['maND']).kichHoat()


class DangNhapController(Controller):
    def dangNhap(self, email, mat_khau):
        nd = NguoiDung.timTheoEmail(self.kho, email)
        if not nd:
            raise LoiNghiepVu('Email hoặc mật khẩu không đúng', 401)
        nd.moTamKhoaNeuHetHan()
        if nd.trangThai != 'HoatDong':
            ly_do = {'ChoXacThuc': 'Tài khoản chưa xác thực email',
                     'TamKhoa': f'Tài khoản đang tạm khóa đến {nd.khoaDen:%H:%M}' if nd.khoaDen else 'Tạm khóa',
                     'BiKhoa': 'Tài khoản đã bị khóa'}[nd.trangThai]
            raise LoiNghiepVu(ly_do, 403)
        if not nd.kiemTraMatKhau(mat_khau):
            so_lan = nd.ghiNhanSai()
            self.kho.db.commit()            # giữ bộ đếm dù yêu cầu bị từ chối
            if so_lan >= cau_hinh.SO_LAN_SAI_TOI_DA:
                raise LoiNghiepVu(f'Sai {so_lan} lần: tài khoản bị tạm khóa {cau_hinh.PHUT_TAM_KHOA} phút', 403)
            raise LoiNghiepVu('Email hoặc mật khẩu không đúng', 401)
        self.kho.sua_nguoi_dung(nd.maND, soLanSai=0)
        return PhienDangNhap(self.kho).taoPhien(nd.maND)

    def dangXuat(self, ma_phien):
        self.kho.xoa_phien(ma_phien)


class NguoiDungController(Controller):
    def layDanhSach(self):
        return self.kho.tat_ca_nguoi_dung()

    def khoa(self, qtv, ma_nd):
        nd = NguoiDung.lay(self.kho, ma_nd)
        nd.kiemTraDuocKhoa()
        nd.khoa()
        PhienDangNhap(self.kho).huyTatCa(ma_nd)
        NhatKy(self.kho).ghi(qtv.maND, f'Khóa tài khoản {nd.email}')

    def moKhoa(self, qtv, ma_nd):
        nd = NguoiDung.lay(self.kho, ma_nd)
        if nd.trangThai == 'ChoXacThuc':
            raise LoiNghiepVu('Tài khoản đang chờ xác thực email', 409)
        nd.moKhoa()
        NhatKy(self.kho).ghi(qtv.maND, f'Mở khóa tài khoản {nd.email}')

    def doiVaiTro(self, qtv, ma_nd, vai_tro):
        if vai_tro not in ('SINH_VIEN', 'GIANG_VIEN', 'QUAN_TRI'):
            raise LoiNghiepVu('Vai trò không hợp lệ')
        nd = NguoiDung.lay(self.kho, ma_nd)
        if vai_tro != 'QUAN_TRI' and nd.laQuanTriCuoi():
            raise LoiNghiepVu('Không thể hạ quyền Quản trị viên hoạt động cuối cùng', 409)
        self.kho.sua_nguoi_dung(ma_nd, vaiTro=vai_tro)
        NhatKy(self.kho).ghi(qtv.maND, f'Đổi vai trò {nd.email} thành {vai_tro}')

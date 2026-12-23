"""UC-12 Xử lý báo cáo vi phạm, UC-14 Quản lý danh mục."""
from control import Controller
from entity import BaoCaoViPham, Game, NhatKy, ThongBao
from tien_ich import LoiNghiepVu


class XuLyBaoCaoController(Controller):
    def layBaoCaoChoXuLy(self):
        return self.kho.bao_cao_chua_xu_ly()

    def xuLy(self, qtv, ma_bc, vi_pham):
        bc = BaoCaoViPham.lay(self.kho, ma_bc)
        bc.kiemTraChuaXuLy()
        g = Game.lay(self.kho, bc.maGame)
        tb = ThongBao(self.kho)
        if vi_pham:
            g.capNhatTrangThai('DaAn')
            bc.xuLy('DaXuLy', qtv.maND)
            tb.gui([g.maNguoiDang], f'Game "{g.tenGame}" bị ẩn do vi phạm: {bc.lyDo}')
            tb.gui([bc.maNguoiBaoCao], f'Báo cáo của bạn về "{g.tenGame}" đã được xác nhận')
        else:
            bc.xuLy('DaBacBo', qtv.maND)
            tb.gui([bc.maNguoiBaoCao], f'Báo cáo của bạn về "{g.tenGame}" bị bác bỏ')
        NhatKy(self.kho).ghi(qtv.maND, f'Xử lý báo cáo {ma_bc}: ' + ('ẩn game' if vi_pham else 'bác bỏ'))


class DanhMucController(Controller):
    TEN = {'theloai': 'TheLoai', 'monhoc': 'MonHoc'}

    def _bang(self, loai):
        if loai not in self.TEN:
            raise LoiNghiepVu('Loại danh mục không hợp lệ', 404)
        return self.TEN[loai]

    def luu(self, loai, ma, ten):
        bang, ten = self._bang(loai), ten.strip()[:100]
        if not ten:
            raise LoiNghiepVu('Hãy nhập tên danh mục', truong='ten')
        if self.kho.trung_ten_danh_muc(bang, ten, ma):
            raise LoiNghiepVu('Tên danh mục đã tồn tại', 409, 'ten')
        if ma:
            self.kho.sua_danh_muc(bang, ma, ten)
        else:
            self.kho.them_danh_muc(bang, ten)

    def xoa(self, loai, ma):
        bang = self._bang(loai)
        so = self.kho.so_game_cua_danh_muc(bang, ma)
        if so:
            raise LoiNghiepVu(f'Không xóa được: còn {so} game đang dùng danh mục này', 409)
        self.kho.xoa_danh_muc(bang, ma)

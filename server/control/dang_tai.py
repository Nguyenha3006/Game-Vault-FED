"""UC-08 Đăng tải, UC-09 Quản lý game của tôi, UC-10 Duyệt game."""
from control import Controller
from entity import Game, NhatKy, PhienBan, ThongBao
from tien_ich import KhoTep, LoiNghiepVu

CAC_TRUONG = ('tenGame', 'moTa', 'mucTieuHocTap', 'huongDan', 'doTuoi', 'maTL', 'maMH')


def lam_sach(tt):
    kq = {k: (tt.get(k) or '').strip() if isinstance(tt.get(k), str) else tt.get(k) for k in CAC_TRUONG}
    kq['maTL'] = int(kq['maTL']) if kq['maTL'] else None
    kq['maMH'] = int(kq['maMH']) if kq['maMH'] else None
    return kq


def bao_cho_duyet(kho, game):
    ds = [n['maND'] for n in kho.nguoi_duyet() if n['maND'] != game.maNguoiDang]
    ThongBao(kho).gui(ds, f'Game "{game.tenGame}" đang chờ duyệt')
    ThongBao(kho).gui([game.maNguoiDang], f'Đã gửi duyệt game "{game.tenGame}"')


class DangGameController(Controller):
    def dangGame(self, nguoi, thong_tin, tep, so_phien_ban, gui_duyet):
        """tep: (đối tượng tệp, tên gốc) hoặc None."""
        tt = lam_sach(thong_tin)
        if not tt['tenGame']:
            raise LoiNghiepVu('Hãy nhập tên game', truong='tenGame')
        if gui_duyet:
            Game.kiemTraThongTin(tt)
            if not tep:
                raise LoiNghiepVu('Hãy chọn tệp game', truong='tep')
        da_luu = KhoTep().luu(*tep) if tep else None
        trang_thai = 'ChoDuyet' if gui_duyet else 'Nhap'
        ma = self.kho.them_game(**tt, trangThai=trang_thai, maNguoiDang=nguoi.maND)
        if da_luu:
            PhienBan(self.kho).tao(ma, so_phien_ban or '1.0', da_luu, tep[1])
        if gui_duyet:
            bao_cho_duyet(self.kho, Game.lay(self.kho, ma))
        return {'maGame': ma, 'trangThai': trang_thai}


class QuanLyGameController(Controller):
    def layGame(self, nguoi):
        ds = self.kho.game_theo_nguoi_dang(nguoi.maND)
        for g in ds:
            pb = self.kho.phien_ban_cua_game(g['maGame'])
            g['phienBan'] = [{k: v for k, v in p.items() if k != 'duongDanTep'} for p in pb]
        return ds

    def _game_cua_toi(self, nguoi, ma_game):
        g = Game.lay(self.kho, ma_game)
        g.kiemTraChuSoHuu(nguoi.maND)
        if g.trangThai == 'DaAn':
            raise LoiNghiepVu('Game đã bị ẩn, không thể thay đổi', 409)
        return g

    def suaThongTin(self, nguoi, ma_game, thong_tin):
        g = self._game_cua_toi(nguoi, ma_game)
        if g.trangThai not in ('Nhap', 'BiTuChoi'):
            raise LoiNghiepVu('Chỉ sửa thông tin khi game là Nháp hoặc Bị từ chối', 409)
        tt = lam_sach(thong_tin)
        if not tt['tenGame']:
            raise LoiNghiepVu('Hãy nhập tên game', truong='tenGame')
        self.kho.sua_game(ma_game, **tt, trangThai='Nhap', lyDoTuChoi=None)

    def capNhatPhienBan(self, nguoi, ma_game, tep, so_phien_ban, ghi_chu):
        g = self._game_cua_toi(nguoi, ma_game)
        if g.trangThai == 'ChoDuyet' or self.kho.ban_theo_trang_thai(ma_game, 'ChoDuyet') and g.trangThai == 'DaDang':
            raise LoiNghiepVu('Đang có một phiên bản chờ duyệt', 409)
        if not tep or not so_phien_ban.strip():
            raise LoiNghiepVu('Hãy nhập số phiên bản và chọn tệp', truong='tep')
        da_luu = KhoTep().luu(*tep)
        if g.trangThai != 'DaDang':
            cu = self.kho.ban_theo_trang_thai(ma_game, 'ChoDuyet')
            if cu:                                  # bản nháp cũ được thay bằng bản mới
                self.kho.doi_trang_thai_phien_ban(cu['maPB'], 'DaThayThe')
        PhienBan(self.kho).tao(ma_game, so_phien_ban.strip()[:20], da_luu, tep[1], ghi_chu[:500])
        if g.trangThai == 'DaDang':
            bao_cho_duyet(self.kho, g)

    def guiDuyet(self, nguoi, ma_game):
        g = self._game_cua_toi(nguoi, ma_game)
        if g.trangThai != 'Nhap':
            raise LoiNghiepVu('Chỉ gửi duyệt game đang là Nháp (game bị từ chối cần chỉnh sửa trước)', 409)
        Game.kiemTraThongTin(g.d)
        if not self.kho.ban_theo_trang_thai(ma_game, 'ChoDuyet'):
            raise LoiNghiepVu('Hãy tải lên tệp game trước khi gửi duyệt', truong='tep')
        g.capNhatTrangThai('ChoDuyet')
        bao_cho_duyet(self.kho, g)

    def xoaGame(self, nguoi, ma_game):
        g = self._game_cua_toi(nguoi, ma_game)
        g.capNhatTrangThai('DaAn')
        NhatKy(self.kho).ghi(nguoi.maND, f'Người đăng gỡ game "{g.tenGame}"')


class DuyetGameController(Controller):
    def layDanhSachChoDuyet(self):
        ds = self.kho.game_cho_duyet()
        for g in ds:
            pb = self.kho.ban_theo_trang_thai(g['maGame'], 'ChoDuyet')
            g['banChoDuyet'] = {k: v for k, v in pb.items() if k != 'duongDanTep'} if pb else None
        return ds

    def taiThu(self, nguoi, ma_game):
        """Người duyệt tải thử bản chờ duyệt; không tính lượt tải."""
        Game.lay(self.kho, ma_game)
        pb = self.kho.ban_theo_trang_thai(ma_game, 'ChoDuyet')
        if not pb:
            raise LoiNghiepVu('Không có bản chờ duyệt', 404)
        return KhoTep().duong_dan(pb['duongDanTep']), pb['tenTepGoc']

    def duyet(self, nguoi, ma_game, dong_y, ly_do):
        g = Game.lay(self.kho, ma_game)
        d = self.kho.ban_theo_trang_thai(ma_game, 'ChoDuyet')
        ban_moi = g.trangThai == 'DaDang' and d is not None
        if g.trangThai != 'ChoDuyet' and not ban_moi:
            raise LoiNghiepVu('Game không còn chờ duyệt', 409)
        g.kiemTraNguoiDuyet(nguoi.maND)
        ly_do = ly_do.strip()[:500]
        if not dong_y and not ly_do:
            raise LoiNghiepVu('Từ chối phải có lý do', truong='lyDo')
        pb = PhienBan(self.kho, d)
        if dong_y:
            pb.capNhatTrangThai('DaDuyet')
            self.kho.thay_the_ban_cu(ma_game, pb.maPB)
            g.capNhatTrangThai('DaDang', maNguoiDuyet=nguoi.maND, lyDoTuChoi=None)
            ket_qua = 'được duyệt'
        else:
            pb.capNhatTrangThai('BiTuChoi')
            if ban_moi:                              # bản cũ đã duyệt vẫn hiển thị
                g.capNhatTrangThai('DaDang', maNguoiDuyet=nguoi.maND)
            else:
                g.capNhatTrangThai('BiTuChoi', maNguoiDuyet=nguoi.maND, lyDoTuChoi=ly_do)
            ket_qua = f'bị từ chối: {ly_do}'
        doi_tuong = f'phiên bản {pb.soPhienBan} của game' if ban_moi else 'game'
        NhatKy(self.kho).ghi(nguoi.maND, f'Duyệt {doi_tuong} "{g.tenGame}": {ket_qua}')
        ThongBao(self.kho).gui([g.maNguoiDang], f'{doi_tuong.capitalize()} "{g.tenGame}" {ket_qua}')

"""UC-03 Tìm kiếm, UC-04 Xem chi tiết, UC-05 Tải, UC-06 Đánh giá, UC-07 Yêu thích."""
from control import Controller
from entity import BaoCaoViPham, BinhLuan, DanhGia, Game, LuotTai, ThongBao
from tien_ich import KhoTep, LoiNghiepVu

CO_TRANG = 9


class TimKiemController(Controller):
    def layBoLoc(self):
        return {'theLoai': self.kho.danh_muc('TheLoai'), 'monHoc': self.kho.danh_muc('MonHoc'),
                'doTuoi': self.kho.do_tuoi_hien_co()}

    def timKiem(self, tu_khoa, ma_tl, ma_mh, do_tuoi, diem, trang):
        ds, tong = self.kho.tim_game_da_dang(tu_khoa.strip(), ma_tl, ma_mh, do_tuoi, diem, max(trang, 1), CO_TRANG)
        return {'game': ds, 'tong': tong, 'soTrang': max(1, -(-tong // CO_TRANG))}


class XemGameController(Controller):
    def xemChiTiet(self, nguoi, ma_game):
        g = Game.lay(self.kho, ma_game)
        duoc_xem_an = nguoi and (nguoi.maND == g.maNguoiDang or nguoi.vaiTro in ('GIANG_VIEN', 'QUAN_TRI'))
        if not duoc_xem_an:
            g.kiemTraDaDang()
        phien_ban = self.kho.phien_ban_cua_game(ma_game)
        if not duoc_xem_an:
            phien_ban = [p for p in phien_ban if p['trangThai'] == 'DaDuyet']
        for p in phien_ban:
            p.pop('duongDanTep')
        return {'game': g.d, 'phienBan': phien_ban, 'danhGia': self.kho.ds_danh_gia(ma_game),
                'binhLuan': self.kho.ds_binh_luan(ma_game),
                'daTai': bool(nguoi) and self.kho.da_tai(nguoi.maND, ma_game),
                'yeuThich': bool(nguoi) and self.kho.da_yeu_thich(nguoi.maND, ma_game)}

    def baoCao(self, nguoi, ma_game, ly_do):
        g = Game.lay(self.kho, ma_game)
        g.kiemTraDaDang()
        if not ly_do.strip():
            raise LoiNghiepVu('Hãy nhập lý do báo cáo', truong='lyDo')
        BaoCaoViPham(self.kho).taoBaoCao(ma_game, nguoi.maND, ly_do.strip()[:500])
        ThongBao(self.kho).gui([q['maND'] for q in self.kho.quan_tri_vien()],
                               f'Có báo cáo vi phạm mới cho game "{g.tenGame}"')


class TaiGameController(Controller):
    def taiGame(self, nguoi, ma_game, ma_pb):
        g = Game.lay(self.kho, ma_game)
        g.kiemTraDaDang()
        pb = self.kho.phien_ban(ma_pb) if ma_pb else self.kho.ban_theo_trang_thai(ma_game, 'DaDuyet')
        if not pb or pb['maGame'] != ma_game or pb['trangThai'] != 'DaDuyet':
            raise LoiNghiepVu('Phiên bản không khả dụng', 409)
        duong_dan = KhoTep().duong_dan(pb['duongDanTep'])
        if not duong_dan.is_file():
            raise LoiNghiepVu('Tệp không còn trong kho', 404)
        lt = LuotTai(self.kho)
        if not lt.timLuotGanNhat(nguoi.maND, pb['maPB']):
            lt.ghiLuot(nguoi.maND, pb['maPB'])
            g.tangLuotTai()
        return duong_dan, pb['tenTepGoc']


class DanhGiaController(Controller):
    def guiDanhGia(self, nguoi, ma_game, so_sao, noi_dung):
        g = Game.lay(self.kho, ma_game)
        g.kiemTraDaDang()
        if not LuotTai(self.kho).daTai(nguoi.maND, ma_game):
            raise LoiNghiepVu('Bạn cần tải/chơi game trước khi đánh giá', 403)
        if not 1 <= so_sao <= 5:
            raise LoiNghiepVu('Số sao từ 1 đến 5', truong='soSao')
        noi_dung = noi_dung.strip()[:500]
        BinhLuan.kiemTraTuCam(noi_dung)
        DanhGia(self.kho).taoHoacCapNhat(nguoi.maND, ma_game, so_sao)
        if noi_dung:
            BinhLuan(self.kho).gui(nguoi.maND, ma_game, noi_dung)
        return {'diemTB': g.tinhLaiDiemTB()}


class YeuThichController(Controller):
    def doiYeuThich(self, nguoi, ma_game):
        if self.kho.da_yeu_thich(nguoi.maND, ma_game):
            self.kho.bo_yeu_thich(nguoi.maND, ma_game)
            return {'yeuThich': False}
        Game.lay(self.kho, ma_game).kiemTraDaDang()
        self.kho.them_yeu_thich(nguoi.maND, ma_game)
        return {'yeuThich': True}

    def danhSach(self, nguoi):
        return self.kho.game_yeu_thich(nguoi.maND)

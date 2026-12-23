"""UC-11 Giao game cho học phần, UC-15 Thống kê, báo cáo."""
from datetime import date

from control import Controller
from entity import Game, GiaoGame, LopHocPhan, LuotTai, NhatKy, ThongBao
from tien_ich import LoiNghiepVu


class GiaoGameController(Controller):
    def layHocPhan(self, gv):
        return self.kho.hoc_phan_cua(gv.maND)

    def giao(self, gv, ma_game, ma_hp, han):
        hp = LopHocPhan.lay(self.kho, ma_hp)
        hp.kiemTraPhuTrach(gv.maND)
        g = Game.lay(self.kho, ma_game)
        g.kiemTraDaDang()
        try:
            han = date.fromisoformat(han)
        except ValueError:
            raise LoiNghiepVu('Hãy chọn hạn hoàn thành', truong='han')
        GiaoGame(self.kho).giao(ma_hp, ma_game, han)
        sv = hp.layDanhSachSV()
        ThongBao(self.kho).gui([s['maND'] for s in sv],
                               f'Học phần {hp.tenHP}: giao game "{g.tenGame}", hạn {han:%d/%m/%Y}')
        NhatKy(self.kho).ghi(gv.maND, f'Giao game "{g.tenGame}" cho học phần {ma_hp}')
        return {'soSinhVien': len(sv)}

    def huy(self, gv, ma_giao):
        d = self.kho.giao_game(ma_giao)
        if not d or d['maGV'] != gv.maND:
            raise LoiNghiepVu('Bạn không phụ trách việc giao này', 403)
        if d['trangThai'] != 'DangHieuLuc' or d['hanHoanThanh'] < date.today():
            raise LoiNghiepVu('Chỉ hủy được việc giao đang hiệu lực', 409)
        GiaoGame(self.kho).huyGiao(ma_giao)
        NhatKy(self.kho).ghi(gv.maND, f'Hủy giao game mã {d["maGame"]} của học phần {d["maHP"]}')


class ThongKeController(Controller):
    def xemTienDo(self, gv, ma_hp):
        hp = LopHocPhan.lay(self.kho, ma_hp)
        hp.kiemTraPhuTrach(gv.maND)
        sv = hp.layDanhSachSV()
        ket_qua = []
        for gg in self.kho.giao_theo_hoc_phan(ma_hp):
            da_tai = LuotTai(self.kho).demSinhVienDaTai(ma_hp, gg['maGame'])
            if gg['trangThai'] == 'DangHieuLuc' and gg['hanHoanThanh'] < date.today():
                gg['trangThai'] = 'DaHetHan'
            gg.update(soDaTai=len(da_tai), tongSV=len(sv),
                      tiLe=round(100 * len(da_tai) / len(sv)) if sv else 0,
                      chuaTai=[s for s in sv if s['maND'] not in da_tai])
            ket_qua.append(gg)
        return ket_qua

    def heThong(self):
        return self.kho.thong_ke_he_thong()

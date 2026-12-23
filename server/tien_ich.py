"""Dịch vụ kỹ thuật: băm mật khẩu, kho tệp game, email giả lập, lỗi nghiệp vụ."""
import hashlib
import hmac
import secrets
import uuid
import zipfile
from datetime import datetime

import cau_hinh


class LoiNghiepVu(Exception):
    def __init__(self, thong_bao, ma=400, truong=None):
        super().__init__(thong_bao)
        self.thong_bao, self.ma, self.truong = thong_bao, ma, truong


def bam_mat_khau(mat_khau):
    muoi = secrets.token_bytes(16)
    ma = hashlib.scrypt(mat_khau.encode(), salt=muoi, n=2 ** 14, r=8, p=1)
    return f'scrypt${muoi.hex()}${ma.hex()}'


def khop_mat_khau(mat_khau, da_bam):
    _, muoi, ma = da_bam.split('$')
    thu = hashlib.scrypt(mat_khau.encode(), salt=bytes.fromhex(muoi), n=2 ** 14, r=8, p=1)
    return hmac.compare_digest(thu.hex(), ma)


class KhoTep:
    """Kho tệp game. Tệp được đổi tên ngẫu nhiên và không phục vụ trực tiếp qua web."""

    @staticmethod
    def duoi(ten):
        return '.' + ten.rsplit('.', 1)[-1].lower() if '.' in ten else ''

    def luu(self, nguon, ten_goc):
        duoi = self.duoi(ten_goc)
        if duoi not in cau_hinh.DINH_DANG:
            raise LoiNghiepVu('Chỉ nhận tệp ' + ', '.join(cau_hinh.DINH_DANG), truong='tep')
        cau_hinh.KHO_TEP.mkdir(parents=True, exist_ok=True)
        ten = uuid.uuid4().hex + duoi
        dich = cau_hinh.KHO_TEP / ten
        kich_thuoc = 0
        with open(dich, 'wb') as f:
            while khoi := nguon.read(1024 * 1024):
                kich_thuoc += len(khoi)
                if kich_thuoc > cau_hinh.DUNG_LUONG_TOI_DA:
                    break
                f.write(khoi)
        loi = None
        if kich_thuoc > cau_hinh.DUNG_LUONG_TOI_DA:
            loi = 'Tệp vượt quá 200 MB'
        elif kich_thuoc == 0:
            loi = 'Tệp rỗng'
        elif duoi != '.html' and not zipfile.is_zipfile(dich):
            # Kiểm tra cấu trúc tệp; CHƯA phải quét virus
            loi = f'Nội dung tệp không đúng định dạng {duoi}'
        if loi:
            dich.unlink()
            raise LoiNghiepVu(loi, truong='tep')
        return ten, kich_thuoc, duoi

    def duong_dan(self, ten):
        return cau_hinh.KHO_TEP / ten

    def xoa(self, ten):
        self.duong_dan(ten).unlink(missing_ok=True)


class DichVuEmail:
    """Chưa có máy chủ thư: mỗi email được ghi ra một tệp trong hop_thu_gia_lap/."""

    def gui(self, den, tieu_de, noi_dung):
        cau_hinh.HOP_THU.mkdir(parents=True, exist_ok=True)
        ten = f'{datetime.now():%Y%m%d-%H%M%S-%f}.txt'
        (cau_hinh.HOP_THU / ten).write_text(f'Đến: {den}\nTiêu đề: {tieu_de}\n\n{noi_dung}\n', encoding='utf-8')

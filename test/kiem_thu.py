"""Kiểm thử cả 3 tầng: gọi HTTP thật tới máy chủ, máy chủ ghi vào CSDL riêng GameVault_Test.

    python test/kiem_thu.py
"""
import http.cookiejar
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from datetime import date, timedelta
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
TAM = Path(tempfile.mkdtemp(prefix='gamevault_test_'))
CONG = '8027'
os.environ.update(GAMEVAULT_DB='GameVault_Test', GAMEVAULT_KHO=str(TAM / 'kho'),
                  GAMEVAULT_HOPTHU=str(TAM / 'thu'), GAMEVAULT_URL=f'http://127.0.0.1:{CONG}', PYTHONIOENCODING='utf-8')
MK = 'Demo@2026'
ket_qua = []


class Nguoi:
    def __init__(self, email=None):
        self.mo = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        if email:
            ma, d = self.goi('dangnhap', 'POST', {'email': email + '@khcngd.test', 'matKhau': MK})
            assert ma == 200, (email, d)

    def goi(self, duong_dan, cach='GET', du=None, tep=None, tieu_de=True):
        h = {'X-GameVault': '1'} if tieu_de else {}
        than = None
        if tep is not None or (du is not None and cach == 'FORM'):
            bien = 'bienphan123'
            than = b''
            for k, v in (du or {}).items():
                than += f'--{bien}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
            if tep:
                than += (f'--{bien}\r\nContent-Disposition: form-data; name="tep"; filename="{tep[0]}"\r\n'
                         'Content-Type: application/octet-stream\r\n\r\n').encode() + tep[1] + b'\r\n'
            than += f'--{bien}--\r\n'.encode()
            h['Content-Type'] = 'multipart/form-data; boundary=' + bien
            cach = 'POST'
        elif du is not None:
            than = json.dumps(du).encode()
            h['Content-Type'] = 'application/json'
        yc = urllib.request.Request(f'http://127.0.0.1:{CONG}/api/{duong_dan}', data=than, method=cach, headers=h)
        try:
            with self.mo.open(yc, timeout=120) as r:
                noi = r.read()
                ma = r.status
        except urllib.error.HTTPError as e:
            noi, ma = e.read(), e.code
        try:
            return ma, json.loads(noi)
        except ValueError:
            return ma, noi


def kt(ten, dung, chi_tiet=''):
    ket_qua.append(dung)
    print(('ĐẠT ' if dung else 'LỖI ') + ten + ('' if dung else f'  -> {chi_tiet}'))


def mong(ten, tra_loi, ma):
    kt(ten, tra_loi[0] == ma, tra_loi)
    return tra_loi[1]


def zip_bytes():
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w') as z:
        z.writestr('a.txt', 'x')
    return b.getvalue()


def chay():
    khach, admin = Nguoi(), Nguoi('admin')
    gva, gvb, x, s01, s40 = (Nguoi(e) for e in ('gva', 'gvb', 'svx', 's01', 's40'))
    ds = mong('UC-03 khách xem danh sách', khach.goi('game'), 200)
    ten = {g['tenGame']: g['maGame'] for g in ds['game']}
    kt('UC-03 chỉ hiện game Đã đăng', ds['tong'] == 5 and 'Bản nháp của X' not in ten, ds['tong'])
    toan, bi_bc = ten['Đua xe phân số'], ten['Game bị báo cáo']
    mong('Thiếu tiêu đề chống CSRF bị chặn', x.goi(f'game/{toan}/yeuthich', 'POST', tieu_de=False), 403)

    # UC-01, UC-02
    moi = Nguoi()
    tk = {'hoTen': 'Người mới', 'email': 'moi@khcngd.test', 'matKhau': 'MatKhau123'}
    mong('UC-01 sai miền email', moi.goi('dangky', 'POST', dict(tk, email='a@gmail.com')), 400)
    mong('UC-01 đăng ký', moi.goi('dangky', 'POST', tk), 200)
    mong('UC-01 email trùng', moi.goi('dangky', 'POST', tk), 409)
    mong('UC-02 chưa xác thực bị chặn', moi.goi('dangnhap', 'POST', tk), 403)
    thu = next((TAM / 'thu').glob('*.txt')).read_text(encoding='utf-8')
    mong('UC-01 mở liên kết xác thực', moi.goi('xacthuc/' + thu.split('#/xacthuc/')[1].strip(), 'POST'), 200)
    for _ in range(4):
        moi.goi('dangnhap', 'POST', dict(tk, matKhau='sai'))
    mong('UC-02 lần sai thứ 5 tạm khóa', moi.goi('dangnhap', 'POST', dict(tk, matKhau='sai')), 403)
    mong('UC-02 đang tạm khóa, đúng mật khẩu vẫn bị từ chối', moi.goi('dangnhap', 'POST', tk), 403)

    # UC-08
    tt = {'tenGame': 'Game mới', 'moTa': 'mô tả', 'maTL': 1, 'maMH': 1, 'guiDuyet': 'true'}
    mong('UC-08 thiếu thông tin', x.goi('cuatoi', 'FORM', dict(tt, moTa='')), 400)
    mong('UC-08 sai định dạng', x.goi('cuatoi', 'FORM', tt, ('a.exe', b'MZ')), 400)
    mong('UC-08 nội dung không phải zip', x.goi('cuatoi', 'FORM', tt, ('a.zip', b'khong phai zip')), 400)
    mong('UC-08 tệp quá 200 MB', x.goi('cuatoi', 'FORM', tt, ('to.zip', bytes(201 * 1024 * 1024))), 400)
    moi_g = mong('UC-08 gửi duyệt hợp lệ', x.goi('cuatoi', 'FORM', tt, ('g.zip', zip_bytes())), 200)['maGame']
    kt('UC-08 không để lại tệp rác', len(list((TAM / 'kho').iterdir())) == 8, list((TAM / 'kho').iterdir()))

    # UC-10
    mong('UC-10 sinh viên không có quyền duyệt', x.goi('duyet'), 403)
    cho = mong('UC-10 danh sách chờ duyệt', gva.goi('duyet'), 200)
    the_bai = next(g['maGame'] for g in cho if g['tenGame'] == 'Thẻ bài an toàn mạng')
    mong('UC-10 không tự duyệt', gva.goi(f'duyet/{the_bai}', 'POST', {'dongY': True}), 403)
    mong('UC-10 từ chối thiếu lý do', gvb.goi(f'duyet/{the_bai}', 'POST', {'dongY': False}), 400)
    mong('UC-10 duyệt game mới', gvb.goi(f'duyet/{moi_g}', 'POST', {'dongY': True}), 200)

    # UC-09
    mong('UC-09 không phải chủ game',
         s01.goi(f'cuatoi/{moi_g}/phienban', 'FORM', {'soPhienBan': '2'}, ('g.zip', zip_bytes())), 403)
    mong('UC-09 tải phiên bản mới',
         x.goi(f'cuatoi/{moi_g}/phienban', 'FORM', {'soPhienBan': '2.0'}, ('g.zip', zip_bytes())), 200)
    pb = mong('UC-09 xem chi tiết khi chờ duyệt', s01.goi(f'game/{moi_g}'), 200)
    kt('UC-09 người dùng vẫn chỉ thấy bản đã duyệt', [p['soPhienBan'] for p in pb['phienBan']] == ['1.0'], pb['phienBan'])
    mong('UC-09 duyệt bản mới', gva.goi(f'duyet/{moi_g}', 'POST', {'dongY': True}), 200)

    # UC-05, UC-06, UC-07
    mong('UC-05 khách không được tải', khach.goi(f'game/{toan}/tai'), 401)
    truoc = s40.goi(f'game/{toan}')[1]['game']['luotTai']
    mong('UC-06 chưa tải thì không được đánh giá', s40.goi(f'game/{toan}/danhgia', 'POST', {'soSao': 5}), 403)
    mong('UC-05 tải lần 1', s40.goi(f'game/{toan}/tai'), 200)
    mong('UC-05 tải lại ngay', s40.goi(f'game/{toan}/tai'), 200)
    sau = s40.goi(f'game/{toan}')[1]['game']['luotTai']
    kt('UC-05 trong 5 phút chỉ tính 1 lượt', (truoc, sau) == (33, 34), (truoc, sau))
    d = mong('UC-06 đánh giá', s40.goi(f'game/{toan}/danhgia', 'POST', {'soSao': 5, 'noiDung': 'hay'}), 200)
    kt('UC-06 điểm trung bình (4+3+5)/3', d['diemTB'] == 4, d)
    mong('UC-06 bình luận cấm', s40.goi(f'game/{toan}/danhgia', 'POST', {'soSao': 1, 'noiDung': 'vcl'}), 400)
    d = s40.goi(f'game/{toan}/danhgia', 'POST', {'soSao': 2})[1]
    kt('UC-06 sửa đánh giá, không tạo thêm', d['diemTB'] == 3, d)
    kt('UC-07 thêm rồi bỏ yêu thích', s40.goi(f'game/{toan}/yeuthich', 'POST')[1]['yeuThich'] is True
       and s40.goi(f'game/{toan}/yeuthich', 'POST')[1]['yeuThich'] is False)

    # UC-15, UC-11
    td = mong('UC-15 xem tiến độ', gva.goi('hocphan/HP01/tiendo'), 200)
    kt('UC-15 29/40 sinh viên (28 có sẵn + S40)', (td[0]['soDaTai'], td[0]['tongSV']) == (29, 40), td[0]['soDaTai'])
    mong('UC-15 học phần người khác', gvb.goi('hocphan/HP01/tiendo'), 403)
    han = str(date.today() + timedelta(days=7))
    mong('UC-11 game chưa đăng', gva.goi('giaogame', 'POST', {'maGame': the_bai, 'maHP': 'HP01', 'han': han}), 409)
    mong('UC-11 hạn đã qua', gva.goi('giaogame', 'POST', {'maGame': toan, 'maHP': 'HP01', 'han': '2020-01-01'}), 400)
    d = mong('UC-11 giao game', gva.goi('giaogame', 'POST', {'maGame': moi_g, 'maHP': 'HP01', 'han': han}), 200)
    kt('UC-11 thông báo 40 sinh viên', d['soSinhVien'] == 40, d)

    # UC-12, UC-04
    mong('UC-04 báo cáo trùng', Nguoi('s03').goi(f'game/{bi_bc}/baocao', 'POST', {'giaTri': 'x'}), 409)
    bc = mong('UC-12 danh sách báo cáo', admin.goi('baocao'), 200)[0]['maBC']
    mong('UC-12 xác nhận vi phạm', admin.goi(f'baocao/{bc}', 'POST', {'dongY': True}), 200)
    mong('UC-12 không xử lý lại', admin.goi(f'baocao/{bc}', 'POST', {'dongY': False}), 409)
    mong('UC-12 game đã ẩn với người khác', khach.goi(f'game/{bi_bc}'), 409)
    mong('UC-11 không giao game đã ẩn', gva.goi('giaogame', 'POST', {'maGame': bi_bc, 'maHP': 'HP01', 'han': han}), 409)

    # UC-13, UC-14
    nd = {n['email'].split('@')[0]: n['maND'] for n in admin.goi('nguoidung')[1]}
    mong('UC-13 không khóa QTV cuối', admin.goi(f"nguoidung/{nd['admin']}/khoa", 'POST'), 409)
    mong('UC-13 không hạ quyền QTV cuối',
         admin.goi(f"nguoidung/{nd['admin']}/vaitro", 'POST', {'giaTri': 'SINH_VIEN'}), 409)
    mong('UC-13 khóa sinh viên', admin.goi(f"nguoidung/{nd['svx']}/khoa", 'POST'), 200)
    mong('UC-13 phiên bị hủy', x.goi('cuatoi'), 401)
    kt('UC-13 game của người bị khóa vẫn còn', khach.goi(f'game/{moi_g}')[0] == 200)
    mong('UC-14 tên trùng', admin.goi('danhmuc/theloai', 'POST', {'giaTri': 'Đố vui'}), 409)
    mong('UC-14 không xóa danh mục còn game', admin.goi('danhmuc/theloai/1', 'DELETE'), 409)
    nk = admin.goi('nhatky')[1]
    kt('REQ-20 có nhật ký duyệt, giao, ẩn, khóa', len(nk) >= 5, len(nk))


def main():
    subprocess.run([sys.executable, str(GOC / 'database' / 'khoi_tao.py'), '--reset'], check=True)
    may_chu = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'main:app', '--app-dir', str(GOC / 'server'),
                                '--port', CONG, '--log-level', 'warning'])
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen(f'http://127.0.0.1:{CONG}/api/toi', timeout=2)
                break
            except OSError:
                time.sleep(0.5)
        chay()
    finally:
        may_chu.terminate()
        may_chu.wait()
    print(f'\n{sum(ket_qua)}/{len(ket_qua)} phép thử đạt')
    sys.exit(0 if all(ket_qua) else 1)


if __name__ == '__main__':
    main()

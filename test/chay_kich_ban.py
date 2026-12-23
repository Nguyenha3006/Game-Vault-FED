"""Chạy đúng các kịch bản trong báo cáo (chương 10), ghi dữ liệu trước/sau.

    python test/chay_kich_ban.py

Mỗi kịch bản tạo lại CSDL GameVault_Test (dữ liệu MÔ PHỎNG). Kết quả ghi ở test/ket_qua_kich_ban.json.
Mỗi dòng: hạng mục, trước khi thử, kết quả giả định (viết trước khi chạy), kết quả đo được.
"""
import io
import json
import subprocess
import sys
import time
import urllib.request
import zipfile
from datetime import datetime, timedelta

import kiem_thu as K          # đặt biến môi trường GameVault_Test trước khi nạp db

sys.path.insert(0, str(K.GOC / 'server'))
from db import CSDL  # noqa: E402

MB = 1024 * 1024
HAN = '2026-12-30'
KQ = []


def sql(cau, *ts):
    db = CSDL()
    try:
        if cau.lstrip().upper().startswith('SELECT'):
            return db.gia_tri(cau, *ts)
        db.lenh(cau, *ts)
        db.commit()
    finally:
        db.dong()


def dem(bang, dk='1=1', *ts):
    return sql(f'SELECT COUNT(*) FROM {bang} WHERE {dk}', *ts)


def zip_dung_co(n):
    """Tệp zip hợp lệ dài đúng n byte."""
    def tao(k):
        b = io.BytesIO()
        with zipfile.ZipFile(b, 'w', zipfile.ZIP_STORED) as z:
            z.writestr('a.bin', bytes(k))
        return b.getvalue()
    du = len(tao(0))
    kq = tao(n - du)
    assert len(kq) == n
    return kq


def loi(tl):
    ma, d = tl
    chu = d.get('loi') if isinstance(d, dict) else None
    return f'HTTP {ma}' + (f': "{chu}"' if chu else ' (chấp nhận)' if ma == 200 else '')


def ma_game(ten):
    return sql('SELECT maGame FROM Game WHERE tenGame=?', ten)


def ma_nd(email):
    return sql('SELECT maND FROM NguoiDung WHERE email=?', email + '@khcngd.test')


def trang_thai(g):
    return sql('SELECT trangThai FROM Game WHERE maGame=?', g)


def kich_ban(ma, ten, nguoi, du_lieu):
    def boc(ham):
        def chay():
            subprocess.run([sys.executable, str(K.GOC / 'database' / 'khoi_tao.py'), '--reset'], check=True,
                           capture_output=True)
            may = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'main:app', '--app-dir', str(K.GOC / 'server'),
                                    '--port', K.CONG, '--log-level', 'warning'])
            dong, nguong = [], []
            try:
                for _ in range(60):
                    try:
                        urllib.request.urlopen(f'http://127.0.0.1:{K.CONG}/api/toi', timeout=2)
                        break
                    except OSError:
                        time.sleep(0.5)
                ham(lambda *x: dong.append([str(i) for i in x]), lambda *x: nguong.append([str(i) for i in x]))
            finally:
                may.terminate()
                may.wait()
            KQ.append(dict(ma=ma, ten=ten, nguoi=nguoi, duLieu=du_lieu, dong=dong, nguong=nguong,
                           luc=datetime.now().strftime('%d/%m/%Y %H:%M')))
            print(json.dumps(KQ[-1], ensure_ascii=False, indent=1))
        return chay
    return boc


@kich_ban('TC-08A', 'UC-08: đăng game có tệp quá giới hạn', 'Tùng',
          'Sinh viên X nhập đủ tên, mô tả, thể loại, môn học cho game "Ghép chữ Vui học", chọn ghepchu.zip 250 MB.')
def tc_08(ghi, them):
    x = K.Nguoi('svx')
    tt = {'tenGame': 'Ghép chữ Vui học', 'moTa': 'Ghép chữ thành từ', 'maTL': 1, 'maMH': 1, 'guiDuyet': 'true'}
    truoc = dem('Game'), dem('PhienBan'), dem('ThongBao')
    tl = x.goi('cuatoi', 'FORM', tt, ('ghepchu.zip', zip_dung_co(250 * MB)))
    ghi('Phản hồi hệ thống', '-', 'Từ chối, báo vượt 200 MB', loi(tl))
    ghi('Số bản ghi PhienBan', truoc[1], truoc[1], dem('PhienBan'))
    ghi('Số thông báo', truoc[2], truoc[2], dem('ThongBao'))
    g = sql("SELECT COUNT(*) FROM Game WHERE tenGame=?", tt['tenGame'])
    ghi('Game "Ghép chữ Vui học"', 'chưa có', 'Chưa lưu game',
        'Chưa lưu game' if not g else trang_thai(ma_game(tt['tenGame'])))
    for nhan, co, mong in (('Đúng 200 MB', 200 * MB, 'Chấp nhận'), ('200 MB + 1 byte', 200 * MB + 1, 'Từ chối')):
        tl = x.goi('cuatoi', 'FORM', dict(tt, tenGame='Ngưỡng ' + nhan), ('n.zip', zip_dung_co(co)))
        them(nhan, mong, loi(tl))


@kich_ban('TC-09A', 'UC-09: cập nhật phiên bản game đã đăng', 'Tùng',
          'Sinh viên X chọn game "Phòng thí nghiệm mạch điện" (đã đăng, v1.0), tải bản 1.1 dung lượng 150 MB (.zip).')
def tc_09(ghi, them):
    x, s01 = K.Nguoi('svx'), K.Nguoi('s01')
    g = ma_game('Phòng thí nghiệm mạch điện')
    tb = dem('ThongBao')
    tl = x.goi(f'cuatoi/{g}/phienban', 'FORM', {'soPhienBan': '1.1'}, ('mach.zip', zip_dung_co(150 * MB)))
    ghi('Phản hồi hệ thống', '-', 'Chấp nhận', loi(tl))
    ghi('Trạng thái PhienBan 1.1', 'chưa có', 'ChoDuyet',
        sql("SELECT trangThai FROM PhienBan WHERE maGame=? AND soPhienBan='1.1'", g))
    ghi('Trạng thái PhienBan 1.0', 'DaDuyet', 'DaDuyet',
        sql("SELECT trangThai FROM PhienBan WHERE maGame=? AND soPhienBan='1.0'", g))
    ghi('Trạng thái game', 'DaDang', 'DaDang', trang_thai(g))
    ghi('Người dùng khác thấy phiên bản', '1.0', '1.0',
        ', '.join(p['soPhienBan'] for p in s01.goi(f'game/{g}')[1]['phienBan']))
    ghi('Số thông báo mới', 0, 'Có thông báo cho người duyệt', dem('ThongBao') - tb)
    them('Sinh viên S01 (không phải chủ game) tải bản mới lên', 'Từ chối',
         loi(s01.goi(f'cuatoi/{g}/phienban', 'FORM', {'soPhienBan': '9'}, ('g.zip', K.zip_bytes()))))


@kich_ban('TC-10A', 'UC-10: người duyệt tự duyệt game của mình', 'Quỳnh',
          'Giảng viên A bấm "Chấp nhận" với game "Thẻ bài an toàn mạng" do chính giảng viên A đăng, đang chờ duyệt.')
def tc_10(ghi, them):
    a, b = K.Nguoi('gva'), K.Nguoi('gvb')
    g = ma_game('Thẻ bài an toàn mạng')
    tb = dem('ThongBao')
    tl = a.goi(f'duyet/{g}', 'POST', {'dongY': True})
    ghi('Phản hồi hệ thống', '-', 'Từ chối: không được duyệt game của chính mình', loi(tl))
    ghi('Trạng thái game', 'ChoDuyet', 'ChoDuyet', trang_thai(g))
    ghi('maNguoiDuyet', 'trống', 'trống',
        sql('SELECT maNguoiDuyet FROM Game WHERE maGame=?', g) or 'trống')
    ghi('Số thông báo mới', 0, 0, dem('ThongBao') - tb)
    them('Giảng viên B từ chối, không ghi lý do', 'Từ chối thao tác',
         loi(b.goi(f'duyet/{g}', 'POST', {'dongY': False})))
    tl = b.goi(f'duyet/{g}', 'POST', {'dongY': True})
    them('Giảng viên B (khác người đăng) chấp nhận', 'Game thành DaDang', f'{loi(tl)}; game: {trang_thai(g)}')


@kich_ban('TC-12A', 'UC-12: xác nhận báo cáo vi phạm', 'Quỳnh',
          'Quản trị viên chọn báo cáo đang chờ của game "Game bị báo cáo" (đã đăng) và bấm "Xác nhận vi phạm".')
def tc_12(ghi, them):
    q = K.Nguoi('admin')
    g = ma_game('Game bị báo cáo')
    bc = sql('SELECT maBC FROM BaoCaoViPham WHERE maGame=?', g)
    dang, bao = ma_nd('s02'), ma_nd('s03')
    t1, t2 = dem('ThongBao', 'maND=?', dang), dem('ThongBao', 'maND=?', bao)
    tl = q.goi(f'baocao/{bc}', 'POST', {'dongY': True})
    ghi('Phản hồi hệ thống', '-', 'Chấp nhận', loi(tl))
    ghi('Trạng thái game', 'DaDang', 'DaAn', trang_thai(g))
    ghi('Trạng thái báo cáo', 'ChuaXuLy', 'DaXuLy', sql('SELECT trangThai FROM BaoCaoViPham WHERE maBC=?', bc))
    ghi('Người xử lý', 'trống', 'Quản trị viên T',
        sql('SELECT hoTen FROM NguoiDung n JOIN BaoCaoViPham b ON b.maNguoiXuLy=n.maND WHERE maBC=?', bc))
    ghi('Thông báo mới cho người đăng', 0, 1, dem('ThongBao', 'maND=?', dang) - t1)
    ghi('Thông báo mới cho người báo cáo', 0, 1, dem('ThongBao', 'maND=?', bao) - t2)
    them('Xử lý lại chính báo cáo đó', 'Từ chối', loi(q.goi(f'baocao/{bc}', 'POST', {'dongY': False})))


@kich_ban('TC-11A', 'UC-11: giao một game đã bị ẩn', 'Hà',
          'Giảng viên A phụ trách HP01 giao "Game bị báo cáo" (đã bị ẩn vì vi phạm), hạn 30/12/2026.')
def tc_11(ghi, them):
    a, q = K.Nguoi('gva'), K.Nguoi('admin')
    g = ma_game('Game bị báo cáo')
    bc = sql('SELECT maBC FROM BaoCaoViPham WHERE maGame=?', g)
    assert q.goi(f'baocao/{bc}', 'POST', {'dongY': True})[0] == 200
    n, tb = dem('GiaoGame'), dem('ThongBao')
    tl = a.goi('giaogame', 'POST', {'maGame': g, 'maHP': 'HP01', 'han': HAN})
    ghi('Phản hồi hệ thống', '-', 'Từ chối, báo game đã ẩn', loi(tl))
    ghi('Số bản ghi GiaoGame', n, n, dem('GiaoGame'))
    ghi('Số thông báo mới', 0, 0, dem('ThongBao') - tb)
    g2 = ma_game('Mê cung thuật toán')
    them('Cùng dữ liệu nhưng hạn đã qua (01/01/2026)', 'Từ chối',
         loi(a.goi('giaogame', 'POST', {'maGame': g2, 'maHP': 'HP01', 'han': '2026-01-01'})))
    tl = a.goi('giaogame', 'POST', {'maGame': g2, 'maHP': 'HP01', 'han': HAN})
    them('Giao game đang "Đã đăng", hạn 30/12/2026', 'Tạo 1 GiaoGame, báo 40 sinh viên',
         f'{loi(tl)}; GiaoGame +{dem("GiaoGame") - n}; thông báo +{dem("ThongBao") - tb}')


@kich_ban('TC-15A', 'UC-15: xem tiến độ học phần', 'Hà',
          'HP01 có 40 sinh viên, đã giao "Đua xe phân số"; 28 sinh viên đã tải, 5 người trong đó tải 2 lần.')
def tc_15(ghi, them):
    a, b = K.Nguoi('gva'), K.Nguoi('gvb')
    g = ma_game('Đua xe phân số')
    luot = sql('SELECT COUNT(*) FROM LuotTai l JOIN PhienBan p ON p.maPB=l.maPB WHERE p.maGame=?', g)
    d = next(x for x in a.goi('hocphan/HP01/tiendo')[1] if x['maGame'] == g)
    ghi('Số LuotTai của game', luot, 33, luot)
    ghi('Số sinh viên đã tải', '-', 28, d['soDaTai'])
    ghi('Tổng sinh viên học phần', '-', 40, d['tongSV'])
    ghi('Tỉ lệ hiển thị', '-', '70%', f"{d['tiLe']}%")
    ghi('Danh sách chưa tải', '-', '12 sinh viên', f"{len(d['chuaTai'])} sinh viên")
    them('Giảng viên B (không phụ trách HP01) xem tiến độ', 'Từ chối', loi(b.goi('hocphan/HP01/tiendo')))


def chuan_bi_luot(phut):
    g = ma_game('Phòng thí nghiệm mạch điện')
    pb = sql('SELECT maPB FROM PhienBan WHERE maGame=?', g)
    sql('INSERT INTO LuotTai (maND, maPB, thoiGian) VALUES (?,?,?)', ma_nd('s40'), pb,
        datetime.now() - timedelta(minutes=phut))
    sql('UPDATE Game SET luotTai=11 WHERE maGame=?', g)
    return g, pb


@kich_ban('TC-05A', 'UC-05: tải lại sau 3 phút', 'Luân',
          'Sinh viên S40 đã tải "Phòng thí nghiệm mạch điện" v1.0 cách đây 3 phút (luotTai = 11), nay tải lại.')
def tc_05(ghi, them):
    s = K.Nguoi('s40')
    g, pb = chuan_bi_luot(3)
    n = dem('LuotTai', 'maPB=?', pb)
    tl = s.goi(f'game/{g}/tai')
    ghi('Phản hồi hệ thống', '-', 'Vẫn trả tệp',
        f'HTTP {tl[0]}, nhận tệp {len(tl[1])} byte' if isinstance(tl[1], bytes) else loi(tl))
    ghi('Số LuotTai của phiên bản', n, n, dem('LuotTai', 'maPB=?', pb))
    ghi('luotTai của game', 11, 11, sql('SELECT luotTai FROM Game WHERE maGame=?', g))
    for phut, mong in ((4.9, 11), (5.1, 12)):
        sql('DELETE FROM LuotTai WHERE maND=?', ma_nd('s40'))
        chuan_bi_luot(phut)
        s.goi(f'game/{g}/tai')
        them(f'Lượt trước cách {str(phut).replace(".", ",")} phút', f'luotTai = {mong}',
             f"luotTai = {sql('SELECT luotTai FROM Game WHERE maGame=?', g)}")


@kich_ban('TC-06A', 'UC-06: sửa đánh giá từ 4 sao xuống 2 sao', 'Cường',
          'Game "Đua xe phân số" có hai đánh giá: A = 5 sao, B = 4 sao (trung bình 4,5). B đổi thành 2 sao.')
def tc_06(ghi, them):
    b, c = K.Nguoi('s02'), K.Nguoi('s40')
    g = ma_game('Đua xe phân số')
    sql('UPDATE DanhGia SET soSao=5 WHERE maND=? AND maGame=?', ma_nd('s01'), g)
    sql('UPDATE DanhGia SET soSao=4 WHERE maND=? AND maGame=?', ma_nd('s02'), g)
    sql('UPDATE Game SET diemTB=4.5 WHERE maGame=?', g)
    tl = b.goi(f'game/{g}/danhgia', 'POST', {'soSao': 2})
    ghi('Phản hồi hệ thống', '-', 'Chấp nhận', loi(tl))
    ghi('Số bản ghi DanhGia của game', 2, 2, dem('DanhGia', 'maGame=?', g))
    ghi('Số sao của B', 4, 2, sql('SELECT soSao FROM DanhGia WHERE maND=? AND maGame=?', ma_nd('s02'), g))
    ghi('Điểm trung bình', '4,5', '3,5',
        str(sql('SELECT diemTB FROM Game WHERE maGame=?', g)).replace('.', ','))
    them('Sinh viên chưa tải game gửi đánh giá', 'Từ chối', loi(c.goi(f'game/{g}/danhgia', 'POST', {'soSao': 5})))
    them('B gửi bình luận chứa từ cấm kèm 1 sao', 'Từ chối, giữ đánh giá cũ',
         loi(b.goi(f'game/{g}/danhgia', 'POST', {'soSao': 1, 'noiDung': 'vcl'}))
         + f"; số sao của B: {sql('SELECT soSao FROM DanhGia WHERE maND=? AND maGame=?', ma_nd('s02'), g)}")


@kich_ban('TC-13A', 'UC-13: khóa Quản trị viên hoạt động cuối cùng', 'Minh',
          'Chỉ còn một Quản trị viên hoạt động là T (tài khoản U đã khóa). T tự bấm "Khóa" tài khoản của mình.')
def tc_13(ghi, them):
    t = K.Nguoi('admin')
    ma = ma_nd('admin')
    nk = dem('NhatKy')
    tl = t.goi(f'nguoidung/{ma}/khoa', 'POST')
    ghi('Phản hồi hệ thống', '-', 'Từ chối: cần ít nhất một Quản trị viên', loi(tl))
    ghi('Trạng thái tài khoản T', 'HoatDong', 'HoatDong',
        sql('SELECT trangThai FROM NguoiDung WHERE maND=?', ma))
    ghi('Phiên đăng nhập của T', 'còn', 'còn', 'còn' if t.goi('nguoidung')[0] == 200 else 'đã hủy')
    ghi('Số dòng nhật ký mới', 0, 0, dem('NhatKy') - nk)
    them('T hạ quyền chính mình xuống Sinh viên', 'Từ chối',
         loi(t.goi(f'nguoidung/{ma}/vaitro', 'POST', {'giaTri': 'SINH_VIEN'})))
    them('T khóa một sinh viên', 'Chấp nhận', loi(t.goi(f"nguoidung/{ma_nd('svx')}/khoa", 'POST')))


if __name__ == '__main__':
    for ham in (tc_08, tc_09, tc_10, tc_12, tc_11, tc_15, tc_05, tc_06, tc_13):
        ham()
    (K.GOC / 'test' / 'ket_qua_kich_ban.json').write_text(json.dumps(KQ, ensure_ascii=False, indent=1),
                                                           encoding='utf-8')

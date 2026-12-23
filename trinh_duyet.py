"""Chạy mã tầng ứng dụng NGAY TRONG TRÌNH DUYỆT (Pyodide) cho bản demo trên GitHub Pages.

Giữ nguyên main.py, control/, entity.py, repository.py. Chỉ thay phần không chạy được trong trình duyệt:
máy chủ FastAPI -> bộ định tuyến nhỏ ở đây; SQL Server -> SQLite.
"""
import hashlib
import inspect
import io
import json
import os
import re
import sqlite3
import sys
import types
from datetime import date, datetime
from pathlib import Path
from urllib.parse import parse_qsl, quote, unquote

GOC = Path(__file__).resolve().parent
DU_LIEU = Path(os.environ.get('GAMEVAULT_DU_LIEU', '/data'))
os.environ['GAMEVAULT_KHO'] = str(DU_LIEU / 'kho_tep')
os.environ['GAMEVAULT_HOPTHU'] = str(DU_LIEU / 'hop_thu')
sys.path.insert(0, str(GOC / 'server'))


def _modun(ten, **noi_dung):
    m = types.ModuleType(ten)
    m.__dict__.update(noi_dung)
    sys.modules[ten] = m
    return m


# ---------- mật khẩu: Pyodide không có scrypt/pbkdf2; băm SHA-256 lặp, CHỈ dùng cho demo
def _scrypt(mat_khau, salt, n=0, r=0, p=0):
    ma = salt
    for _ in range(2000):
        ma = hashlib.sha256(ma + mat_khau).digest()
    return ma


hashlib.scrypt = _scrypt


# ---------- tầng dữ liệu: SQLite thay SQL Server
sqlite3.register_adapter(datetime, lambda d: d.isoformat(' '))
sqlite3.register_adapter(date, lambda d: d.isoformat())
sqlite3.register_converter('DATETIME2', lambda b: datetime.fromisoformat(b.decode()))
sqlite3.register_converter('DATE', lambda b: date.fromisoformat(b.decode()))
sqlite3.register_converter('BIT', lambda b: bool(int(b)))


def _like(mau, gia_tri):
    """Tìm chuỗi con, không phân biệt hoa thường tiếng Việt. repository.py luôn dùng mẫu %từ khóa%."""
    tu = mau[1:-1].replace('[%]', '%').replace('[_]', '_').replace('[[]', '[')
    return tu.casefold() in (gia_tri or '').casefold()


def dich_sql(sql):
    sql = re.sub(r' WITH \((?:UPDLOCK|HOLDLOCK)[^)]*\)', '', sql).replace('ISNULL(', 'IFNULL(')
    sql = sql.replace('OFFSET ? ROWS FETCH NEXT ? ROWS ONLY', 'LIMIT ?, ?')
    top = re.search(r'SELECT TOP (\d+) ', sql)
    if top:
        sql = sql.replace(top.group(0), 'SELECT ', 1) + f' LIMIT {top.group(1)}'
    return sql


class CSDL:
    def __init__(self):
        self.kn = sqlite3.connect(DU_LIEU / 'gamevault_v4.db', detect_types=sqlite3.PARSE_DECLTYPES)
        self.kn.execute('PRAGMA foreign_keys=ON')
        self.kn.create_function('like', 2, _like)

    def _chay(self, sql, tham_so):
        return self.kn.execute(dich_sql(sql), tham_so)

    def nhieu(self, sql, *tham_so):
        c = self._chay(sql, tham_so)
        cot = [d[0] for d in c.description]
        return [dict(zip(cot, dong)) for dong in c.fetchall()]

    def mot(self, sql, *tham_so):
        ds = self.nhieu(sql, *tham_so)
        return ds[0] if ds else None

    def gia_tri(self, sql, *tham_so):
        return self._chay(sql, tham_so).fetchone()[0]

    def lenh(self, sql, *tham_so):
        return self._chay(sql, tham_so).rowcount

    def them(self, bang, **cot):
        hoi = ', '.join('?' * len(cot))
        return self._chay(f'INSERT INTO {bang} ({", ".join(cot)}) VALUES ({hoi})', tuple(cot.values())).lastrowid

    def commit(self):
        self.kn.commit()

    def rollback(self):
        self.kn.rollback()

    def dong(self):
        self.kn.close()


_modun('db', CSDL=CSDL, chuoi_ket_noi=lambda csdl: '')
_modun('pyodbc', IntegrityError=sqlite3.IntegrityError)


# ---------- phần thay cho FastAPI / pydantic
class BaseModel:
    def __init__(self, du_lieu):
        for ten, kieu in type(self).__annotations__.items():
            if ten in du_lieu:
                setattr(self, ten, kieu(du_lieu[ten]))
            elif not hasattr(type(self), ten):
                raise ValueError(ten)


class Depends:
    def __init__(self, ham):
        self.ham = ham


class Form:
    def __init__(self, mac_dinh=None):
        self.mac_dinh = mac_dinh


File = Form


class UploadFile:
    def __init__(self, ten, noi_dung):
        self.filename, self.file = ten, io.BytesIO(noi_dung)


class Request:
    def __init__(self, cookies):
        self.cookies = cookies


class Response:
    def __init__(self, cookies):
        self.cookies = cookies

    def set_cookie(self, ten, gia_tri, **_):
        self.cookies[ten] = gia_tri

    def delete_cookie(self, ten):
        self.cookies.pop(ten, None)


class JSONResponse:
    def __init__(self, noi_dung, status_code=200):
        self.noi_dung, self.status_code = noi_dung, status_code


class FileResponse:
    def __init__(self, duong_dan, filename, media_type):
        self.duong_dan, self.filename, self.media_type = duong_dan, filename, media_type


class FastAPI:
    def __init__(self, **_):
        self.duong, self.loi = [], {}

    def _them(self, cach, mau):
        bieu_thuc = re.sub(r'\{(\w+):path\}', r'(?P<\1>.*)', mau)
        bieu_thuc = re.sub(r'\{(\w+)\}', r'(?P<\1>[^/]+)', bieu_thuc)

        def ghi(ham):
            self.duong.append((cach, re.compile(bieu_thuc + '$'), ham))
            return ham
        return ghi

    def get(self, mau):
        return self._them('GET', mau)

    def post(self, mau):
        return self._them('POST', mau)

    def put(self, mau):
        return self._them('PUT', mau)

    def delete(self, mau):
        return self._them('DELETE', mau)

    def middleware(self, _):
        return lambda ham: ham

    def exception_handler(self, lop):
        def ghi(ham):
            self.loi[lop] = ham
            return ham
        return ghi

    def mount(self, *a, **k):
        pass


_modun('pydantic', BaseModel=BaseModel)
_modun('fastapi', FastAPI=FastAPI, Depends=Depends, Form=Form, File=File, UploadFile=UploadFile,
       Request=Request, Response=Response)
_modun('fastapi.responses', JSONResponse=JSONResponse, FileResponse=FileResponse)
_modun('fastapi.staticfiles', StaticFiles=lambda **_: None)

import main  # noqa: E402
import cau_hinh  # noqa: E402
import khoi_tao  # noqa: E402
import du_lieu_mo_rong  # noqa: E402
from repository import KhoDuLieu  # noqa: E402

COOKIE = {}


def khoi_dong(dia_chi):
    """Tạo CSDL và dữ liệu mô phỏng ở lần mở đầu tiên."""
    cau_hinh.DIA_CHI = dia_chi
    DU_LIEU.mkdir(parents=True, exist_ok=True)
    phien = DU_LIEU / 'phien.json'
    if phien.exists():
        COOKIE.update(json.loads(phien.read_text()))
    if (DU_LIEU / 'gamevault_v4.db').exists():
        return
    luoc_do = (GOC / 'database' / 'schema.sql').read_text(encoding='utf-8')
    luoc_do = luoc_do.replace('INT IDENTITY PRIMARY KEY', 'INTEGER PRIMARY KEY AUTOINCREMENT')
    db = CSDL()
    try:
        db.kn.executescript(luoc_do.replace(' INCLUDE (tenGame)', ''))
        khoi_tao.nap_du_lieu(KhoDuLieu(db))
        du_lieu_mo_rong.them_du_lieu(KhoDuLieu(db))
        db.commit()
    except Exception:
        db.dong()
        (DU_LIEU / 'gamevault_v4.db').unlink()
        raise
    db.dong()


def _doi_so(ham, yc, da_co):
    ds = {}
    for ten, p in inspect.signature(ham).parameters.items():
        md, kieu = p.default, p.annotation
        if isinstance(md, Depends):
            if md.ham not in da_co:
                gia_tri = md.ham(**_doi_so(md.ham, yc, da_co))
                if inspect.isgenerator(gia_tri):
                    yc['dang_mo'].append(gia_tri)
                    gia_tri = next(gia_tri)
                da_co[md.ham] = gia_tri
            ds[ten] = da_co[md.ham]
        elif kieu is Request:
            ds[ten] = Request(COOKIE)
        elif kieu is Response:
            ds[ten] = Response(COOKIE)
        elif inspect.isclass(kieu) and issubclass(kieu, BaseModel):
            ds[ten] = kieu(yc['json'])
        elif kieu is dict:
            ds[ten] = yc['json']
        elif isinstance(md, Form):
            gia_tri = yc['form'].get(ten, md.mac_dinh)
            if kieu is bool:
                gia_tri = str(gia_tri).lower() in ('true', '1', 'on')
            ds[ten] = gia_tri
        else:
            gia_tri = yc['duong'].get(ten, yc['truy_van'].get(ten))
            ds[ten] = md if gia_tri is None else kieu(gia_tri)
    return ds


def _chuyen(x):
    if isinstance(x, (date, datetime)):
        return x.isoformat()
    raise TypeError(type(x))


def goi(cach, duong_dan, than_json=None, form=None):
    """Xử lý một yêu cầu /api/... Trả về (mã HTTP, tiêu đề, nội dung bytes)."""
    duong_dan, _, truy_van = duong_dan.partition('?')
    yc = {'json': json.loads(than_json) if than_json else {}, 'form': form or {},
          'truy_van': dict(parse_qsl(truy_van)), 'dang_mo': []}
    try:
        try:
            for c, mau, ham in main.app.duong:
                khop = mau.match(duong_dan)
                if c == cach and khop:
                    break
            else:
                raise main.LoiNghiepVu('Không có API này', 404)
            yc['duong'] = {k: unquote(v) for k, v in khop.groupdict().items()}
            kq = ham(**_doi_so(ham, yc, {}))
        except Exception as e:
            for g in reversed(yc['dang_mo']):
                try:
                    g.throw(e)
                except BaseException:
                    pass
            yc['dang_mo'] = []
            raise
        if isinstance(kq, FileResponse):
            tieu_de = {'Content-Type': kq.media_type,
                       'Content-Disposition': f"attachment; filename*=utf-8''{quote(kq.filename)}"}
            ket_qua = (200, tieu_de, Path(kq.duong_dan).read_bytes())
        else:
            ma = 200
            if isinstance(kq, JSONResponse):
                ma, kq = kq.status_code, kq.noi_dung
            ket_qua = (ma, {'Content-Type': 'application/json'},
                       json.dumps(kq, default=_chuyen, ensure_ascii=False).encode())
        for g in reversed(yc['dang_mo']):
            next(g, None)
        return ket_qua
    except Exception as e:
        xu_ly = next((h for lop, h in main.app.loi.items() if isinstance(e, lop)), None)
        if xu_ly:
            r = xu_ly(None, e)
            ma, noi_dung = r.status_code, r.noi_dung
        elif isinstance(e, (ValueError, TypeError, KeyError)):
            ma, noi_dung = 422, {'loi': 'Dữ liệu gửi lên không hợp lệ'}
        else:
            import traceback
            traceback.print_exc()
            ma, noi_dung = 500, {'loi': 'Hệ thống gặp lỗi'}
        return ma, {'Content-Type': 'application/json'}, json.dumps(noi_dung, ensure_ascii=False).encode()
    finally:
        (DU_LIEU / 'phien.json').write_text(json.dumps(COOKIE))


def thu_moi_nhat():
    """Email giả lập mới nhất, để người dùng demo bấm được liên kết xác thực."""
    ds = sorted((DU_LIEU / 'hop_thu').glob('*.txt'))
    return ds[-1].read_text(encoding='utf-8') if ds else ''

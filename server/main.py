"""MÁY CHỦ WEB (tầng ứng dụng): API cho các màn hình, xác thực phiên, phân quyền."""
from typing import Optional

import pyodbc
from fastapi import Depends, FastAPI, File, Form, Request, Response, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import cau_hinh
from control.dang_tai import CAC_TRUONG, DangGameController, DuyetGameController, QuanLyGameController
from control.hoc_phan import GiaoGameController, ThongKeController
from control.kho_game import (DanhGiaController, TaiGameController, TimKiemController, XemGameController,
                              YeuThichController)
from control.quan_tri import DanhMucController, XuLyBaoCaoController
from control.tai_khoan import DangKyController, DangNhapController, NguoiDungController
from db import CSDL
from entity import NguoiDung
from repository import KhoDuLieu
from tien_ich import LoiNghiepVu

app = FastAPI(title='GameVault-KHCNGD')


@app.middleware('http')
async def bao_ve(request: Request, goi_tiep):
    # Chống CSRF: yêu cầu thay đổi dữ liệu phải do mã của trang gửi (tiêu đề riêng)
    if request.method not in ('GET', 'HEAD') and request.headers.get('x-gamevault') != '1':
        return JSONResponse({'loi': 'Yêu cầu không hợp lệ'}, status_code=403)
    tra_loi = await goi_tiep(request)
    tra_loi.headers['X-Content-Type-Options'] = 'nosniff'
    tra_loi.headers['Content-Security-Policy'] = ("default-src 'self'; font-src https://fonts.gstatic.com; "
                                                   "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com")
    return tra_loi


@app.exception_handler(LoiNghiepVu)
def loi_nghiep_vu(request, e):
    return JSONResponse({'loi': e.thong_bao, 'truong': e.truong}, status_code=e.ma)


@app.exception_handler(pyodbc.IntegrityError)
def loi_rang_buoc(request, e):
    return JSONResponse({'loi': 'Dữ liệu bị trùng hoặc vi phạm ràng buộc'}, status_code=409)


def kho():
    """Một giao dịch cho mỗi yêu cầu: thành công thì commit, lỗi thì rollback."""
    db = CSDL()
    try:
        yield KhoDuLieu(db)
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.dong()


def giao_dich(k):
    """Commit trước khi gửi phản hồi, để trình duyệt đọc ngay được dữ liệu mới."""
    k.db.commit()


def nguoi_dung(request: Request, k: KhoDuLieu = Depends(kho)) -> Optional[NguoiDung]:
    ma = request.cookies.get('phien')
    d = k.nguoi_dung_cua_phien(ma) if ma else None
    return NguoiDung(k, d) if d else None


def yeu_cau(*vai_tro):
    def kiem_tra(nd=Depends(nguoi_dung)):
        if not nd:
            raise LoiNghiepVu('Bạn cần đăng nhập', 401)
        if vai_tro and nd.vaiTro not in vai_tro:
            raise LoiNghiepVu('Bạn không có quyền thực hiện chức năng này', 403)
        return nd
    return kiem_tra


da_dang_nhap = yeu_cau()
sv_gv = yeu_cau('SINH_VIEN', 'GIANG_VIEN')
nguoi_duyet = yeu_cau('GIANG_VIEN', 'QUAN_TRI')
giang_vien = yeu_cau('GIANG_VIEN')
quan_tri = yeu_cau('QUAN_TRI')


def xong(k, du_lieu=None):
    giao_dich(k)
    return du_lieu if du_lieu is not None else {'ok': True}


class DangKy(BaseModel):
    hoTen: str
    email: str
    matKhau: str


class DangNhap(BaseModel):
    email: str
    matKhau: str


class VanBan(BaseModel):
    giaTri: str = ''


class DanhGiaMoi(BaseModel):
    soSao: int
    noiDung: str = ''


class QuyetDinh(BaseModel):
    dongY: bool
    lyDo: str = ''


class Giao(BaseModel):
    maGame: int
    maHP: str
    han: str


# ---------- UC-01, UC-02
@app.post('/api/dangky')
def dang_ky(b: DangKy, k=Depends(kho)):
    DangKyController(k).dangKy(b.hoTen, b.email, b.matKhau)
    return xong(k)


@app.post('/api/dangky/guilai')
def gui_lai(b: VanBan, k=Depends(kho)):
    DangKyController(k).guiLai(b.giaTri)
    return xong(k)


@app.post('/api/xacthuc/{ma}')
def xac_thuc(ma: str, k=Depends(kho)):
    DangKyController(k).xacThuc(ma)
    return xong(k)


@app.post('/api/dangnhap')
def dang_nhap(b: DangNhap, response: Response, k=Depends(kho)):
    phien = DangNhapController(k).dangNhap(b.email, b.matKhau)
    response.set_cookie('phien', phien, httponly=True, samesite='strict', max_age=cau_hinh.GIO_PHIEN * 3600)
    return xong(k)


@app.post('/api/dangxuat')
def dang_xuat(request: Request, response: Response, k=Depends(kho)):
    DangNhapController(k).dangXuat(request.cookies.get('phien', ''))
    response.delete_cookie('phien')
    return xong(k)


@app.get('/api/toi')
def toi(nd=Depends(nguoi_dung), k=Depends(kho)):
    if not nd:
        return {'nguoiDung': None}
    chua_doc = sum(1 for t in k.thong_bao(nd.maND) if not t['daDoc'])
    return {'nguoiDung': {x: nd.d[x] for x in ('maND', 'hoTen', 'email', 'vaiTro')}, 'chuaDoc': chua_doc}


@app.get('/api/thongbao')
def thong_bao(nd=Depends(da_dang_nhap), k=Depends(kho)):
    ds = k.thong_bao(nd.maND)
    k.danh_dau_da_doc(nd.maND)
    return xong(k, ds)


# ---------- UC-03, UC-04, UC-05, UC-06, UC-07
@app.get('/api/boloc')
def bo_loc(k=Depends(kho)):
    return TimKiemController(k).layBoLoc()


@app.get('/api/game')
def tim_game(tuKhoa: str = '', maTL: int = 0, maMH: int = 0, doTuoi: str = '', diem: float = 0, trang: int = 1,
             k=Depends(kho)):
    return TimKiemController(k).timKiem(tuKhoa, maTL, maMH, doTuoi, diem, trang)


@app.get('/api/game/{ma}')
def chi_tiet(ma: int, nd=Depends(nguoi_dung), k=Depends(kho)):
    return XemGameController(k).xemChiTiet(nd, ma)


@app.post('/api/game/{ma}/baocao')
def bao_cao(ma: int, b: VanBan, nd=Depends(da_dang_nhap), k=Depends(kho)):
    XemGameController(k).baoCao(nd, ma, b.giaTri)
    return xong(k)


@app.get('/api/game/{ma}/tai')
def tai_game(ma: int, phienBan: int = 0, nd=Depends(sv_gv), k=Depends(kho)):
    duong_dan, ten = TaiGameController(k).taiGame(nd, ma, phienBan)
    giao_dich(k)
    return FileResponse(duong_dan, filename=ten, media_type='application/octet-stream')


@app.post('/api/game/{ma}/danhgia')
def danh_gia(ma: int, b: DanhGiaMoi, nd=Depends(sv_gv), k=Depends(kho)):
    return xong(k, DanhGiaController(k).guiDanhGia(nd, ma, b.soSao, b.noiDung))


@app.post('/api/game/{ma}/yeuthich')
def yeu_thich(ma: int, nd=Depends(sv_gv), k=Depends(kho)):
    return xong(k, YeuThichController(k).doiYeuThich(nd, ma))


@app.get('/api/yeuthich')
def ds_yeu_thich(nd=Depends(sv_gv), k=Depends(kho)):
    return YeuThichController(k).danhSach(nd)


# ---------- UC-08, UC-09
def _tep(tep: Optional[UploadFile]):
    return (tep.file, tep.filename) if tep and tep.filename else None


@app.post('/api/cuatoi')
def dang_game(tenGame: str = Form(''), moTa: str = Form(''), mucTieuHocTap: str = Form(''),
              huongDan: str = Form(''), doTuoi: str = Form(''), maTL: str = Form(''), maMH: str = Form(''),
              soPhienBan: str = Form('1.0'), guiDuyet: bool = Form(False),
              tep: Optional[UploadFile] = File(None), nd=Depends(sv_gv), k=Depends(kho)):
    tt = dict(zip(CAC_TRUONG, (tenGame, moTa, mucTieuHocTap, huongDan, doTuoi, maTL, maMH)))
    return xong(k, DangGameController(k).dangGame(nd, tt, _tep(tep), soPhienBan.strip()[:20], guiDuyet))


@app.get('/api/cuatoi')
def game_cua_toi(nd=Depends(sv_gv), k=Depends(kho)):
    return QuanLyGameController(k).layGame(nd)


@app.put('/api/cuatoi/{ma}')
def sua_game(ma: int, b: dict, nd=Depends(sv_gv), k=Depends(kho)):
    QuanLyGameController(k).suaThongTin(nd, ma, b)
    return xong(k)


@app.post('/api/cuatoi/{ma}/phienban')
def phien_ban_moi(ma: int, soPhienBan: str = Form(''), ghiChu: str = Form(''),
                  tep: Optional[UploadFile] = File(None), nd=Depends(sv_gv), k=Depends(kho)):
    QuanLyGameController(k).capNhatPhienBan(nd, ma, _tep(tep), soPhienBan, ghiChu)
    return xong(k)


@app.post('/api/cuatoi/{ma}/guiduyet')
def gui_duyet(ma: int, nd=Depends(sv_gv), k=Depends(kho)):
    QuanLyGameController(k).guiDuyet(nd, ma)
    return xong(k)


@app.delete('/api/cuatoi/{ma}')
def xoa_game(ma: int, nd=Depends(sv_gv), k=Depends(kho)):
    QuanLyGameController(k).xoaGame(nd, ma)
    return xong(k)


# ---------- UC-10
@app.get('/api/duyet')
def cho_duyet(nd=Depends(nguoi_duyet), k=Depends(kho)):
    return DuyetGameController(k).layDanhSachChoDuyet()


@app.get('/api/duyet/{ma}/tep')
def tai_thu(ma: int, nd=Depends(nguoi_duyet), k=Depends(kho)):
    duong_dan, ten = DuyetGameController(k).taiThu(nd, ma)
    return FileResponse(duong_dan, filename=ten, media_type='application/octet-stream')


@app.post('/api/duyet/{ma}')
def duyet(ma: int, b: QuyetDinh, nd=Depends(nguoi_duyet), k=Depends(kho)):
    DuyetGameController(k).duyet(nd, ma, b.dongY, b.lyDo)
    return xong(k)


# ---------- UC-11, UC-15
@app.get('/api/hocphan')
def hoc_phan(nd=Depends(giang_vien), k=Depends(kho)):
    return GiaoGameController(k).layHocPhan(nd)


@app.post('/api/giaogame')
def giao_game(b: Giao, nd=Depends(giang_vien), k=Depends(kho)):
    return xong(k, GiaoGameController(k).giao(nd, b.maGame, b.maHP, b.han))


@app.delete('/api/giaogame/{ma}')
def huy_giao(ma: int, nd=Depends(giang_vien), k=Depends(kho)):
    GiaoGameController(k).huy(nd, ma)
    return xong(k)


@app.get('/api/hocphan/{ma}/tiendo')
def tien_do(ma: str, nd=Depends(giang_vien), k=Depends(kho)):
    return ThongKeController(k).xemTienDo(nd, ma)


@app.get('/api/thongke')
def thong_ke(nd=Depends(quan_tri), k=Depends(kho)):
    return ThongKeController(k).heThong()


# ---------- UC-12, UC-13, UC-14, nhật ký
@app.get('/api/baocao')
def ds_bao_cao(nd=Depends(quan_tri), k=Depends(kho)):
    return XuLyBaoCaoController(k).layBaoCaoChoXuLy()


@app.post('/api/baocao/{ma}')
def xu_ly(ma: int, b: QuyetDinh, nd=Depends(quan_tri), k=Depends(kho)):
    XuLyBaoCaoController(k).xuLy(nd, ma, b.dongY)
    return xong(k)


@app.get('/api/nguoidung')
def ds_nguoi_dung(nd=Depends(quan_tri), k=Depends(kho)):
    return NguoiDungController(k).layDanhSach()


@app.post('/api/nguoidung/{ma}/khoa')
def khoa(ma: int, nd=Depends(quan_tri), k=Depends(kho)):
    NguoiDungController(k).khoa(nd, ma)
    return xong(k)


@app.post('/api/nguoidung/{ma}/mokhoa')
def mo_khoa(ma: int, nd=Depends(quan_tri), k=Depends(kho)):
    NguoiDungController(k).moKhoa(nd, ma)
    return xong(k)


@app.post('/api/nguoidung/{ma}/vaitro')
def doi_vai_tro(ma: int, b: VanBan, nd=Depends(quan_tri), k=Depends(kho)):
    NguoiDungController(k).doiVaiTro(nd, ma, b.giaTri)
    return xong(k)


@app.post('/api/danhmuc/{loai}')
def them_dm(loai: str, b: VanBan, nd=Depends(quan_tri), k=Depends(kho)):
    DanhMucController(k).luu(loai, None, b.giaTri)
    return xong(k)


@app.put('/api/danhmuc/{loai}/{ma}')
def sua_dm(loai: str, ma: int, b: VanBan, nd=Depends(quan_tri), k=Depends(kho)):
    DanhMucController(k).luu(loai, ma, b.giaTri)
    return xong(k)


@app.delete('/api/danhmuc/{loai}/{ma}')
def xoa_dm(loai: str, ma: int, nd=Depends(quan_tri), k=Depends(kho)):
    DanhMucController(k).xoa(loai, ma)
    return xong(k)


@app.get('/api/nhatky')
def nhat_ky(nd=Depends(quan_tri), k=Depends(kho)):
    return k.nhat_ky()


@app.get('/api/{duong_dan:path}')
def khong_co(duong_dan: str):
    return JSONResponse({'loi': 'Không có API này'}, status_code=404)


app.mount('/', StaticFiles(directory=cau_hinh.GOC / 'client', html=True), name='client')

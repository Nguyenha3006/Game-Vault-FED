-- TẦNG DỮ LIỆU: lược đồ SQL Server, ánh xạ từ CD-01a..d (báo cáo v02, chương 5).
-- Kế thừa NguoiDung -> SinhVien / GiangVien / QuanTriVien: một bảng, phân biệt bằng vaiTro.
CREATE TABLE NguoiDung (
    maND INT IDENTITY PRIMARY KEY,
    hoTen NVARCHAR(100) NOT NULL,
    email NVARCHAR(200) NOT NULL UNIQUE,
    matKhauHash NVARCHAR(300) NOT NULL,
    vaiTro VARCHAR(20) NOT NULL CHECK (vaiTro IN ('SINH_VIEN','GIANG_VIEN','QUAN_TRI')),
    trangThai VARCHAR(20) NOT NULL CHECK (trangThai IN ('ChoXacThuc','HoatDong','TamKhoa','BiKhoa')),
    soLanSai INT NOT NULL DEFAULT 0,
    khoaDen DATETIME2 NULL,
    mssv VARCHAR(20) NULL, lop NVARCHAR(50) NULL,
    maGV VARCHAR(20) NULL, boMon NVARCHAR(100) NULL,
    capQuyen INT NULL
);
CREATE TABLE XacThucEmail (
    ma VARCHAR(64) PRIMARY KEY,
    maND INT NOT NULL REFERENCES NguoiDung(maND),
    hetHan DATETIME2 NOT NULL
);
CREATE TABLE PhienDangNhap (
    maPhien VARCHAR(64) PRIMARY KEY,
    maND INT NOT NULL REFERENCES NguoiDung(maND),
    taoLuc DATETIME2 NOT NULL, hetHan DATETIME2 NOT NULL
);
CREATE TABLE ThongBao (
    maTB INT IDENTITY PRIMARY KEY,
    maND INT NOT NULL REFERENCES NguoiDung(maND),
    noiDung NVARCHAR(500) NOT NULL,
    daDoc BIT NOT NULL DEFAULT 0,
    thoiGian DATETIME2 NOT NULL
);
CREATE TABLE NhatKy (
    maNK INT IDENTITY PRIMARY KEY,
    maND INT NOT NULL REFERENCES NguoiDung(maND),
    hanhDong NVARCHAR(300) NOT NULL,
    thoiGian DATETIME2 NOT NULL
);
CREATE TABLE LopHocPhan (
    maHP VARCHAR(20) PRIMARY KEY,
    tenHP NVARCHAR(150) NOT NULL,
    hocKy VARCHAR(10) NOT NULL,
    maGV INT NOT NULL REFERENCES NguoiDung(maND)
);
CREATE TABLE SinhVien_HocPhan (
    maHP VARCHAR(20) NOT NULL REFERENCES LopHocPhan(maHP),
    maND INT NOT NULL REFERENCES NguoiDung(maND),
    PRIMARY KEY (maHP, maND)
);
CREATE TABLE TheLoai (
    maTL INT IDENTITY PRIMARY KEY,
    tenTL NVARCHAR(100) NOT NULL UNIQUE,
    moTa NVARCHAR(300) NULL
);
CREATE TABLE MonHoc (
    maMH INT IDENTITY PRIMARY KEY,
    tenMH NVARCHAR(100) NOT NULL UNIQUE
);
CREATE TABLE Game (
    maGame INT IDENTITY PRIMARY KEY,
    tenGame NVARCHAR(150) NOT NULL,
    moTa NVARCHAR(2000) NULL,
    mucTieuHocTap NVARCHAR(1000) NULL,
    huongDan NVARCHAR(2000) NULL,
    doTuoi NVARCHAR(30) NULL,
    maTL INT NULL REFERENCES TheLoai(maTL),
    maMH INT NULL REFERENCES MonHoc(maMH),
    trangThai VARCHAR(20) NOT NULL CHECK (trangThai IN ('Nhap','ChoDuyet','DaDang','BiTuChoi','DaAn')),
    maNguoiDang INT NOT NULL REFERENCES NguoiDung(maND),
    maNguoiDuyet INT NULL REFERENCES NguoiDung(maND),
    lyDoTuChoi NVARCHAR(500) NULL,
    diemTB FLOAT NOT NULL DEFAULT 0,
    luotTai INT NOT NULL DEFAULT 0
);
CREATE INDEX IX_Game_TimKiem ON Game (trangThai, maTL, maMH) INCLUDE (tenGame);
CREATE TABLE PhienBan (
    maPB INT IDENTITY PRIMARY KEY,
    maGame INT NOT NULL REFERENCES Game(maGame),
    soPhienBan NVARCHAR(20) NOT NULL,
    duongDanTep NVARCHAR(300) NOT NULL,
    tenTepGoc NVARCHAR(255) NOT NULL,
    dungLuong BIGINT NOT NULL,
    dinhDang VARCHAR(10) NOT NULL,
    ghiChu NVARCHAR(500) NULL,
    trangThai VARCHAR(20) NOT NULL CHECK (trangThai IN ('ChoDuyet','DaDuyet','BiTuChoi','DaThayThe')),
    ngayTao DATETIME2 NOT NULL
);
CREATE TABLE LuotTai (
    maLuot INT IDENTITY PRIMARY KEY,
    maND INT NOT NULL REFERENCES NguoiDung(maND),
    maPB INT NOT NULL REFERENCES PhienBan(maPB),
    thoiGian DATETIME2 NOT NULL
);
CREATE INDEX IX_LuotTai ON LuotTai (maND, maPB, thoiGian);
CREATE TABLE DanhGia (
    maDG INT IDENTITY PRIMARY KEY,
    maND INT NOT NULL REFERENCES NguoiDung(maND),
    maGame INT NOT NULL REFERENCES Game(maGame),
    soSao INT NOT NULL CHECK (soSao BETWEEN 1 AND 5),
    ngayDG DATE NOT NULL,
    UNIQUE (maND, maGame)
);
CREATE TABLE BinhLuan (
    maBL INT IDENTITY PRIMARY KEY,
    maND INT NOT NULL REFERENCES NguoiDung(maND),
    maGame INT NOT NULL REFERENCES Game(maGame),
    noiDung NVARCHAR(500) NOT NULL,
    ngayBL DATETIME2 NOT NULL
);
CREATE TABLE YeuThich (
    maND INT NOT NULL REFERENCES NguoiDung(maND),
    maGame INT NOT NULL REFERENCES Game(maGame),
    ngayThem DATE NOT NULL,
    PRIMARY KEY (maND, maGame)
);
CREATE TABLE GiaoGame (
    maGiao INT IDENTITY PRIMARY KEY,
    maHP VARCHAR(20) NOT NULL REFERENCES LopHocPhan(maHP),
    maGame INT NOT NULL REFERENCES Game(maGame),
    ngayGiao DATE NOT NULL,
    hanHoanThanh DATE NOT NULL,
    trangThai VARCHAR(20) NOT NULL CHECK (trangThai IN ('DangHieuLuc','DaHuy')),
    CHECK (hanHoanThanh >= ngayGiao)
);
CREATE TABLE BaoCaoViPham (
    maBC INT IDENTITY PRIMARY KEY,
    maGame INT NOT NULL REFERENCES Game(maGame),
    -- CD-01c: người gửi báo cáo, dùng để kiểm tra REQ-12
    maNguoiBaoCao INT NOT NULL REFERENCES NguoiDung(maND),
    lyDo NVARCHAR(500) NOT NULL,
    trangThai VARCHAR(20) NOT NULL CHECK (trangThai IN ('ChuaXuLy','DaXuLy','DaBacBo')),
    ngayBC DATETIME2 NOT NULL,
    maNguoiXuLy INT NULL REFERENCES NguoiDung(maND)
);
-- REQ-12: mỗi người chỉ có một báo cáo đang chờ cho mỗi game
CREATE UNIQUE INDEX UX_BaoCao_DangCho ON BaoCaoViPham (maNguoiBaoCao, maGame) WHERE trangThai = 'ChuaXuLy';

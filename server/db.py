"""Kết nối SQL Server. Mỗi yêu cầu HTTP dùng một kết nối = một giao dịch."""
import pyodbc

import cau_hinh


def chuoi_ket_noi(csdl):
    return (f'DRIVER={{{cau_hinh.ODBC_DRIVER}}};SERVER={cau_hinh.SQL_SERVER};DATABASE={csdl};'
            'Trusted_Connection=yes;TrustServerCertificate=yes')


class CSDL:
    def __init__(self):
        self.kn = pyodbc.connect(chuoi_ket_noi(cau_hinh.CSDL), autocommit=False)

    def _chay(self, sql, tham_so):
        con_tro = self.kn.cursor()
        con_tro.execute(sql, tham_so)
        return con_tro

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
        """INSERT và trả về khóa tự tăng. Tên bảng/cột chỉ lấy từ mã nguồn."""
        ten = ', '.join(cot)
        hoi = ', '.join('?' * len(cot))
        c = self._chay(f'SET NOCOUNT ON; INSERT INTO {bang} ({ten}) VALUES ({hoi}); SELECT SCOPE_IDENTITY()',
                       tuple(cot.values()))
        ma = c.fetchone()[0]
        return int(ma) if ma is not None else None

    def commit(self):
        self.kn.commit()

    def rollback(self):
        self.kn.rollback()

    def dong(self):
        self.kn.close()

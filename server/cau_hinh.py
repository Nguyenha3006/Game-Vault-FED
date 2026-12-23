"""Cấu hình. Đổi bằng biến môi trường nếu máy khác tên SQL Server."""
import os
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent

SQL_SERVER = os.environ.get('GAMEVAULT_SERVER', 'localhost')
CSDL = os.environ.get('GAMEVAULT_DB', 'GameVault')
ODBC_DRIVER = os.environ.get('GAMEVAULT_DRIVER', 'ODBC Driver 18 for SQL Server')

KHO_TEP = Path(os.environ.get('GAMEVAULT_KHO', GOC / 'kho_tep'))
HOP_THU = Path(os.environ.get('GAMEVAULT_HOPTHU', GOC / 'hop_thu_gia_lap'))
DIA_CHI = os.environ.get('GAMEVAULT_URL', 'http://127.0.0.1:8026')

# Các giả định của nhóm (chưa xác minh với khoa)
MIEN_EMAIL_TRUONG = ('khcngd.test',)          # miền giả lập
DUNG_LUONG_TOI_DA = 200 * 1024 * 1024         # REQ-08
DINH_DANG = ('.zip', '.html', '.apk', '.pptx')
CUA_SO_LUOT_TAI_PHUT = 5                      # REQ-05
SO_LAN_SAI_TOI_DA = 5                         # REQ-02
PHUT_TAM_KHOA = 15
GIO_PHIEN = 8
GIO_LIEN_KET_XAC_THUC = 24
TU_CAM = ('đồ ngu', 'chết tiệt', 'vcl')

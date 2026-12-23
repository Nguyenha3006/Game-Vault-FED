"""Dựng trang tĩnh cho GitHub Pages vào thư mục được chỉ định:  python web_demo/dung.py <thư mục đích>"""
import json
import shutil
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
dich = Path(sys.argv[1])
dich.mkdir(parents=True, exist_ok=True)

tep = [f'server/{p.relative_to(GOC / "server").as_posix()}' for p in sorted((GOC / 'server').rglob('*.py'))
       if p.name != 'db.py']
tep += ['database/schema.sql', 'database/khoi_tao.py']
for t in tep:
    (dich / t).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(GOC / t, dich / t)
# khoi_tao.py được nạp như một mô-đun nằm cạnh trinh_duyet.py
shutil.copy(GOC / 'database' / 'khoi_tao.py', dich / 'khoi_tao.py')
shutil.copy(GOC / 'web_demo' / 'trinh_duyet.py', dich / 'trinh_duyet.py')
tep += ['khoi_tao.py', 'trinh_duyet.py']
(dich / 'tep.json').write_text(json.dumps(tep), encoding='utf-8')

for t in ('app.js', 'style.css'):
    shutil.copy(GOC / 'client' / t, dich / t)
shutil.copy(GOC / 'web_demo' / 'demo.js', dich / 'demo.js')
thanh = ('<div id="thanhdemo" style="padding:8px 16px;background:#fff4d6;color:#333;font-size:14px">'
         '<b>Bản demo chạy trong trình duyệt</b> (SQLite thay SQL Server, dữ liệu mô phỏng, lưu trên máy bạn). '
         'Đăng nhập thử: admin@khcngd.test, gva@khcngd.test, svx@khcngd.test, mật khẩu Demo@2026. '
         '<button type="button" id="demolammoi">Làm mới dữ liệu</button> '
         '<span id="demotrangthai">Đang khởi động, lần đầu mất vài chục giây…</span></div>')
html = (GOC / 'client' / 'index.html').read_text(encoding='utf-8')
html = html.replace('<body>', '<body>\n  ' + thanh)
html = html.replace('<script src="app.js"></script>', '<script src="demo.js"></script>\n  <script src="app.js"></script>')
assert 'thanhdemo' in html and 'demo.js' in html
(dich / 'index.html').write_text(html, encoding='utf-8')
(dich / '.nojekyll').write_text('')     # để GitHub Pages phục vụ cả __init__.py
print('Đã dựng', len(tep), 'tệp mã vào', dich)

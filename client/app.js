/* TẦNG NGƯỜI DÙNG: các màn hình (lớp boundary). Chỉ hiển thị và gọi API, không giữ quy tắc nghiệp vụ. */
'use strict';

const TRANG_THAI = { Nhap: 'Nháp', ChoDuyet: 'Chờ duyệt', DaDang: 'Đã đăng', BiTuChoi: 'Bị từ chối', DaAn: 'Đã ẩn',
  DaDuyet: 'Đã duyệt', DaThayThe: 'Đã thay thế', ChoXacThuc: 'Chờ xác thực', HoatDong: 'Hoạt động',
  TamKhoa: 'Tạm khóa', BiKhoa: 'Bị khóa', DangHieuLuc: 'Đang hiệu lực', DaHetHan: 'Đã hết hạn', DaHuy: 'Đã hủy' };
const VAI_TRO = { SINH_VIEN: 'Sinh viên', GIANG_VIEN: 'Giảng viên', QUAN_TRI: 'Quản trị viên' };
let toi = null;
let chuaDoc = 0;

// Tạo phần tử; nội dung luôn là văn bản nên không chèn được HTML lạ (chống XSS)
function h(the, thuocTinh, ...con) {
  const e = document.createElement(the);
  for (const [k, v] of Object.entries(thuocTinh || {})) {
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (v !== false && v != null) e.setAttribute(k, v === true ? '' : v);
  }
  for (const c of con.flat(Infinity)) if (c !== null && c !== undefined && c !== false) e.append(c);
  return e;
}

function bao(noiDung, loi) {
  const e = document.getElementById('thongbao');
  e.textContent = noiDung;
  e.className = loi ? 'loi' : '';
  e.hidden = false;
  clearTimeout(bao.hen);
  bao.hen = setTimeout(() => { e.hidden = true; }, 4500);
}

async function api(duongDan, cach = 'GET', du) {
  const tuyChon = { method: cach, headers: { 'X-GameVault': '1' } };
  if (du instanceof FormData) tuyChon.body = du;
  else if (du !== undefined) {
    tuyChon.headers['Content-Type'] = 'application/json';
    tuyChon.body = JSON.stringify(du);
  }
  const r = await fetch('/api/' + duongDan, tuyChon);
  const kq = await r.json().catch(() => ({ loi: 'Máy chủ gặp lỗi' }));
  if (!r.ok) throw new Error(kq.loi || 'Yêu cầu không hợp lệ');
  return kq;
}

// Gọi API theo thao tác người dùng: báo kết quả rồi vẽ lại màn hình
async function lam(viec, thanhCong, veLai = true) {
  try {
    await viec();
    if (thanhCong) bao(thanhCong);
    if (veLai) await ve();
  } catch (e) { bao(e.message, true); }
}

async function taiTep(duongDan) {
  const r = await fetch('/api/' + duongDan);
  if (!r.ok) throw new Error((await r.json()).loi);
  const ten = decodeURIComponent((r.headers.get('content-disposition') || '').split(/filename\*?=(?:utf-8'')?/i)[1] || 'game')
    .replace(/"/g, '');
  const a = h('a', { href: URL.createObjectURL(await r.blob()), download: ten });
  a.click();
  URL.revokeObjectURL(a.href);
}

const o = (nhan, ten, them = {}) => h('label', {}, nhan, h('input', { name: ten, ...them }));
const vung = (nhan, ten, giaTri = '') => h('label', {}, nhan, h('textarea', { name: ten, rows: 3 }, giaTri));
const chon = (ten, ds, giaTri) => h('select', { name: ten },
  ds.map(([v, t]) => h('option', { value: v, selected: String(v) === String(giaTri) }, t)));
const nut = (chu, lamGi, lop) => h('button', { type: 'button', class: lop, onclick: lamGi }, chu);
const form = (gui, ...con) => h('form', { onsubmit: (ev) => { ev.preventDefault(); gui(ev.target); } }, ...con);
const giaTri = (f) => Object.fromEntries(new FormData(f));
const bang = (cot, dong) => h('div', { class: 'bang' }, h('table', {},
  h('tr', {}, cot.map((c) => h('th', {}, c))), dong.map((d) => h('tr', {}, d.map((x) => h('td', {}, x))))));
const ngay = (s) => (s ? new Date(s).toLocaleDateString('vi-VN') : '');
const nhan = (s) => h('span', { class: 'nhan' }, s);
const trong = (s) => h('div', { class: 'rong' }, s);

// Ảnh bìa vẽ bằng màu và biểu tượng theo thể loại
const BIA = { 'Đố vui': ['❓', '#ffd86f', '#fc9a6b'], 'Giải đố': ['🧩', '#8ee4af', '#4bb8c9'],
  'Mô phỏng': ['🔬', '#8ec5fc', '#a78bfa'], 'Nhập vai': ['🗺️', '#ffb3c7', '#c084fc'], 'Thẻ bài': ['🃏', '#c3b5ff', '#7c9cff'] };
function anhBia(g, lop) {
  const [bieuTuong, m1, m2] = BIA[g.tenTL] || ['🎮', '#c3b5ff', '#ff9ebb'];
  return h('div', { class: 'anh' + (lop ? ' ' + lop : ''), style: `--m1:${m1};--m2:${m2}`, 'aria-hidden': 'true' }, bieuTuong);
}

function theGame(g) {
  return h('a', { class: 'the', href: '#/game/' + g.maGame },
    anhBia(g),
    h('div', { class: 'than' },
      h('h2', {}, g.tenGame),
      h('div', { class: 'hang' }, nhan(g.tenTL || '?'), nhan(g.tenMH || '?'), g.doTuoi ? nhan(g.doTuoi + ' tuổi') : null),
      h('div', { class: 'mo' }, g.moTa),
      h('div', { class: 'so' }, h('span', { class: 'sao' }, g.diemTB ? `★ ${g.diemTB}` : '☆ Chưa chấm'),
        h('span', {}, `⬇ ${g.luotTai}`), h('span', {}, g.tenNguoiDang))));
}

// ---------- ManHinhTimKiem (UC-03)
let boLocDangChon = { tuKhoa: '', maTL: 0, maMH: 0, doTuoi: '', diem: 0, trang: 1 };
async function ManHinhTimKiem() {
  const b = boLocDangChon;
  const [loc, kq] = await Promise.all([api('boloc'), api('game?' + new URLSearchParams(b))]);
  const doi = (moiLoc) => { boLocDangChon = { ...b, ...moiLoc }; ve(); };
  const chip = (ma, ten) => nut(ten, () => doi({ maTL: ma, trang: 1 }), String(b.maTL) === String(ma) ? 'chon' : '');
  return [h('section', { class: 'biaLon' },
    h('h1', {}, 'Học mà chơi, chơi mà học'),
    h('p', {}, 'Tìm game giáo dục do sinh viên và giảng viên trong khoa chia sẻ.'),
    form((f) => doi({ ...giaTri(f), trang: 1 }), h('div', { class: 'timKiem' },
      h('input', { name: 'tuKhoa', placeholder: '🔎 Bạn muốn học gì hôm nay?', value: b.tuKhoa, 'aria-label': 'Từ khóa' }),
      chon('maMH', [[0, 'Mọi môn học'], ...loc.monHoc.map((x) => [x.ma, x.ten])], b.maMH),
      chon('doTuoi', [['', 'Mọi độ tuổi'], ...loc.doTuoi.map((x) => [x, x])], b.doTuoi),
      chon('diem', [[0, 'Mọi điểm'], [3, 'Từ 3★'], [4, 'Từ 4★']], b.diem),
      h('button', {}, 'Tìm game')))),
    h('div', { class: 'chips' }, chip(0, '✨ Tất cả'), loc.theLoai.map((x) => chip(x.ma, `${(BIA[x.ten] || ['🎮'])[0]} ${x.ten}`))),
    kq.tong ? h('div', { class: 'luoi' }, kq.game.map(theGame)) : trong('Không tìm thấy game. Hãy bỏ bớt bộ lọc.'),
    kq.soTrang > 1 ? h('div', { class: 'hang' },
      Array.from({ length: kq.soTrang }, (_, i) => nut(String(i + 1), () => doi({ trang: i + 1 }),
        i + 1 === b.trang ? '' : 'phu'))) : null];
}

// ---------- ManHinhChiTietGame (UC-04, UC-05, UC-07) + ManHinhDanhGia (UC-06)
async function ManHinhChiTietGame(ma) {
  const d = await api('game/' + ma);
  const g = d.game;
  const dungDuoc = toi && toi.vaiTro !== 'QUAN_TRI' && g.trangThai === 'DaDang';
  return [h('a', { href: '#/' }, '← Kho game'),
    anhBia(g, 'to'),
    h('h1', {}, g.tenGame),
    h('div', { class: 'the' },
      h('div', { class: 'hang' }, nhan(TRANG_THAI[g.trangThai]), nhan(g.tenTL || '?'), nhan(g.tenMH || '?')),
      h('p', {}, g.moTa),
      h('p', {}, h('b', {}, 'Mục tiêu học tập: '), g.mucTieuHocTap || '(chưa có)'),
      h('p', {}, h('b', {}, 'Hướng dẫn: '), g.huongDan || '(chưa có)'),
      h('p', { class: 'mo' }, `★ ${g.diemTB} · ${g.luotTai} lượt tải · đăng bởi ${g.tenNguoiDang}`),
      h('div', { class: 'hang' },
        dungDuoc ? nut('⬇ Tải xuống', () => lam(() => taiTep(`game/${ma}/tai`), 'Đã tải tệp')) : null,
        dungDuoc ? nut(d.yeuThich ? '♥ Bỏ yêu thích' : '♡ Yêu thích',
          () => lam(() => api(`game/${ma}/yeuthich`, 'POST')), 'phu') : null,
        !toi ? h('a', { class: 'nut', href: '#/dangnhap' }, 'Đăng nhập để tải') : null)),
    h('h2', {}, 'Phiên bản'),
    bang(['Phiên bản', 'Tệp', 'Dung lượng', 'Trạng thái', 'Ngày tạo'], d.phienBan.map((p) =>
      [p.soPhienBan, p.tenTepGoc, `${(p.dungLuong / 1024).toFixed(1)} KB`, TRANG_THAI[p.trangThai], ngay(p.ngayTao)])),
    h('h2', {}, 'Đánh giá và bình luận'),
    dungDuoc ? form((f) => lam(() => api(`game/${ma}/danhgia`, 'POST',
      { soSao: Number(f.soSao.value), noiDung: f.noiDung.value }), 'Đã ghi nhận đánh giá'),
    h('div', { class: 'the hang' }, chon('soSao', [5, 4, 3, 2, 1].map((n) => [n, n + ' ★']), 5),
      h('input', { name: 'noiDung', placeholder: 'Bình luận (không bắt buộc)', size: 40 }),
      h('button', {}, 'Gửi'), d.daTai ? null : h('span', { class: 'mo' }, 'Cần tải game trước'))) : null,
    d.danhGia.map((x) => h('div', { class: 'mo' }, `${x.hoTen}: ${'★'.repeat(x.soSao)}`)),
    d.binhLuan.map((x) => h('div', { class: 'the' }, h('b', {}, x.hoTen), ' · ', ngay(x.ngayBL), h('div', {}, x.noiDung))),
    toi && g.trangThai === 'DaDang' ? [h('h2', {}, 'Báo cáo vi phạm'),
      form((f) => lam(() => api(`game/${ma}/baocao`, 'POST', { giaTri: f.lyDo.value }), 'Đã gửi báo cáo'),
        h('div', { class: 'hang' }, h('input', { name: 'lyDo', placeholder: 'Lý do', size: 40, required: true }),
          h('button', { class: 'nguy' }, 'Gửi báo cáo')))] : null];
}

// ---------- ManHinhDangNhap (UC-02), ManHinhDangKy (UC-01)
async function ManHinhDangNhap() {
  const the = h('div', { class: 'the hep' }, h('h1', {}, '👋 Chào mừng bạn'),
    form((f) => lam(async () => { await api('dangnhap', 'POST', giaTri(f)); location.hash = '#/'; }, 'Đã đăng nhập', false),
      o('Email trường', 'email', { type: 'email', required: true }),
      o('Mật khẩu', 'matKhau', { type: 'password', required: true }),
      h('button', {}, 'Đăng nhập')),
    h('p', {}, 'Chưa có tài khoản? ', h('a', { href: '#/dangky' }, 'Đăng ký')));
  // Bản demo: bấm một nút để điền sẵn tài khoản thử
  if (window.LA_DEMO) {
    const f = the.querySelector('form');
    the.append(h('div', { class: 'thu' }, 'Vào thử với vai:',
      [['Sinh viên', 'svx'], ['Giảng viên', 'gva'], ['Quản trị', 'admin']].map(([t, e]) => nut(t, () => {
        f.email.value = e + '@khcngd.test';
        f.matKhau.value = 'Demo@2026';
        f.requestSubmit();
      }, 'phu'))));
  }
  return the;
}

async function ManHinhDangKy() {
  return h('div', { class: 'the hep' }, h('h1', {}, 'Đăng ký'),
    form((f) => lam(() => api('dangky', 'POST', giaTri(f)),
      'Đã tạo tài khoản. Mở email để xác thực (bản chạy thử: thư mục hop_thu_gia_lap).', false),
    o('Họ tên', 'hoTen', { required: true }),
    o('Email trường (@khcngd.test)', 'email', { type: 'email', required: true }),
    o('Mật khẩu (từ 8 ký tự)', 'matKhau', { type: 'password', required: true, minlength: 8 }),
    h('button', {}, 'Đăng ký')),
    h('p', {}, nut('Gửi lại email xác thực', () => {
      const email = prompt('Email đã đăng ký:');
      if (email) lam(() => api('dangky/guilai', 'POST', { giaTri: email }), 'Nếu tài khoản đang chờ xác thực, email đã được gửi lại', false);
    }, 'phu')));
}

async function ManHinhXacThuc(ma) {
  try {
    await api('xacthuc/' + ma, 'POST');
    return h('div', { class: 'the' }, 'Đã kích hoạt tài khoản. ', h('a', { href: '#/dangnhap' }, 'Đăng nhập'));
  } catch (e) { return h('div', { class: 'the' }, e.message, ' ', h('a', { href: '#/dangky' }, 'Gửi lại')); }
}

function truongGame(loc, g = {}) {
  return [o('Tên game', 'tenGame', { value: g.tenGame || '' }),
    vung('Mô tả', 'moTa', g.moTa || ''),
    vung('Mục tiêu học tập', 'mucTieuHocTap', g.mucTieuHocTap || ''),
    vung('Hướng dẫn', 'huongDan', g.huongDan || ''),
    o('Độ tuổi (ví dụ 6-10)', 'doTuoi', { value: g.doTuoi || '' }),
    h('label', {}, 'Thể loại', chon('maTL', [['', '— chọn —'], ...loc.theLoai.map((x) => [x.ma, x.ten])], g.maTL)),
    h('label', {}, 'Môn học', chon('maMH', [['', '— chọn —'], ...loc.monHoc.map((x) => [x.ma, x.ten])], g.maMH))];
}

// ---------- ManHinhDangGame (UC-08)
async function ManHinhDangGame() {
  const loc = await api('boloc');
  return h('div', { class: 'the hep' }, h('h1', {}, 'Đăng tải game'),
    form((f) => {
      const gui = document.activeElement.value === 'gui';
      const du = new FormData(f);
      du.set('guiDuyet', gui);
      lam(async () => { await api('cuatoi', 'POST', du); location.hash = '#/cuatoi'; },
        gui ? 'Đã gửi duyệt' : 'Đã lưu nháp', false);
    }, truongGame(loc),
    o('Số phiên bản', 'soPhienBan', { value: '1.0' }),
    o('Tệp game (.zip .html .apk .pptx, tối đa 200 MB)', 'tep', { type: 'file', accept: '.zip,.html,.apk,.pptx' }),
    h('div', { class: 'hang' }, h('button', { value: 'gui' }, 'Gửi duyệt'),
      h('button', { value: 'nhap', class: 'phu' }, 'Lưu nháp'))));
}

// ---------- ManHinhGameCuaToi (UC-09)
async function ManHinhGameCuaToi() {
  const [ds, loc, yt] = await Promise.all([api('cuatoi'), api('boloc'), api('yeuthich')]);
  return [h('h1', {}, 'Game của tôi'),
    ds.length ? null : trong('Bạn chưa đăng game nào.'),
    ds.map((g) => h('div', { class: 'the' },
      h('div', { class: 'hang' }, h('a', { href: '#/game/' + g.maGame }, h('b', {}, g.tenGame)),
        nhan(TRANG_THAI[g.trangThai])),
      g.lyDoTuChoi ? h('p', {}, 'Lý do từ chối: ', g.lyDoTuChoi) : null,
      h('div', { class: 'mo' }, g.phienBan.map((p) => `v${p.soPhienBan}: ${g.trangThai === 'Nhap' && p.trangThai === 'ChoDuyet' ? 'Chưa gửi duyệt' : TRANG_THAI[p.trangThai]}`).join(' · ') || 'Chưa có tệp'),
      g.trangThai === 'DaAn' ? null : h('div', {},
        ['Nhap', 'BiTuChoi'].includes(g.trangThai) ? h('details', {}, h('summary', {}, 'Sửa thông tin'),
          form((f) => lam(() => api('cuatoi/' + g.maGame, 'PUT', giaTri(f)), 'Đã lưu (trạng thái Nháp)'),
            truongGame(loc, g), h('button', {}, 'Lưu'))) : null,
        h('details', {}, h('summary', {}, 'Tải lên phiên bản mới'),
          form((f) => lam(() => api(`cuatoi/${g.maGame}/phienban`, 'POST', new FormData(f)), 'Đã tải phiên bản mới'),
            o('Số phiên bản', 'soPhienBan', { required: true }), o('Ghi chú', 'ghiChu'),
            o('Tệp', 'tep', { type: 'file', required: true, accept: '.zip,.html,.apk,.pptx' }),
            h('button', {}, 'Tải lên'))),
        h('div', { class: 'hang' },
          g.trangThai === 'Nhap' ? nut('Gửi duyệt', () => lam(() => api(`cuatoi/${g.maGame}/guiduyet`, 'POST'), 'Đã gửi duyệt')) : null,
          nut('Gỡ game', () => { if (confirm(`Gỡ "${g.tenGame}"? Game sẽ chuyển sang Đã ẩn.`)) lam(() => api('cuatoi/' + g.maGame, 'DELETE'), 'Đã gỡ'); }, 'nguy'))))),
    h('h2', {}, 'Game yêu thích'),
    yt.length ? h('div', { class: 'luoi' }, yt.map(theGame)) : trong('Chưa có.')];
}

// ---------- ManHinhDuyetGame (UC-10)
async function ManHinhDuyetGame() {
  const ds = await api('duyet');
  return [h('h1', {}, 'Game chờ duyệt'), ds.length ? null : trong('Không có game chờ duyệt.'),
    ds.map((g) => h('div', { class: 'the' },
      h('b', {}, g.tenGame), ' · ', g.tenNguoiDang, ' ',
      nhan(g.trangThai === 'DaDang' ? 'Phiên bản mới' : 'Game mới'),
      h('p', {}, g.moTa),
      h('div', { class: 'mo' }, g.banChoDuyet ? `v${g.banChoDuyet.soPhienBan} · ${g.banChoDuyet.tenTepGoc}` : ''),
      form(() => {}, h('div', { class: 'hang' },
        nut('Tải thử', () => lam(() => taiTep(`duyet/${g.maGame}/tep`), null, false), 'phu'),
        h('input', { name: 'lyDo', placeholder: 'Lý do (bắt buộc khi từ chối)', size: 36 }),
        nut('Chấp nhận', () => lam(() => api('duyet/' + g.maGame, 'POST', { dongY: true }), 'Đã duyệt')),
        nut('Từ chối', (ev) => lam(() => api('duyet/' + g.maGame, 'POST',
          { dongY: false, lyDo: ev.target.form.lyDo.value }), 'Đã từ chối'), 'nguy')))))];
}

// ---------- ManHinhGiaoGame (UC-11)
async function ManHinhGiaoGame() {
  const [hp, kho] = await Promise.all([api('hocphan'), api('game')]);
  let game = kho.game;
  for (let t = 2; t <= kho.soTrang; t++) game = game.concat((await api('game?trang=' + t)).game);
  if (!hp.length) return trong('Bạn chưa phụ trách học phần nào.');
  return h('div', { class: 'the hep' }, h('h1', {}, 'Giao game cho học phần'),
    form((f) => lam(() => api('giaogame', 'POST', { maGame: Number(f.maGame.value), maHP: f.maHP.value, han: f.han.value }),
      'Đã giao game và thông báo cho sinh viên'),
    h('label', {}, 'Học phần', chon('maHP', hp.map((x) => [x.maHP, `${x.tenHP} (${x.soSV} SV)`]))),
    h('label', {}, 'Game (đang Đã đăng)', chon('maGame', game.map((x) => [x.maGame, x.tenGame]))),
    o('Hạn hoàn thành', 'han', { type: 'date', required: true }),
    h('button', {}, 'Giao game')));
}

// ---------- ManHinhThongKe (UC-15)
async function ManHinhThongKe(maHP) {
  if (toi.vaiTro === 'QUAN_TRI') {
    const t = await api('thongke');
    return [h('h1', {}, 'Thống kê toàn hệ thống'),
      h('div', { class: 'the' }, `${t.soNguoiDung} tài khoản · ${t.soGameDaDang} game đã đăng · ${t.tongLuotTai} lượt tải`),
      h('h2', {}, 'Game nổi bật'), bang(['Game', 'Lượt tải', 'Điểm'], t.noiBat.map((g) => [g.tenGame, g.luotTai, g.diemTB]))];
  }
  const hp = await api('hocphan');
  if (!hp.length) return trong('Bạn chưa phụ trách học phần nào.');
  const chonHP = maHP || hp[0].maHP;
  const ds = await api(`hocphan/${encodeURIComponent(chonHP)}/tiendo`);
  const lop = hp.find((x) => x.maHP === chonHP) || hp[0];
  const conGiao = ds.filter((g) => g.trangThai !== 'DaHuy');
  const trungBinh = conGiao.length ? Math.round(conGiao.reduce((t, g) => t + g.tiLe, 0) / conGiao.length) : 0;
  const hopChon = h('select', { onchange: (ev) => { location.hash = '#/thongke/' + ev.target.value; } },
    hp.map((x) => h('option', { value: x.maHP, selected: x.maHP === chonHP }, `${x.maHP} · ${x.tenHP} (${x.soSV} SV)`)));
  return [h('h1', {}, 'Tiến độ học phần'),
    h('div', { class: 'the' }, h('label', {}, 'Chọn học phần', hopChon),
      h('p', { class: 'mo' }, `${lop.soSV} sinh viên · ${conGiao.length} game đang giao`
        + (conGiao.length ? ` · tiến độ trung bình ${trungBinh}%` : ''))),
    ds.length ? null : trong('Học phần chưa giao game nào.'),
    ds.map((g) => h('div', { class: 'the' },
      h('div', { class: 'hang' }, h('b', {}, g.tenGame), nhan(TRANG_THAI[g.trangThai]), h('span', { class: 'mo' }, 'Hạn ' + ngay(g.hanHoanThanh))),
      h('div', { class: 'hang' }, h('div', { class: 'thanh' }, h('i', { style: `width:${g.tiLe}%` })),
        `${g.soDaTai}/${g.tongSV} sinh viên đã tải (${g.tiLe}%)`),
      h('details', {}, h('summary', {}, `Chưa tải: ${g.chuaTai.length}`),
        h('div', { class: 'mo' }, g.chuaTai.map((s) => `${s.hoTen} (${s.mssv})`).join(', '))),
      g.trangThai === 'DangHieuLuc' ? nut('Hủy giao', () => { if (confirm('Hủy giao game này?')) lam(() => api('giaogame/' + g.maGiao, 'DELETE'), 'Đã hủy'); }, 'nguy') : null))];
}

// ---------- ManHinhBaoCao (UC-12)
async function ManHinhBaoCao() {
  const ds = await api('baocao');
  return [h('h1', {}, 'Báo cáo vi phạm'), ds.length ? null : trong('Không có báo cáo chờ xử lý.'),
    ds.map((b) => h('div', { class: 'the' },
      h('a', { href: '#/game/' + b.maGame }, h('b', {}, b.tenGame)), ` · ${b.nguoiBaoCao} · ${ngay(b.ngayBC)}`,
      h('p', {}, b.lyDo),
      h('div', { class: 'hang' },
        nut('Xác nhận vi phạm (ẩn game)', () => { if (confirm(`Ẩn game "${b.tenGame}"?`)) lam(() => api('baocao/' + b.maBC, 'POST', { dongY: true }), 'Đã ẩn game'); }, 'nguy'),
        nut('Bác bỏ', () => lam(() => api('baocao/' + b.maBC, 'POST', { dongY: false }), 'Đã bác bỏ'), 'phu'))))];
}

// ---------- ManHinhNguoiDung (UC-13)
async function ManHinhNguoiDung() {
  const ds = await api('nguoidung');
  return [h('h1', {}, 'Người dùng'),
    bang(['Họ tên', 'Email', 'Vai trò', 'Trạng thái', 'Thao tác'], ds.map((n) => {
      const vt = chon('vaiTro', Object.entries(VAI_TRO), n.vaiTro);
      vt.addEventListener('change', () => lam(() => api(`nguoidung/${n.maND}/vaitro`, 'POST', { giaTri: vt.value }), 'Đã đổi vai trò').then(ve));
      return [n.hoTen, n.email, vt, TRANG_THAI[n.trangThai],
        ['BiKhoa', 'TamKhoa'].includes(n.trangThai)
          ? nut('Mở khóa', () => lam(() => api(`nguoidung/${n.maND}/mokhoa`, 'POST'), 'Đã mở khóa'), 'phu')
          : nut('Khóa', () => lam(() => api(`nguoidung/${n.maND}/khoa`, 'POST'), 'Đã khóa'), 'nguy')];
    }))];
}

// ---------- ManHinhDanhMuc (UC-14)
async function ManHinhDanhMuc() {
  const loc = await api('boloc');
  const khoi = (ten, loai, ds) => [h('h2', {}, ten),
    bang(['Tên', 'Số game', 'Thao tác'], ds.map((x) => [x.ten, x.soGame, h('div', { class: 'hang' },
      nut('Sửa', () => { const moi = prompt('Tên mới:', x.ten); if (moi !== null) lam(() => api(`danhmuc/${loai}/${x.ma}`, 'PUT', { giaTri: moi }), 'Đã sửa'); }, 'phu'),
      nut('Xóa', () => lam(() => api(`danhmuc/${loai}/${x.ma}`, 'DELETE'), 'Đã xóa'), 'nguy'))])),
    form((f) => lam(() => api('danhmuc/' + loai, 'POST', { giaTri: f.ten.value }), 'Đã thêm'),
      h('div', { class: 'hang' }, h('input', { name: 'ten', placeholder: 'Tên mới', required: true }), h('button', {}, 'Thêm')))];
  return [h('h1', {}, 'Danh mục'), khoi('Thể loại', 'theloai', loc.theLoai), khoi('Môn học', 'monhoc', loc.monHoc)];
}

async function ManHinhNhatKy() {
  const ds = await api('nhatky');
  return [h('h1', {}, 'Nhật ký thao tác'), bang(['Thời gian', 'Người thực hiện', 'Hành động'],
    ds.map((k) => [new Date(k.thoiGian).toLocaleString('vi-VN'), k.hoTen, k.hanhDong]))];
}

async function ManHinhThongBao() {
  const ds = await api('thongbao');
  chuaDoc = 0;
  veMenu('thongbao');
  return [h('h1', {}, 'Thông báo'), ds.length ? null : trong('Chưa có thông báo.'),
    ds.map((t) => h('div', { class: 'the' }, t.daDoc ? t.noiDung : h('b', {}, t.noiDung),
      h('div', { class: 'mo' }, new Date(t.thoiGian).toLocaleString('vi-VN'))))];
}

// ---------- điều hướng và menu theo vai trò
const TRANG = { '': ManHinhTimKiem, game: ManHinhChiTietGame, dangnhap: ManHinhDangNhap, dangky: ManHinhDangKy,
  xacthuc: ManHinhXacThuc, dang: ManHinhDangGame, cuatoi: ManHinhGameCuaToi, duyet: ManHinhDuyetGame,
  giao: ManHinhGiaoGame, thongke: ManHinhThongKe, baocao: ManHinhBaoCao, nguoidung: ManHinhNguoiDung,
  danhmuc: ManHinhDanhMuc, nhatky: ManHinhNhatKy, thongbao: ManHinhThongBao };

function veMenu(trang) {
  const muc = [['', 'Kho game']];
  const vt = toi && toi.vaiTro;
  if (vt === 'SINH_VIEN' || vt === 'GIANG_VIEN') muc.push(['dang', 'Đăng game'], ['cuatoi', 'Game của tôi']);
  if (vt === 'GIANG_VIEN' || vt === 'QUAN_TRI') muc.push(['duyet', 'Duyệt game']);
  if (vt === 'GIANG_VIEN') muc.push(['giao', 'Giao game'], ['thongke', 'Tiến độ']);
  if (vt === 'QUAN_TRI') muc.push(['baocao', 'Báo cáo'], ['nguoidung', 'Người dùng'], ['danhmuc', 'Danh mục'], ['thongke', 'Thống kê'], ['nhatky', 'Nhật ký']);
  if (toi) muc.push(['thongbao', `Thông báo${chuaDoc ? ` (${chuaDoc})` : ''}`]);
  document.getElementById('menu').replaceChildren(...muc.map(([k, t]) => h('a', { href: '#/' + k, class: k === trang ? 'dang' : '' }, t)));
  document.getElementById('taikhoan').replaceChildren(toi
    ? h('div', { class: 'hang' }, h('span', { class: 'avatar', 'aria-hidden': 'true' }, toi.hoTen.trim().split(' ').pop()[0]),
      h('span', { class: 'ten' }, toi.hoTen, h('small', {}, VAI_TRO[toi.vaiTro])),
      nut('Đăng xuất', () => lam(async () => { await api('dangxuat', 'POST'); location.hash = '#/'; }, 'Đã đăng xuất'), 'phu'))
    : h('a', { class: 'nut', href: '#/dangnhap' }, 'Đăng nhập'));
}

let lanVe = 0;
async function ve() {
  const lan = ++lanVe;
  const [trang = '', thamSo] = location.hash.slice(2).split('/');
  const nd = document.getElementById('noidung');
  try {
    const d = await api('toi');
    toi = d.nguoiDung;
    chuaDoc = d.chuaDoc || 0;
    veMenu(trang);
    const kq = await (TRANG[trang] || ManHinhTimKiem)(thamSo);
    if (lan === lanVe) nd.replaceChildren(...[kq].flat(Infinity).filter(Boolean));
  } catch (e) {
    if (lan === lanVe) nd.replaceChildren(h('div', { class: 'the' }, e.message));
  }
}

window.addEventListener('hashchange', ve);
ve();

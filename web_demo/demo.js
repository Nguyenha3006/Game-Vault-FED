/* Bản demo GitHub Pages: các lời gọi /api/... được xử lý ngay trong trình duyệt bằng Pyodide. */
'use strict';
(() => {
  const PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v0.26.4/full/';
  const fetchThat = window.fetch.bind(window);
  const thanh = document.getElementById('thanhdemo');
  const trangThai = document.getElementById('demotrangthai');
  let py;
  window.LA_DEMO = true;

  const cho = document.createElement('div');
  cho.className = 'manCho';
  cho.innerHTML = '<div class="hop"><div class="nhay">🎮</div><h2>Đang mở kho game…</h2>'
    + '<div class="thanh"><i style="width:5%"></i></div><p class="mo"></p></div>';
  document.body.append(cho);
  const moTaCho = cho.querySelector('p');

  const luu = (tuO) => new Promise((ok, loi) => py.FS.syncfs(tuO, (e) => (e ? loi(e) : ok())));

  // Báo tiến độ; bước nào quá 45 giây thì nói rõ để người dùng biết chỗ kẹt
  let henCham;
  function buoc(so, ten) {
    clearTimeout(henCham);
    cho.querySelector('.thanh i').style.width = so * 25 - 10 + '%';
    moTaCho.textContent = 'Bước ' + so + '/4: ' + ten + '. Lần đầu mất vài chục giây.';
    henCham = setTimeout(() => {
      moTaCho.textContent = 'Kẹt ở bước "' + ten + '". Thử tắt chặn quảng cáo cho trang này, tải lại (Ctrl+F5) '
        + 'hoặc mở bằng Chrome/Edge.';
    }, 45000);
  }

  async function chuanBi() {
    buoc(1, 'tải bộ chạy từ cdn.jsdelivr.net');
    await new Promise((ok, loi) => {
      const s = document.createElement('script');
      s.src = PYODIDE + 'pyodide.js';
      s.onload = ok;
      s.onerror = () => loi(new Error('Không tải được Pyodide. Kiểm tra mạng rồi tải lại trang.'));
      document.head.append(s);
    });
    buoc(2, 'khởi động Python (khoảng 10 MB)');
    py = await window.loadPyodide({ indexURL: PYODIDE });
    await py.loadPackage('sqlite3');
    buoc(3, 'mở bộ nhớ trình duyệt');
    py.FS.mkdir('/data');
    py.FS.mount(py.FS.filesystems.IDBFS, {}, '/data');
    await luu(true);
    buoc(4, 'nạp mã và dữ liệu');
    const tep = await (await fetchThat('tep.json', { cache: 'no-cache' })).json();
    for (const t of tep) {
      const r = await fetchThat(t, { cache: 'no-cache' });
      if (!r.ok) throw new Error('Thiếu tệp ' + t);
      const thuMuc = '/app/' + t.split('/').slice(0, -1).join('/');
      py.FS.mkdirTree(thuMuc);
      py.FS.writeFile('/app/' + t, new Uint8Array(await r.arrayBuffer()));
    }
    py.runPython("import sys; sys.path.insert(0, '/app'); import trinh_duyet");
    py.globals.get('trinh_duyet').khoi_dong(location.origin + location.pathname.replace(/\/$/, ''));
    await luu(false);
    clearTimeout(henCham);
    cho.remove();
  }

  const sanSang = chuanBi();
  sanSang.catch((e) => { clearTimeout(henCham); moTaCho.textContent = 'Lỗi khởi động: ' + e.message; });

  // Xếp hàng để hai yêu cầu không cùng ghi xuống bộ nhớ trình duyệt
  let hang = Promise.resolve();

  async function xuLy(duongDan, tuyChon) {
    await sanSang;
    const cach = tuyChon.method || 'GET';
    let json = null;
    let form = null;
    if (tuyChon.body instanceof FormData) {
      form = {};
      for (const [k, v] of tuyChon.body.entries()) {
        if (v instanceof File) {
          if (!v.name) continue;
          const b = py.toPy(new Uint8Array(await v.arrayBuffer()));
          form[k] = py.globals.get('trinh_duyet').UploadFile(v.name, b.tobytes());
          b.destroy();
        } else form[k] = v;
      }
    } else if (tuyChon.body) json = tuyChon.body;
    const td = py.globals.get('trinh_duyet');
    const formPy = form ? py.toPy(form) : null;
    const kq = td.goi(cach, '/api/' + duongDan, json, formPy);
    const [ma, tieuDe, noiDung] = kq.toJs({ dict_converter: Object.fromEntries });
    kq.destroy();
    if (formPy) formPy.destroy();
    if (cach !== 'GET' || /\/tai(\?|$)|^thongbao/.test(duongDan)) await luu(false);
    if (cach === 'POST' && ma === 200 && duongDan.startsWith('dangky')) hienThu(td.thu_moi_nhat());
    return new Response(noiDung, { status: ma, headers: tieuDe });
  }

  window.fetch = (url, tuyChon = {}) => {
    if (typeof url !== 'string' || !url.startsWith('/api/')) return fetchThat(url, tuyChon);
    const viec = hang.then(() => xuLy(url.slice(5), tuyChon));
    hang = viec.catch(() => {});
    return viec;
  };

  function hienThu(thu) {
    const lienKet = (thu.match(/#\/xacthuc\/\w+/) || [])[0];
    if (!lienKet) return;
    const a = document.createElement('a');
    a.href = lienKet;
    a.textContent = 'Bấm vào đây để xác thực tài khoản';
    trangThai.replaceChildren('Email giả lập: ', a);
    thanh.scrollIntoView();
  }

  document.getElementById('demolammoi').addEventListener('click', () => {
    if (!confirm('Xóa dữ liệu demo trên trình duyệt này và tạo lại?')) return;
    const x = indexedDB.deleteDatabase('/data');
    x.onsuccess = x.onblocked = () => location.reload();
  });
})();

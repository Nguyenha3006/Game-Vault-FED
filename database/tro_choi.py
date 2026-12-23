"""Các game mini (HTML + JavaScript, chạy không cần mạng) làm tệp mẫu cho dữ liệu mô phỏng."""
import json

KHUNG = """<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TEN__</title><style>
body{font-family:"Segoe UI",sans-serif;background:#f7f5ff;color:#262238;text-align:center;margin:0;padding:24px}
.hop{max-width:520px;margin:auto;background:#fff;border-radius:18px;padding:22px;box-shadow:0 6px 20px #0001}
button{font:inherit;font-weight:700;margin:5px;padding:10px 18px;border:0;border-radius:12px;background:#6c4cf1;
color:#fff;cursor:pointer}button:disabled{opacity:.5}p{min-height:24px}
.duong{position:relative;height:52px;background:#ebe7fb;border-radius:12px;font-size:32px;text-align:left}
.duong span{position:absolute;left:0;transition:left .4s}
.luoi{display:grid;grid-template-columns:repeat(5,52px);gap:4px;justify-content:center;font-size:30px}
.luoi div{height:52px;background:#ebe7fb;border-radius:8px;line-height:52px}
</style></head><body><div class="hop"><h1>__TEN__</h1><div id="san"></div></div>
<script>
const san=document.getElementById('san');
function ve(h){san.innerHTML=h}
__MA__
</script></body></html>
"""

# câu hỏi nhiều lựa chọn: (câu hỏi, [đáp án], vị trí đáp án đúng)
TRAC_NGHIEM = """const CAU=__CAU__, DUA=__DUA__;
let i=0,diem=0;
function cau(){
  const duong=DUA?`<div class="duong"><span style="left:${diem/CAU.length*88}%">🏎️</span></div>`:'';
  if(i===CAU.length){ve(duong+`<h2>${diem===CAU.length?'🏆 Tuyệt vời!':'Hoàn thành!'}</h2><p>Đúng ${diem}/${CAU.length} câu</p><button id="lai">Chơi lại</button>`);
    document.getElementById('lai').onclick=()=>{i=0;diem=0;cau()};return}
  const [q,ds,dung]=CAU[i];
  ve(duong+`<p>Câu ${i+1}/${CAU.length} · Điểm ${diem}</p><h2>${q}</h2>`+ds.map((d,k)=>`<button data-k="${k}">${d}</button>`).join('')+'<p id="kq"></p>');
  san.querySelectorAll('button').forEach(b=>b.onclick=()=>{
    const ok=+b.dataset.k===dung;if(ok)diem++;
    san.querySelectorAll('button').forEach(x=>x.disabled=true);
    document.getElementById('kq').textContent=ok?'✅ Chính xác':'❌ Đáp án đúng: '+ds[dung];
    i++;setTimeout(cau,1100)});
}
cau();"""

ME_CUNG = """const BAN=['S..#.','.#...','...#.','#.#..','....G'];
let x=0,y=0,lenh=[];
function hinh(tin){
  let o='';BAN.forEach((d,r)=>[...d].forEach((c,k)=>o+=`<div>${r===y&&k===x?'🤖':c==='#'?'🧱':c==='G'?'⭐':''}</div>`));
  ve(`<p>Xếp lệnh cho robot tới ngôi sao rồi bấm Chạy.</p><div class="luoi">${o}</div><p>${lenh.join(' ')||'(chưa có lệnh)'}</p>`
    +['⬆️','⬇️','⬅️','➡️'].map(m=>`<button data-m="${m}">${m}</button>`).join('')
    +`<br><button id="chay">▶ Chạy</button><button id="xoa">Xóa lệnh</button><p>${tin||''}</p>`);
  san.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{lenh.push(b.dataset.m);hinh()});
  document.getElementById('xoa').onclick=()=>{lenh=[];x=y=0;hinh()};
  document.getElementById('chay').onclick=()=>{x=y=0;let n=0;
    const buoc=()=>{if(x===4&&y===4)return hinh('🏆 Tới đích với '+n+' lệnh!');
      if(n===lenh.length)return hinh('Chưa tới đích, thêm hoặc sửa lệnh nhé.');
      const [dx,dy]={'⬆️':[0,-1],'⬇️':[0,1],'⬅️':[-1,0],'➡️':[1,0]}[lenh[n++]];
      const nx=x+dx,ny=y+dy;
      if(nx<0||ny<0||nx>4||ny>4||BAN[ny][nx]==='#'){x=y=0;return hinh('💥 Đụng tường ở lệnh thứ '+n+'.')}
      x=nx;y=ny;hinh('Đang chạy…');setTimeout(buoc,300)};
    buoc()};
}
hinh();"""

MACH_DIEN = """let song=false,k=[false,false];
function hinh(){
  const sang=song?(k[0]||k[1]):(k[0]&&k[1]);
  ve(`<p>Mạch đang mắc <b>${song?'song song':'nối tiếp'}</b>. Bật công tắc để làm đèn sáng.</p>
  <div style="font-size:80px;filter:${sang?'none':'grayscale(1) opacity(.35)'}">💡</div>
  <button id="a">Công tắc 1: ${k[0]?'ĐÓNG':'MỞ'}</button><button id="b">Công tắc 2: ${k[1]?'ĐÓNG':'MỞ'}</button>
  <br><button id="c">Đổi cách mắc</button>
  <p>${sang?'Đèn sáng: dòng điện có đường đi kín.':(song?'Song song: chỉ cần một nhánh đóng.':'Nối tiếp: cần đóng cả hai.')}</p>`);
  document.getElementById('a').onclick=()=>{k[0]=!k[0];hinh()};
  document.getElementById('b').onclick=()=>{k[1]=!k[1];hinh()};
  document.getElementById('c').onclick=()=>{song=!song;k=[false,false];hinh()};
}
hinh();"""


def _trac_nghiem(cau, dua=False):
    return TRAC_NGHIEM.replace('__CAU__', json.dumps(cau, ensure_ascii=False)).replace('__DUA__', json.dumps(dua))


GAME = {
    'Đua xe phân số': _trac_nghiem([
        ('1/2 + 1/4 = ?', ['2/6', '3/4', '1/6'], 1), ('Phân số nào bằng 2/3?', ['4/6', '3/2', '2/6'], 0),
        ('3/5 − 1/5 = ?', ['2/0', '4/5', '2/5'], 2), ('Phân số nào lớn hơn?', ['3/8', '5/8'], 1),
        ('1/3 của 12 là?', ['4', '3', '6'], 0), ('2/7 × 7 = ?', ['14/49', '2', '9/7'], 1)], dua=True),
    'Mê cung thuật toán': ME_CUNG,
    'Phòng thí nghiệm mạch điện': MACH_DIEN,
    'Từ vựng phiêu lưu': _trac_nghiem([
        ('"library" nghĩa là gì?', ['thư viện', 'hiệu sách', 'phòng thí nghiệm'], 0),
        ('"Bản đồ" tiếng Anh là?', ['mat', 'map', 'mop'], 1),
        ('"bridge" nghĩa là gì?', ['dòng sông', 'con đường', 'cây cầu'], 2),
        ('Từ trái nghĩa với "easy"?', ['hard', 'soft', 'early'], 0),
        ('She ___ to school every day.', ['go', 'goes', 'going'], 1)]),
    'Thẻ bài an toàn mạng': _trac_nghiem([
        ('🃏 Tin nhắn: "Bạn trúng thưởng, bấm liên kết và nhập mật khẩu"', ['An toàn', 'Lừa đảo'], 1),
        ('🃏 Đặt mật khẩu dài, mỗi trang một mật khẩu khác nhau', ['Nên làm', 'Không nên'], 0),
        ('🃏 Người lạ xin mã OTP "để hỗ trợ"', ['Gửi ngay', 'Từ chối'], 1),
        ('🃏 Bật xác thực hai bước cho email', ['Nên làm', 'Không nên'], 0),
        ('🃏 Tải "phần mềm miễn phí" từ trang lạ', ['An toàn', 'Rủi ro'], 1)]),
    'Bản nháp của X': _trac_nghiem([
        ('Sắp đến hạn hai bài cùng lúc, em nên làm gì?', ['Lập kế hoạch', 'Đợi đến đêm cuối'], 0),
        ('Khi làm việc nhóm bị bất đồng?', ['Bỏ nhóm', 'Lắng nghe rồi bàn lại'], 1)]),
    'Game bị báo cáo': _trac_nghiem([
        ('Dùng lại hình ảnh của người khác cần làm gì?', ['Xin phép và ghi nguồn', 'Cứ dùng'], 0),
        ('Sao chép cả game của bạn rồi đăng tên mình là?', ['Bình thường', 'Vi phạm'], 1)]),
    'Đấu trường bảng cửu chương': _trac_nghiem([('6 × 7 = ?', ['42', '36', '48'], 0), ('8 × 9 = ?', ['63', '72', '81'], 1), ('7 × 7 = ?', ['45', '56', '49'], 2), ('9 × 6 = ?', ['54', '52', '56'], 0), ('8 × 4 = ?', ['28', '32', '36'], 1)], dua=True),
    'Thám tử hình học': _trac_nghiem([('Hình có 4 cạnh bằng nhau và 4 góc vuông?', ['Hình vuông', 'Hình thoi', 'Hình thang'], 0), ('Tổng ba góc của tam giác?', ['90°', '180°', '360°'], 1), ('Hình nào không có cạnh?', ['Tam giác', 'Ngũ giác', 'Hình tròn'], 2), ('Diện tích chữ nhật 3 × 5?', ['15', '16', '8'], 0)]),
    'Chợ phiên tiền Việt': _trac_nghiem([('Mua 2 quyển vở giá 8.000đ, đưa 20.000đ. Tiền thừa?', ['4.000đ', '12.000đ', '2.000đ'], 0), ('3 bút giá 5.000đ một cây hết bao nhiêu?', ['10.000đ', '15.000đ', '20.000đ'], 1), ('Đưa 50.000đ mua món 35.000đ, thừa?', ['25.000đ', '10.000đ', '15.000đ'], 2)]),
    'Biệt đội gỡ lỗi': _trac_nghiem([('Muốn lặp 5 lần mà viết lặp 4 lần là lỗi gì?', ['Lỗi logic', 'Lỗi mạng', 'Lỗi phần cứng'], 0), ('x = 2; x = x + 3. x bằng?', ['2', '5', '23'], 1), ('Vòng lặp không bao giờ dừng gọi là?', ['Lặp đôi', 'Lặp ngược', 'Lặp vô hạn'], 2), ('Bước đầu khi gặp lỗi?', ['Đọc thông báo lỗi', 'Xóa hết viết lại'], 0)]),
    'Nhà thám hiểm Internet': _trac_nghiem([('Trang lạ hỏi mật khẩu email, em làm gì?', ['Không nhập', 'Nhập cho nhanh'], 0), ('Wi-Fi công cộng có nên đăng nhập ngân hàng?', ['Nên', 'Không nên'], 1), ('Thấy tin chưa rõ nguồn?', ['Chia sẻ ngay', 'Kiểm tra trước'], 1), ('Mật khẩu nào mạnh hơn?', ['123456', 'Vo!7tr@ng-Xanh'], 1)]),
    'Vòng quanh Hệ Mặt Trời': _trac_nghiem([('Hành tinh gần Mặt Trời nhất?', ['Sao Thủy', 'Sao Kim', 'Sao Hỏa'], 0), ('Hành tinh lớn nhất?', ['Sao Thổ', 'Sao Mộc', 'Trái Đất'], 1), ('"Hành tinh đỏ" là?', ['Sao Kim', 'Sao Mộc', 'Sao Hỏa'], 2), ('Trái Đất quay quanh Mặt Trời mất khoảng?', ['365 ngày', '30 ngày', '24 giờ'], 0)], dua=True),
    'Lực và chuyển động': _trac_nghiem([('Đẩy mạnh hơn thì xe (cùng khối lượng)?', ['Tăng tốc nhanh hơn', 'Chậm lại'], 0), ('Lực kéo vật rơi xuống là?', ['Ma sát', 'Trọng lực', 'Đàn hồi'], 1), ('Đơn vị của lực?', ['Mét', 'Giây', 'Niutơn'], 2), ('Ma sát thường làm vật?', ['Chậm dần', 'Nhanh dần'], 0)]),
    'English Shopping Day': _trac_nghiem([('"How much is it?" dùng để hỏi?', ['Giá tiền', 'Giờ giấc', 'Tên'], 0), ('"I would ___ a coffee."', ['likes', 'like', 'liking'], 1), ('"Receipt" nghĩa là?', ['công thức', 'thực đơn', 'hóa đơn'], 2), ('"Can I try it on?" nghĩa là?', ['Cho tôi mặc thử', 'Giảm giá được không'], 0)]),
    'Ghép thì động từ': _trac_nghiem([('Yesterday I ___ to the library.', ['go', 'went', 'gone'], 1), ('She ___ TV now.', ['is watching', 'watches', 'watched'], 0), ('They ___ here since 2020.', ['live', 'are living', 'have lived'], 2), ('Tomorrow we ___ a test.', ['will have', 'had', 'have had'], 0)]),
    'Quản lý thời gian': _trac_nghiem([('Việc gấp và quan trọng nên?', ['Làm ngay', 'Để cuối tuần'], 0), ('Chia việc lớn thành việc nhỏ giúp?', ['Rối hơn', 'Dễ bắt đầu hơn'], 1), ('Học tập trung 25 phút rồi nghỉ 5 phút gọi là?', ['Pomodoro', 'Marathon'], 0)]),
    'Sơ cứu cơ bản': _trac_nghiem([('Bị bỏng nhẹ, việc đầu tiên?', ['Xả nước mát', 'Bôi kem đánh răng'], 0), ('Chảy máu cam nên?', ['Ngửa đầu ra sau', 'Hơi cúi đầu, bóp cánh mũi'], 1), ('Số gọi cấp cứu y tế ở Việt Nam?', ['115', '113', '114'], 0)]),
    'Thiết kế luật chơi': _trac_nghiem([('Yếu tố nào cho người chơi biết cần đạt gì?', ['Mục tiêu', 'Màu nền'], 0), ('Phản hồi trong game học tập giúp?', ['Người học biết đúng sai', 'Tải nhanh hơn'], 0), ('Độ khó nên?', ['Tăng dần', 'Khó nhất ngay đầu'], 0), ('Game học tập phải gắn với?', ['Mục tiêu học tập', 'Quảng cáo'], 0)]),
}


def trang_game(ten):
    """Nội dung index.html của game mẫu; tên lạ thì trả về None."""
    ma = GAME.get(ten)
    return KHUNG.replace('__TEN__', ten).replace('__MA__', ma) if ma else None

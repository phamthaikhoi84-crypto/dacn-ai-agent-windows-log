"""Các hàm vẽ HTML cho giao diện (giao_dien.py gọi). File này KHÔNG tính lại kết quả, chỉ trình bày bao_cao.json.

Quy tắc: mọi chữ lấy từ log hoặc từ SLM đều đi qua e() (html.escape) trước khi ghép vào HTML. Nội dung log do kẻ
tấn công viết ra được (tên file, dòng lệnh), không escape thì một dòng lệnh chứa thẻ <script> sẽ chạy trong trình duyệt.
"""
import json
import re
import time
from datetime import datetime
from html import escape

# giai đoạn -> các kỹ thuật (cùng thứ tự với chuoi_tan_cong.GIAI_DOAN)
TUYEN = [
    ("Đưa công cụ vào", [("T1105", "Tải công cụ về máy")]),
    ("Thực thi", [("T1059.001", "Chạy PowerShell ẩn")]),
    ("Bám trụ", [("T1053.005", "Tạo tác vụ hẹn giờ"), ("T1547.001", "Ghi khóa Run"), ("T1136.001", "Tạo tài khoản mới")]),
    ("Lấy mật khẩu", [("T1003.001", "Đọc bộ nhớ LSASS")]),
    ("Lan sang máy khác", [("T1021.001", "Điều khiển qua RDP")]),
    ("Xóa dấu vết", [("T1070.001", "Xóa nhật ký Windows")]),
]
TEN = {ma: ten for _, ds in TUYEN for ma, ten in ds}
KET_QUA = {"BINH_THUONG": "Bình thường", "CHUA_XAC_NHAN": "Chưa xác nhận", "KET_LUAN": "Kết luận tấn công",
           "LOI_SLM": "SLM lỗi"}
LY_DO_CHUA = {"HET_LUOT": "hết lượt điều tra", "SLM_BINH_THUONG": "SLM cho là bình thường"}


def e(x):
    return escape(str(x if x is not None else ""))


def so_vn(x, le=3):
    """Số kiểu Việt Nam: dấu phẩy thập phân, dấu chấm hàng nghìn."""
    if x is None:
        return "–"
    if isinstance(x, int):
        return f"{x:,}".replace(",", ".")
    return f"{x:.{le}f}".replace(".", ",")


def khung(noi_dung, the=False):
    """Bọc nội dung để nhận kiểu chữ chung. the=True: đặt trên một tấm nền có viền."""
    return f'<div class="tt{" the" if the else ""}">{noi_dung}</div>'


def hinh(ten, lop=""):
    """Ảnh 3D trong src/static/hinh. Ảnh chỉ để trang trí nên alt để trống."""
    return f'<img class="{lop}" src="/app/static/hinh/{ten}.webp" alt="">'


def muc(ten, duoi=""):
    return f'<h2 class="muc">{e(ten)}</h2>' + (f'<p class="duoi-muc">{e(duoi)}</p>' if duoi else "")


def _gio(s):
    return datetime.fromisoformat(s) if s else None


# ---------------------------------------------------------------- đầu trang kết quả
def phan_quyet(d, chuoi=None):
    tk, ch = d.get("tong_ket", {}), d.get("cau_hinh", {})
    tong, tan_cong, chua = tk.get("so_phien_da_xet", 0), tk.get("KET_LUAN", 0), tk.get("CHUA_XAC_NHAN", 0)
    if tan_cong:
        dau = f"{tan_cong} trong {so_vn(tong)} phiên có dấu hiệu tấn công"
        ma = sorted({p["ma"] for p in d["phien"] if p["ket_qua"] == "KET_LUAN"})
        tom = "Đã kết luận: " + ", ".join(f"{m} ({TEN.get(m, '')})" for m in ma) + "."
    elif chua:
        dau, tom = f"{chua} phiên cần người xem lại", "Agent thấy nghi vấn nhưng không đủ bằng chứng để kết luận."
    elif tk.get("LOI_SLM"):
        dau, tom = f"{tk['LOI_SLM']} phiên chưa điều tra xong", "Agent thấy nghi vấn nhưng chưa có câu trả lời của SLM."
    elif not tong:
        dau, tom = "Không có phiên nào để xét", "File này không có sự kiện mà agent đọc được. Agent cần log Sysmon xuất ra dạng .evtx."
    else:
        dau, tom = "Không thấy phiên tấn công nào", "Agent chỉ tìm 8 kỹ thuật ở tuyến bên dưới và vẫn có thể bỏ sót."
    if tan_cong and chua:
        tom += f" Còn {chua} phiên chưa xác nhận."
    if chuoi:
        tom += f" Xét tiếp phần log sau mỗi kết luận thì ra chuỗi {len(chuoi)} bước, {len({b['ma'] for b in chuoi})} kỹ thuật."
    if tk.get("LOI_SLM"):
        tom += f" Có {tk['LOI_SLM']} phiên không hỏi được SLM, kiểm tra Ollama rồi quét lại."
    che_do = {"khong_slm": "Không SLM", "dieu_tra": "Vòng lặp điều tra", "hoi_mot_lan": "Hỏi SLM một lần"}
    tep = ", ".join(re.sub(r"^\d+_", "", re.split(r"[\\/]", p)[-1]) for p in d.get("log", []))
    dong = [("File", tep), ("Sự kiện", so_vn(d.get("tong_su_kien", 0))), ("Chế độ", che_do.get(ch.get("che_do"), "?"))]
    if ch.get("model"):
        dong.append(("Mô hình", ch["model"].replace(":latest", "")))
    dong.append(("Ngưỡng điểm", so_vn(ch.get("nguong"), 2).rstrip("0")))
    # nền có vạch đỏ chỉ dùng khi thật sự có kết luận tấn công
    return (f'<div class="phan{"" if tan_cong else " yen"}"><div><h1>{e(dau)}</h1><p class="tom">{e(tom)}</p></div><dl>'
            + "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in dong) + "</dl></div>")


# ---------------------------------------------------------------- tuyến tấn công
def tuyen_tan_cong(phien, chuoi=None):
    """8 kỹ thuật theo giai đoạn. Đỏ: đã kết luận. Viền vàng: phiên có đủ dấu vết nhưng agent không kết luận mã đó."""
    trang = {}
    for p in phien:
        for ma, v in (p.get("dau_vet") or {}).items():
            if v.get("du"):
                trang.setdefault(ma, ("dau", f"có dấu vết ở phiên\u00a0{p['so']}"))
    for p in phien:
        if p.get("ket_qua") == "KET_LUAN":
            trang[p["ma"]] = ("ket", f"kết luận ở phiên\u00a0{p['so']}")
    for i, b in enumerate(chuoi or [], 1):
        cu = trang.get(b["ma"])
        chu = f"bước {i}, {b['gio']}"
        trang[b["ma"]] = ("ket", cu[1] + f" và bước {i}, {b['gio']}" if cu and cu[1].startswith("bước") else chu)
    h = []
    for gd, ds in TUYEN:
        o = "".join(f'<div class="kt {trang.get(ma, ("",))[0]}">'
                    + hinh(ma.replace(".", "_") + ("-bat" if trang.get(ma, ("",))[0] == "ket" else "-tat")) + f'<b>{ma}</b>{e(ten)}'
                    + (f'<span class="tr">{e(trang[ma][1])}</span>' if ma in trang else "") + "</div>" for ma, ten in ds)
        h.append(f'<div class="gd"><p>{e(gd)}</p><div class="day">{o}</div></div>')
    return f'<div class="tuyen">{"".join(h)}</div>'


# ---------------------------------------------------------------- các phiên trên trục thời gian
def truc_thoi_gian(phien, chon=None, toi_da=14):
    ds = [p for p in phien if p.get("bat_dau")]
    if not ds:
        return ""
    dau, cuoi = min(_gio(p["bat_dau"]) for p in ds), max(_gio(p["ket_thuc"]) for p in ds)
    dai = max((cuoi - dau).total_seconds(), 1)
    hien = ds if len(ds) <= toi_da else [p for p in ds if p["ket_qua"] != "BINH_THUONG"][:toi_da]
    h = []
    for p in hien:
        a, b = _gio(p["bat_dau"]), _gio(p["ket_thuc"])
        trai = min(100 * (a - dau).total_seconds() / dai, 99)
        rong = min(100 * (b - a).total_seconds() / dai, 100 - trai)
        kq = KET_QUA.get(p["ket_qua"], p["ket_qua"])
        ten = f'<b style="color:var(--do)">{e(p["ma"])}</b>' if p["ket_qua"] == "KET_LUAN" else f'<span class="mo">{e(kq)}</span>'
        h.append(f'<div class="hang{" chon" if p["so"] == chon else ""}"><span>Phiên {p["so"]}</span>'
                 f'<span class="ray"><i class="{e(p["ket_qua"])}" style="left:{trai:.2f}%;width:{rong:.2f}%" '
                 f'title="{e(p["so_su_kien"])} sự kiện"></i></span><span>{ten}</span></div>')
    dang = "%H:%M:%S" if dai < 86400 else "%d/%m %H:%M"
    an = len(ds) - len(hien)
    return (f'<div class="truc">{"".join(h)}</div><div class="gio"><span>{dau:{dang}}</span><span>{cuoi:{dang}} (UTC)</span></div>'
            + (f'<p class="mo">Không vẽ {so_vn(an)} phiên còn lại để dễ nhìn.</p>' if an else ""))


# ---------------------------------------------------------------- sáu bước của một phiên
def sau_buoc(p, canh_bao_bat=False):
    dung, kl = p.get("buoc_dung", 2), p["ket_qua"] == "KET_LUAN"
    dv = p.get("dau_vet") or {}
    du = [m for m, v in dv.items() if v.get("du")]
    dt = p.get("dieu_tra")
    b4 = f"{dt['so_luot']} lượt, {so_vn(float(dt['giay']), 1)} giây" if dt else (
        "không hỏi SLM, chọn mã điểm cao nhất có đủ dấu vết" if (p.get("buoc_4") or {}).get("cach") == "khong_slm" else "hỏi SLM một lần")
    noi = [
        ("Gom phiên", "Python", f"{p['so_su_kien']} sự kiện, {p.get('so_cay_tien_trinh', 1)} cây tiến trình"),
        ("So khớp chuỗi", "Python", f"điểm cao nhất {so_vn(float(p.get('diem_cao_nhat') or 0))}"),
        ("Tìm dấu vết", "Python, DuckDB", ("đủ: " + ", ".join(du)) if du else "không mã nào đủ"),
        ("Điều tra", "SLM chọn, Python chạy" if dt else "Python", b4),
        ("Kiểm chứng", "Python", f"nhận {p['ma']}" if kl else LY_DO_CHUA.get(p.get("ma"), "không nhận kết luận nào")),
        ("Viết cảnh báo", "SLM", "đã viết, không đổi kết luận" if p.get("canh_bao") else "không bật"),
    ]
    h = []
    for i, (ten, ai, nd) in enumerate(noi, 1):
        if i == 6:
            lop = "dat" if p.get("canh_bao") else "chua"
        elif i > dung:
            lop, nd = "chua", "không chạy tới"
        elif i == dung:
            lop = "dich" if kl else "dung"
        else:
            lop = "dat"
        if i == 2 and dung == 2:
            nd += ", dưới ngưỡng nên dừng"
        h.append(f'<div class="{lop}"><b>{i}. {e(ten)}</b><span class="ai">{e(ai)}</span>{e(nd)}</div>')
    return f'<div class="buoc">{"".join(h)}</div>'


SAU_BUOC = [("Gom phiên", "Python", "cùng máy, cùng đăng nhập"), ("So khớp chuỗi", "Python", "tối đa 3 ứng viên"),
            ("Tìm dấu vết", "Python", "truy vấn DuckDB"), ("Điều tra", "SLM", "tối đa 6 lượt, có thể tắt"),
            ("Kiểm chứng", "Python", "có quyền từ chối"), ("Viết cảnh báo", "SLM", "không đổi kết luận")]


def day_sau_buoc(dang=None, bo_qua=()):
    """Sáu bước dạng dây chuyền. dang: số bước đang chạy (None: chỉ giới thiệu). bo_qua: các bước không chạy ở chế độ này."""
    h = []
    for i, (ten, ai, nd) in enumerate(SAU_BUOC, 1):
        lop = "" if dang is None else "tat" if i in bo_qua else "xong" if i < dang else "dang" if i == dang else "cho"
        chu = {"tat": "không bật", "xong": "xong", "dang": "đang chạy", "cho": "chờ"}.get(lop, nd)
        h.append(f'<div class="{lop}">{hinh(f"buoc-{i}")}<b>{i}. {e(ten)}</b><span class="ai">{ai}</span><span class="nd">{e(chu)}</span></div>')
    return f'<div class="day6">{"".join(h)}</div>'


def diem_ung_vien(p, nguong=0.5):
    dv = p.get("dau_vet") or {}
    h = []
    for u in p.get("ung_vien") or []:
        v = dv.get(u["ma"])
        tt = ("đủ dấu vết" if v.get("du") else "thiếu dấu vết") if v else "dưới ngưỡng"
        h.append(f'<div class="diem"><b>{e(u["ma"])}</b><span class="o"><i class="{"qua" if u["diem"] >= nguong else ""}" '
                 f'style="width:{100 * u["diem"]:.1f}%"></i><u style="left:{100 * nguong:.0f}%"></u></span>'
                 f'<span>{so_vn(float(u["diem"]))}</span><span class="mo">{tt}</span></div>')
    return "".join(h) or '<p class="mo">Không đoạn nào của phiên giống mẫu tấn công đã học.</p>'


# ---------------------------------------------------------------- hai cột SLM / Python
def loai_luot(luot):
    """Xếp một lượt vào một loại, dựa vào câu trả lời của công cụ. Trả về (lớp CSS, chữ hiện ra)."""
    kq, hd = luot.get("ket_qua") or "", luot.get("hanh_dong")
    if kq.startswith("KẾT LUẬN BỊ TỪ CHỐI"):
        return "tuchoi", "Bị từ chối"
    if kq.startswith("CHƯA CHẤP NHẬN"):
        return "lap", "Bị hỏi lại"
    if "bị KHÓA từ giờ" in kq:
        return "lap", "Gọi lặp và bị khóa"
    if re.match(r"(JSON không hợp lệ|Lỗi tham số|Thiếu tham số|Không có hành động|ket_luan thiếu|Mã ')", kq):
        return "tuchoi", "Gọi sai"
    if hd == "ket_luan":
        return "nhan1", "Được nhận"
    if kq.rstrip().endswith("Không có dòng mới."):
        return "trong", "Gọi đúng nhưng không có tin mới"
    return "dung1", "Gọi đúng"


def goi_ham(luot):
    ts = luot.get("tham_so") or {}
    can = {"tra_event_id": ["id"], "tra_mitre": ["ma"], "lay_log_quanh": ["thoi_diem", "phut"], "kiem_dau_vet": ["ma"],
           "ket_luan": ["ma", "bang_chung"]}.get(luot.get("hanh_dong"), list(ts))
    return f"{luot.get('hanh_dong')}(" + ", ".join(f"{k}={json.dumps(ts[k], ensure_ascii=False)}" for k in can if k in ts) + ")"


def hai_cot(cac_luot, moi_nhat=False, dang_cho=None):
    h = ['<div class="hai"><div class="dau2"><div></div><div>SLM đề xuất</div><div>Python kiểm tra và trả lời</div></div>']
    for i, l in enumerate(cac_luot):
        lop, nhan = loai_luot(l) if l.get("ket_qua") else ("trong", "Đang chạy")
        moi = " moi" if moi_nhat and i == len(cac_luot) - 1 else ""
        h.append(f'<div class="luot {lop}{moi}"><div class="so">{e(l.get("luot"))}<small>{so_vn(float(l.get("giay") or 0), 0)} giây</small></div>'
                 f'<div class="slm"><span class="goi">{e(goi_ham(l))}</span><p class="nghi">{e(l.get("giai_thich"))}</p></div>'
                 f'<div class="py"><span class="nhan">{nhan}</span><pre>{e(l.get("ket_qua"))}</pre></div></div>')
    if dang_cho:
        h.append(f'<div class="luot doi"><div class="so">{e(dang_cho)}</div><div class="slm"><span class="nghi">SLM đang suy nghĩ</span>'
                 '<i class="vach" style="width:72%"></i><i class="vach" style="width:88%"></i><i class="vach" style="width:54%"></i></div>'
                 '<div class="py"><span class="nhan">Python chờ đề xuất</span><i class="vach" style="width:64%"></i>'
                 '<i class="vach" style="width:40%"></i></div></div>')
    return "".join(h) + "</div>"


def dem_luot(cac_luot):
    dem = {}
    for l in cac_luot:
        n = loai_luot(l)[1].lower()
        dem[n] = dem.get(n, 0) + 1
    return f"{len(cac_luot)} lượt: " + ", ".join(f"{v} {k}" for k, v in dem.items()) + "."


# ---------------------------------------------------------------- bằng chứng, cảnh báo
def dong_bang_chung(cac_dong):
    h = []
    for d in cac_dong:
        m = re.match(r"(?:(L\d+): )?(\d\d:\d\d:\d\d(?:\.\d+)?) \[(\d+)\] (.*)", str(d), re.S)
        if m:
            h.append(f'<div class="log"><span>{e(m[1] or "")} {e(m[2])}</span><span class="eid">Event {e(m[3])}</span>'
                     f'<span class="nd">{e(m[4])}</span></div>')
        else:
            h.append(f'<div class="log"><span class="nd">{e(d)}</span></div>')
    return "".join(h)


def canh_bao(c):
    if c.get("loi"):
        return f'<div class="bao"><h3>{e(c["ma"])}</h3><p>SLM không viết được lời giải thích: {e(c["loi"])}. Kết luận vẫn giữ nguyên.</p></div>'
    return (f'<div class="bao"><h3>{e(c["ma"])}, {e(TEN.get(c["ma"], c.get("ten")))}</h3><p>{e(c.get("giai_thich"))}</p>'
            f'<p><b>Nên làm:</b> {e(c.get("de_xuat"))}</p><p class="luu">Đoạn này do SLM viết sau khi đã có kết luận. '
            f'Hãy đối chiếu với các dòng log bằng chứng trước khi dùng.</p></div>')


# ---------------------------------------------------------------- đọc tiến trình khi agent đang chạy
class DocTienTrinh:
    """Đọc từng dòng agent.py in ra để vẽ trực tiếp. Chỉ phục vụ hiển thị; kết quả chính thức lấy từ bao_cao.json."""

    def __init__(self, dung_slm=False, canh_bao=False, toi_da=6):
        self.phien, self.luot, self.trang_thai = None, [], "Đang đọc file log"
        self.dung_slm, self.toi_da = dung_slm, toi_da
        self.bo_qua = () if dung_slm and canh_bao else (6,) if dung_slm else (4, 6)
        self.buoc, self.so_su_kien, self.so_phien, self.nhat_ky, self.luc_dau = 1, None, None, [], time.monotonic()

    def them(self, dong):
        dong = dong.rstrip("\n")
        if dong.strip() and not dong.startswith("==="):
            self.nhat_ky = (self.nhat_ky + [dong[:190]])[-11:]
        if m := re.match(r"\[(?:2-)?([3-6])\]", dong):
            self.buoc = int(m[1])
        if m := re.match(r"Đã nạp (\d+) sự kiện, gom được (\d+) phiên", dong):
            self.so_su_kien, self.so_phien, self.buoc = int(m[1]), int(m[2]), 2
            self.trang_thai = f"Đã gom {so_vn(int(m[1]))} sự kiện thành {so_vn(int(m[2]))} phiên, đang so khớp chuỗi"
        elif m := re.match(r"PHIÊN #(\d+) \| máy (.*?) \|", dong):
            self.phien, self.luot, self.buoc = m[1], [], 2
            self.trang_thai = f"Đang xét phiên {m[1]} trên máy {m[2]}"
        elif m := re.match(r"\s+-- Lượt (\d+)/(\d+) \(([\d.]+) giây", dong):
            self.luot.append({"luot": int(m[1]), "giay": float(m[3]), "hanh_dong": "", "tham_so": {}, "giai_thich": "", "ket_qua": ""})
            self.trang_thai = f"Phiên {self.phien}: xong lượt {m[1]} trên tối đa {m[2]}"
        elif self.luot and (m := re.match(r"\s+SLM nghĩ: (.*)", dong)):
            self.luot[-1]["giai_thich"] = m[1]
        elif self.luot and (m := re.match(r"\s+Hành động: (\w+)\((.*)\)$", dong)):
            self.luot[-1]["hanh_dong"] = m[1]
            for k, v in re.findall(r"(\w+)=(\[.*?\]|\".*?\"|[^,]+)", m[2]):
                try:
                    self.luot[-1]["tham_so"][k] = json.loads(v)
                except ValueError:
                    self.luot[-1]["tham_so"][k] = v
        elif self.luot and (m := re.match(r"\s+Kết quả: (.*)", dong)):
            self.luot[-1]["ket_qua"] = m[1]
        elif self.luot and self.luot[-1]["ket_qua"] and dong.startswith(" " * 16):
            self.luot[-1]["ket_qua"] += "\n" + dong[16:]
        elif dong.startswith("[6]"):
            self.trang_thai = f"Phiên {self.phien}: đã kết luận, SLM đang viết cảnh báo"

    def dau_hieu(self):
        """Đổi khi có gì đáng vẽ lại: trạng thái mới, lượt mới, hoặc lượt cuối có thêm chữ."""
        return self.trang_thai, self.buoc, len(self.luot), len(self.luot[-1]["ket_qua"]) if self.luot else 0

    def ve_dau(self):
        """Băng đầu trang: đang làm gì, đã chạy bao lâu, đã đọc bao nhiêu. Đồng hồ chạy bằng CSS nên không cần vẽ lại mỗi giây."""
        o = [f'<div><b class="dong-ho" style="--tre:-{time.monotonic() - self.luc_dau:.1f}s"></b><span>đã chạy</span></div>',
             f'<div><b>{so_vn(self.so_su_kien) if self.so_su_kien is not None else "…"}</b><span>sự kiện</span></div>',
             f'<div><b>{so_vn(self.so_phien) if self.so_phien is not None else "…"}</b><span>phiên</span></div>']
        if self.dung_slm:
            cham = "".join(f'<i class="{loai_luot(self.luot[i])[0] if i < len(self.luot) and self.luot[i]["ket_qua"] else ""}'
                           f'{" nay" if i == len(self.luot) and self.buoc == 4 else ""}"></i>' for i in range(self.toi_da))
            o.append(f'<div><b class="cham">{cham}</b><span>lượt điều tra</span></div>')
        return khung(f'<div class="dang-chay"><h1>{e(self.trang_thai)}</h1><div class="so-lieu">{"".join(o)}</div></div>')

    def ve_buoc(self):
        return khung(day_sau_buoc(self.buoc, self.bo_qua), the=True)

    def ve_than(self):
        if self.luot or (self.dung_slm and self.buoc == 4):
            con = len(self.luot) + 1 if self.buoc == 4 and len(self.luot) < self.toi_da else None
            return khung(muc("SLM và Python đang trao đổi", "Lượt nào xong thì hiện ngay, không phải chờ hết phiên.")
                         + hai_cot(self.luot, moi_nhat=True, dang_cho=con), the=True)
        dong = "".join(f"<div>{e(d)}</div>" for d in self.nhat_ky) or "<div>Đang mở agent...</div>"
        return khung(muc("Agent đang làm gì", "Các dòng agent vừa in ra.") + f'<div class="may-in">{dong}</div>', the=True)


def doc_chuoi(chu):
    """Đọc phần chuỗi mà chuoi_tan_cong.py in ra: [{ma, gio, gd, lan}]. File đó in giờ máy, ở đây đổi về UTC cho khớp log."""
    lech = datetime.now().astimezone().utcoffset()
    utc = lambda g: f"{datetime.strptime(g, '%H:%M:%S').replace(year=2000) - lech:%H:%M:%S}"
    return [{"ma": m[3], "gio": utc(m[1]), "gd": m[2].strip(), "lan": int(m[4] or 1)} for m in re.finditer(
        r"^\s+\d+\. (\d\d:\d\d:\d\d)\s+\[\d+ (.*?)\]\s+(T\d{4}(?:\.\d{3})?)[^\n]*?(?:\(x(\d+)\))?\s*$", chu, re.M)]


def bang_chuoi(chuoi):
    h = "".join(f'<tr><td>{i}</td><td class="may">{e(b["gio"])}</td><td>{e(b["gd"])}</td><td><b>{e(b["ma"])}</b> {e(TEN.get(b["ma"]))}</td>'
                f'<td class="n">{b["lan"]}</td></tr>' for i, b in enumerate(chuoi, 1))
    return ('<table class="bang"><tr><th>Bước</th><th>Giờ UTC</th><th>Giai đoạn</th><th>Kỹ thuật</th>'
            f'<th class="n">Số lần thấy</th></tr>{h}</table>')

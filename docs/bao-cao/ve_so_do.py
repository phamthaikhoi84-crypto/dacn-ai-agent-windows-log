"""Vẽ bốn sơ đồ UML của Chương III thành ảnh PNG nền trắng, chữ đen, cỡ chữ 11 pt khi in rộng 16 cm.
Cần playwright (chromium). Chạy: python ve_so_do.py <thư mục ra>"""
import sys
from html import escape
from pathlib import Path

W, CO, DONG = 454, 11, 13.5            # rộng 16 cm = 454 pt; cỡ chữ; khoảng cách dòng


class Hinh:
    def __init__(self, cao):
        self.cao, self.o = cao, []

    def chu(self, x, y, s, neo="middle", dam=False, ng=False, nen=False):
        ds = s.split("\n")
        y0 = y - (len(ds) - 1) * DONG / 2 + CO * 0.34
        if nen:
            rong = max(len(d) for d in ds) * 5.0 + 4
            self.o.append(f'<rect x="{x - rong / 2 if neo == "middle" else x - 2}" y="{y - len(ds) * DONG / 2}" width="{rong}" height="{len(ds) * DONG}" fill="#fff"/>')
        for i, d in enumerate(ds):
            self.o.append(f'<text x="{x}" y="{y0 + i * DONG:.1f}" text-anchor="{neo}"{" font-weight=\'700\'" if dam else ""}'
                          f'{" font-style=\'italic\'" if ng else ""}>{escape(d)}</text>')

    def hop(self, x, y, w, h, s, r=3, dam=False, nen="#fff", net=1, dut=False):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{nen}" stroke="#000" stroke-width="{net}"'
                      f'{" stroke-dasharray=\'4 3\'" if dut else ""}/>')
        self.chu(x + w / 2, y + h / 2, s, dam=dam)

    def elip(self, x, y, w, h, s):
        self.o.append(f'<ellipse cx="{x + w / 2}" cy="{y + h / 2}" rx="{w / 2}" ry="{h / 2}" fill="#fff" stroke="#000"/>')
        self.chu(x + w / 2, y + h / 2, s)

    def thoi(self, x, y, w, h, s):
        self.o.append(f'<polygon points="{x},{y - h / 2} {x + w / 2},{y} {x},{y + h / 2} {x - w / 2},{y}" fill="#fff" stroke="#000"/>')
        self.chu(x, y, s)

    def tru(self, x, y, w, h, s):
        self.o.append(f'<path d="M{x},{y + 6} v{h - 12} a{w / 2},6 0 0 0 {w},0 v-{h - 12}" fill="#fff" stroke="#000"/>'
                      f'<ellipse cx="{x + w / 2}" cy="{y + 6}" rx="{w / 2}" ry="6" fill="#fff" stroke="#000"/>')
        self.chu(x + w / 2, y + h / 2 + 4, s)

    def day(self, *diem, mui=True, dut=False, ho=False):
        self.o.append(f'<polyline points="{" ".join(f"{a},{b}" for a, b in diem)}" fill="none" stroke="#000"'
                      f'{" stroke-dasharray=\'4 3\'" if dut else ""}{" marker-end=\'url(#" + ("ho" if ho else "dac") + ")\'" if mui else ""}/>')

    def nguoi(self, x, y, s):
        self.o.append(f'<g fill="none" stroke="#000"><circle cx="{x}" cy="{y}" r="7"/><path d="M{x},{y + 7} v18 M{x - 12},{y + 14} h24 M{x},{y + 25} l-9,14 M{x},{y + 25} l9,14"/></g>')
        self.chu(x, y - 27, s)

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.cao}" width="{W}pt" height="{self.cao}pt" '
                f'font-family="Times New Roman, Liberation Serif" font-size="{CO}"><defs>'
                '<marker id="dac" markerWidth="8" markerHeight="8" refX="7" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 z"/></marker>'
                '<marker id="ho" markerWidth="9" markerHeight="9" refX="7.5" refY="4" orient="auto"><path d="M0,0 L7.5,4 L0,8" fill="none" stroke="#000"/></marker>'
                f'</defs><rect width="{W}" height="{self.cao}" fill="#fff"/>{"".join(self.o)}</svg>')


def ca_su_dung():
    h = Hinh(440)
    h.o.append('<rect x="78" y="6" width="292" height="428" fill="#fff" stroke="#000"/>')
    h.chu(224, 19, "AI Agent phát hiện mối đe dọa trên log Windows", dam=True)
    ten = ["Theo dõi trực tiếp\nmáy đang chạy", "Quét file log", "Phát lại log\ntheo thời gian", "Xem báo cáo\nkèm bằng chứng",
           "Đo trên bộ thử\nvà so với Sigma", "Học mẫu chuỗi\nhành vi", "Fine-tune SLM"]
    y = [34 + i * 57 for i in range(7)]
    for t, a in zip(ten, y):
        h.elip(88, a, 122, 42, t)
    h.nguoi(30, 92, "Chuyên viên\nSOC")
    h.nguoi(30, 312, "Nhóm\nphát triển")
    for i in range(4):
        h.day((46, 112), (88, y[i] + 21), mui=False)
    for i in range(4, 7):
        h.day((46, 332), (88, y[i] + 21), mui=False)
    h.elip(256, 84, 106, 40, "Nối chuỗi\ntấn công")
    h.elip(256, 176, 106, 46, "Phát hiện\nkỹ thuật (6 bước)")
    h.elip(256, 292, 106, 40, "Điều tra\nbằng SLM")
    h.hop(384, 34, 68, 42, "Windows\nvà Sysmon")
    h.hop(384, 292, 68, 40, "Ollama")
    h.day((210, 55), (384, 55), mui=False)
    h.day((362, 312), (384, 312), mui=False)
    h.day((258, 98), (203, 70), dut=True, ho=True)
    h.chu(256, 72, "«extend»", ng=True, nen=True)
    for i, d in ((1, (262, 185)), (2, (256, 196)), (4, (270, 217))):
        h.day((210 if i != 4 else 206, y[i] + (21 if i != 4 else 14)), d, dut=True, ho=True)
    h.chu(233, 157, "«include»", ng=True, nen=True)
    h.chu(238, 240, "«include»", ng=True, nen=True)
    h.day((309, 292), (309, 223), dut=True, ho=True)
    h.chu(320, 258, "«extend»", ng=True, nen=True)
    return h


def hoat_dong():
    h = Hinh(622)
    x = 190
    h.o.append(f'<circle cx="{x}" cy="10" r="7"/>')
    b = lambda y, s, cao=30, dam=False: h.hop(x - 118, y, 236, cao, s, r=8, dam=dam)
    b(32, "Đọc log vào bảng sự kiện (DuckDB)", 26)
    b(76, "1. Gom sự kiện thành phiên", 26)
    b(120, "2. So khớp chuỗi hành vi với mẫu đã học\nLấy tối đa 3 kỹ thuật làm ứng viên", 36)
    h.thoi(x, 191, 150, 40, "Điểm từ 0,5 trở lên?")
    b(231, "3. Tìm dấu vết bắt buộc của ứng viên", 26)
    h.thoi(x, 292, 150, 40, "Có mã đủ dấu vết?")
    b(334, "4. Điều tra: SLM chọn công cụ, Python chạy\nTối đa 6 lượt", 36)
    b(390, "5. Python kiểm chứng kết luận", 26)
    h.thoi(x, 450, 150, 40, "Đạt cả ba điều kiện?")
    b(492, "KẾT LUẬN tấn công", 26, dam=True)
    b(536, "6. SLM viết cảnh báo (nếu bật)", 26)
    b(580, "Ghi kết quả của phiên vào báo cáo", 26)
    for a, c in ((17, 32), (58, 76), (102, 120), (156, 171), (211, 231), (257, 272), (312, 334), (370, 390), (416, 430), (470, 492), (518, 536), (562, 580)):
        h.day((x, a), (x, c))
    for y, s in ((221, "có"), (322, "có"), (481, "có")):
        h.chu(x + 8, y, s, neo="start", ng=True)
    h.hop(344, 176, 106, 30, "BÌNH THƯỜNG", dam=True)
    h.hop(344, 277, 106, 30, "CHƯA XÁC NHẬN", dam=True)
    h.hop(344, 435, 106, 30, "CHƯA XÁC NHẬN", dam=True)
    for y, s in ((191, "không"), (292, "không"), (450, "không,\nhết lượt")):
        h.day((x + 75, y), (344, y))
        h.chu(304, y - (9 if "\n" not in s else 15), s, ng=True)
    h.day((x - 75, 450), (8, 450), (8, 352), (x - 118, 352))
    h.chu(40, 400, "không,\ncòn lượt:\ntrả lý do\ncho SLM", ng=True, nen=True)
    h.day((452, 191), (452, 593), (308, 593))
    h.day((450, 191), (452, 191), mui=False)
    h.day((450, 292), (452, 292), mui=False)
    h.day((450, 450), (452, 450), mui=False)
    h.o.append(f'<circle cx="{x}" cy="614" r="7" fill="#fff" stroke="#000"/><circle cx="{x}" cy="614" r="4"/>')
    return h


def tuan_tu():
    h = Hinh(548)
    X = [40, 136, 232, 328, 418]
    for x, s in zip(X, ["Agent", "Vòng lặp\nđiều tra", "SLM\n(Ollama)", "Công cụ\n(Python)", "DuckDB"]):
        h.hop(x - 35, 2, 70, 34, s, dam=True)
        h.day((x, 36), (x, 544), mui=False, dut=True)
    def nhan(a, b, y, s, ve=False):
        h.day((X[a], y), (X[b], y), dut=ve, ho=ve)
        h.chu((X[a] + X[b]) / 2, y - 5 - DONG / 2 * (s.count("\n") + 1), s, nen=True)
    nhan(0, 1, 76, "phiên,\nứng viên")
    h.o.append('<rect x="84" y="88" width="366" height="386" fill="none" stroke="#000"/><path d="M84,88 h44 v12 l-7,7 h-37 z" fill="#fff" stroke="#000"/>')
    h.chu(104, 98, "loop", dam=True)
    h.chu(134, 98, "[tối đa 6 lượt]", neo="start", nen=True)
    nhan(1, 2, 142, "dòng log,\nkhuôn JSON")
    nhan(2, 1, 178, "một hành động", True)
    h.o.append('<rect x="94" y="190" width="350" height="276" fill="none" stroke="#000"/><path d="M94,190 h32 v12 l-7,7 h-25 z" fill="#fff" stroke="#000"/>')
    h.chu(108, 200, "alt", dam=True)
    h.chu(142, 200, "[tra cứu hoặc lấy log]", neo="start", nen=True)
    nhan(1, 3, 230, "gọi công cụ")
    nhan(3, 4, 250, "truy vấn")
    nhan(4, 3, 280, "các dòng log", True)
    nhan(3, 1, 304, "kết quả, đánh số dòng", True)
    h.day((94, 316), (444, 316), mui=False, dut=True)
    h.chu(142, 327, "[SLM gọi ket_luan]", neo="start", nen=True)
    nhan(1, 3, 356, "mã kỹ thuật, dòng bằng chứng")
    nhan(3, 4, 394, "có phải\ndấu vết?")
    nhan(4, 3, 422, "có / không", True)
    nhan(3, 1, 454, "chấp nhận, hoặc từ chối kèm lý do", True)
    nhan(1, 0, 532, "kết luận\nhoặc chưa\nxác nhận", True)
    return h


def thanh_phan():
    h = Hinh(434)
    def lop(y, cao, s, duoi=False):
        h.o.append(f'<rect x="1" y="{y}" width="452" height="{cao}" fill="#fff" stroke="#000" stroke-dasharray="4 3"/>')
        h.chu(8, y + (cao - 9 if duoi else 11), s, neo="start", dam=True)
    lop(2, 68, "Nguồn log")
    h.tru(96, 20, 120, 44, "File .evtx")
    h.tru(258, 20, 150, 44, "Kênh Sysmon và\nPowerShell 4104")
    lop(98, 66, "Cách chạy")
    for i, s in enumerate(["Giao diện web", "Dòng lệnh", "Theo dõi\ntrực tiếp", "Đo trên bộ thử"]):
        h.hop(10 + i * 111, 120, 100, 36, s)
    lop(192, 90, "Lõi phát hiện (Python)")
    ten = ["Đọc log", "Gom\nphiên", "Tìm\ndấu vết", "So khớp\nchuỗi", "Điều tra,\nkiểm chứng", "Viết\nbáo cáo"]
    for i, s in enumerate(ten):
        h.hop(8 + i * 74.4, 222, 66, 46, s)
        if i:
            h.o.append("")
    lop(338, 92, "Dữ liệu và dịch vụ chạy trên máy", True)
    h.tru(24, 352, 118, 54, "DuckDB\n(bảng sự kiện)")
    h.tru(196, 352, 84, 54, "Mẫu chuỗi")
    h.hop(296, 356, 72, 46, "Ollama\n(SLM)")
    h.tru(380, 352, 66, 54, "File\nbáo cáo")
    h.day((156, 64), (156, 98))
    h.day((300, 64), (300, 120))
    h.day((226, 164), (226, 192))
    h.day((41, 268), (60, 353))
    h.day((115, 268), (86, 352))
    h.day((190, 268), (116, 353))
    h.day((264, 268), (244, 352))
    h.day((338, 268), (333, 356))
    h.day((413, 268), (413, 352))
    h.chu(236, 304, "học trước,\nkhông đổi khi chạy", nen=True)
    h.chu(338, 304, "localhost", nen=True)
    return h


if __name__ == "__main__":
    from playwright.sync_api import sync_playwright
    ra = Path(sys.argv[1])
    ra.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for ten, ham in (("so-do-1-ca-su-dung", ca_su_dung), ("so-do-2-hoat-dong", hoat_dong), ("so-do-3-tuan-tu", tuan_tu), ("so-do-4-thanh-phan", thanh_phan)):
            h = ham()
            t = b.new_page(viewport={"width": 700, "height": 1000}, device_scale_factor=3)
            t.set_content(f'<body style="margin:0">{h.svg()}</body>')
            t.locator("svg").screenshot(path=str(ra / f"{ten}.png"))
            t.close()
        b.close()

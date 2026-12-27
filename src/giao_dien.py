"""Giao diện của agent (Streamlit). Chạy ở thư mục gốc repo:

    python -m streamlit run src\\giao_dien.py

Giao diện không phát hiện gì cả: nó gọi agent.py như gõ lệnh, đọc bao_cao.json rồi trình bày.
Phần vẽ HTML nằm ở giao_dien_ve.py, màu và phông chữ ở giao_dien.css.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

import streamlit as st

import giao_dien_ve as ve

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
MAU_BAO_CAO = ROOT / "docs" / "bao-cao-mau"
KET_QUA = ROOT / "docs" / "ket-qua"
MO_HINH_NHOM = ["phi4-mini:latest", "phi4mini-tuan8:latest", "qwen3:4b-instruct-2507-q4_K_M", "llama3.2:3b", "gemma3:4b"]
TEN_MAU = {"t1-dieu-tra": "Log T1, vòng lặp điều tra", "t1-khong-slm": "Log T1, không SLM",
           "dumpert-dieu-tra": "Log Dumpert, vòng lặp điều tra", "dumpert-khong-slm": "Log Dumpert, không SLM"}

st.set_page_config(page_title="Agent điều tra log Windows", page_icon=":material/policy:", layout="wide")
st.html(SRC / "giao_dien.css")


# ---------------------------------------------------------------- chế độ sáng, tối
# "sang" phải khớp với .streamlit/config.toml. Màu của các ô nhập, nút bấm do Streamlit vẽ; phần còn lại lấy biến CSS.
NEN = {
    "light": dict(primaryColor="#0B6FC2", backgroundColor="#F6F9FE", secondaryBackgroundColor="#EAF0F9", textColor="#101C33",
                  borderColor="#CBD5E3"),
    "dark": dict(primaryColor="#4DA3FF", backgroundColor="#0A1226", secondaryBackgroundColor="#111D3A", textColor="#E8EEFB",
                 borderColor="#2B3B62"),
}
TOI = """<style>:root{--muc:#E8EEFB;--phu:#A3B3D1;--ke:#2B3B62;--nen:#152344;--mat:#101B36;--bong:none;--xanh:#6FB4FF;
--do:#FF6474;--do-dam:#C42236;--do-nhat:#36182B;--dat:#F2BE55;--dat-nhat:#33290F;--luc:#4FD3AE;--luc-nhat:#0F3130;--thanh:#5F9BEF;
--thanh-mo:#3C5282;--sigma:#8497BC;--mo:#6F80A3;--quang:#1C3A70}</style>"""


def dang_toi() -> bool:
    return st.get_option("theme.base") == "dark"


def doi_nen():
    """Đổi màu ngay, không tải lại trang nên kết quả đang xem vẫn còn. Streamlit chưa có hàm công khai cho việc này."""
    moi = "light" if dang_toi() else "dark"
    for k, v in {"base": moi, **NEN[moi]}.items():
        st._config.set_option(f"theme.{k}", v)
    st.session_state["vua_doi_nen"] = True


if st.session_state.pop("vua_doi_nen", False):
    st.rerun()            # Streamlit gửi màu mới cho trình duyệt ở đầu lần chạy sau
if dang_toi():
    st.html(TOI)
with st.container(key="doi_nen"):
    st.button("Nền sáng" if dang_toi() else "Nền tối", icon=":material/light_mode:" if dang_toi() else ":material/dark_mode:",
              on_click=doi_nen, key="nut_doi_nen")


# ---------------------------------------------------------------- đọc dữ liệu
def doc_json(path: Path) -> dict:
    d = json.loads(path.read_text(encoding="utf-8-sig"))
    if d.get("phien_ban_dinh_dang") != 1:
        raise ValueError("File này không đúng định dạng báo cáo của agent (cần phien_ban_dinh_dang = 1).")
    if not isinstance(d.get("phien"), list):
        raise ValueError("Báo cáo không có danh sách phiên.")
    return d


@st.cache_data(ttl=15, show_spinner=False)
def mo_hinh_da_tai() -> list[str] | None:
    """Tên các mô hình Ollama đang có trên máy. None nếu Ollama chưa mở."""
    try:
        with urllib.request.urlopen("http://localhost:11434/api/tags", timeout=2) as r:
            return [m["name"] for m in json.load(r).get("models", [])]
    except (OSError, ValueError):
        return None


# ---------------------------------------------------------------- hồ sơ một lần quét (dùng chung cho 2 trang)
def hien_bao_cao(d: dict, khoa: str, chuoi: list | None = None):
    phien = d["phien"]
    st.html(ve.khung(ve.phan_quyet(d, chuoi)))
    st.html(ve.khung(ve.muc("Tuyến tấn công", "Tám kỹ thuật agent có tìm, xếp theo thứ tự kẻ tấn công thường đi.")
                     + ve.tuyen_tan_cong(phien, chuoi), the=True))
    if not phien:
        return
    if chuoi:
        st.html(ve.khung(ve.muc("Chuỗi tấn công nối được", "Agent xét tiếp phần log sau mỗi kết luận, nên một phiên dài có "
                                "thể có nhiều bước. Chuỗi chỉ nối các kết luận trên cùng một máy.") + ve.bang_chuoi(chuoi), the=True))

    can_xem = [p for p in phien if p["ket_qua"] != "BINH_THUONG"]
    with st.container(key=f"the_{khoa.replace('-', '_')}"):
        st.html(ve.khung(ve.muc("Các phiên trong log", "Một phiên là các sự kiện cùng máy, cùng lần đăng nhập, cách nhau không quá "
                                "300 giây.")))
        tat_ca = st.toggle("Chọn được cả phiên bình thường", value=not can_xem, key=f"{khoa}_tat_ca")
        ds = phien if tat_ca else can_xem
        if not ds:
            st.html(ve.khung(ve.truc_thoi_gian(phien)))
            return
        p = st.selectbox("Phiên cần xem", ds, key=f"{khoa}_phien", format_func=lambda p: (
            f"Phiên {p['so']}: {ve.KET_QUA.get(p['ket_qua'], p['ket_qua'])}" + (f" {p['ma']}" if p["ket_qua"] == "KET_LUAN" else "")
            + f", {p['so_su_kien']} sự kiện"))
        st.html(ve.khung(ve.truc_thoi_gian(phien, p["so"])))
    hien_phien(p, d.get("cau_hinh", {}))

    st.download_button("Tải báo cáo JSON", json.dumps(d, ensure_ascii=False, indent=1), "bao_cao.json", "application/json",
                       key=f"{khoa}_tai", icon=":material/download:")


def hien_phien(p: dict, cau_hinh: dict):
    st.html(ve.khung(
        ve.muc(f"Phiên {p['so']} đi tới bước nào", f"Máy {p.get('may') or 'không rõ'}, người dùng {p.get('nguoi_dung') or 'không rõ'}, "
               f"mã đăng nhập {p.get('logon_id') or 'không rõ'}, từ {str(p.get('bat_dau'))[:19]} đến {str(p.get('ket_thuc'))[11:19]} UTC.")
        + ve.sau_buoc(p), the=True))
    trai, phai = st.columns([2, 3], gap="small")
    with trai:
        st.html(ve.khung(ve.muc("Điểm giống mẫu tấn công", "Vạch đỏ là ngưỡng để đi tiếp.")
                         + ve.diem_ung_vien(p, float(cau_hinh.get("nguong") or 0.5)), the=True))
    with phai:
        st.html(ve.khung(ve.muc("Bằng chứng", "Các dòng log Python đã xác nhận.")
                         + (ve.dong_bang_chung(p["bang_chung"]) if p.get("bang_chung")
                            else '<p class="mo">Phiên này không có kết luận nên không có dòng bằng chứng.</p>'), the=True))
    if dt := p.get("dieu_tra"):
        st.html(ve.khung(ve.muc("Diễn biến điều tra", "SLM chỉ được đề xuất. Python chạy công cụ, kiểm tra và có quyền từ chối. "
                                + ve.dem_luot(dt.get("luot", []))) + ve.hai_cot(dt.get("luot", [])), the=True))
    if p.get("canh_bao"):
        st.html(ve.khung(ve.muc("Cảnh báo cho người trực") + ve.canh_bao(p["canh_bao"]), the=True))
    with st.expander("Dữ liệu gốc của phiên"):
        st.caption("Chuỗi ký hiệu hành vi (tối đa 40 ký hiệu đầu)")
        st.code("\n".join(p.get("chuoi_ky_hieu") or ["(trống)"]), language=None)
        st.json({k: p.get(k) for k in ("ly_do", "dau_vet", "buoc_4", "kiem_chung")}, expanded=False)


# ---------------------------------------------------------------- trang 1: quét log
def chay_agent(files, dung_slm: bool, model: str, so_luot: int, canh_bao: bool, nguong: float, noi_chuoi: bool, cho):
    """Lưu file tải lên, gọi agent.py, vẽ từng lượt khi agent đang in ra. Trả về (báo cáo, chuỗi)."""
    thu_muc = ROOT / "output" / "giao-dien" / datetime.now().strftime("%Y%m%d_%H%M%S")
    thu_muc.mkdir(parents=True)
    log = []
    for i, f in enumerate(files):
        dich = thu_muc / f"{i}_{Path(f.name).name}"          # chỉ lấy tên file, bỏ đường dẫn kèm theo
        dich.write_bytes(f.getvalue())
        log.append(str(dich))
    moi_truong = {**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8", "SLM_MODEL": model}
    lenh = [sys.executable, str(SRC / "agent.py"), *log, "--bao-cao", str(thu_muc / "bao_cao"),
            "--db", str(thu_muc / "agent.duckdb"), "--nguong", str(nguong)]
    if dung_slm:
        lenh += ["--dieu-tra", "--so-luot", str(so_luot), "--file-dieu-tra", str(thu_muc / "chi_tiet.txt")]
        lenh += ["--canh-bao"] if canh_bao else []
    else:
        lenh.append("--khong-slm")

    tien_trinh, dong_ra, lan_ve = ve.DocTienTrinh(dung_slm, canh_bao, so_luot), [], 0.0
    with cho.container(key="man_chay"):
        with st.container(key="bang_quet"):             # nền là hoạt cảnh tia quét, chữ vẽ đè lên nên hoạt cảnh không bị giật
            o_dau = st.empty()
        o_buoc, o_than = st.empty(), st.empty()

    def ve_lai():
        o_dau.html(tien_trinh.ve_dau())
        o_buoc.html(tien_trinh.ve_buoc())
        o_than.html(tien_trinh.ve_than())

    ve_lai()
    with open(thu_muc / "loi.txt", "w+", encoding="utf-8") as loi:
        ct = subprocess.Popen(lenh, cwd=ROOT, stdout=subprocess.PIPE, stderr=loi, text=True, encoding="utf-8",
                              errors="replace", env=moi_truong)
        try:
            for dong in ct.stdout:
                dong_ra.append(dong)
                truoc = tien_trinh.dau_hieu()
                tien_trinh.them(dong)
                # có gì mới thì vẽ; log nhiều phiên in rất nhanh nên giãn ít nhất 0,15 giây, trừ khi SLM vừa xong một lượt
                if tien_trinh.dau_hieu() != truoc and (tien_trinh.luot or time.monotonic() - lan_ve > 0.15):
                    ve_lai()
                    lan_ve = time.monotonic()
        except BaseException:                             # người dùng bấm sang chỗ khác khi đang quét: tắt agent, không để chạy ngầm
            ct.kill()
            raise
        if ct.wait() != 0:
            loi.seek(0)
            raise RuntimeError(loi.read()[-1500:] or "agent.py dừng mà không báo lý do")
    (thu_muc / "nhat_ky.txt").write_text("".join(dong_ra), encoding="utf-8")
    d = doc_json(thu_muc / "bao_cao" / "bao_cao.json")

    chuoi = None
    if noi_chuoi:
        tien_trinh.trang_thai, tien_trinh.buoc = "Đang phát lại log để nối chuỗi tấn công", 7      # sáu bước đã xong
        ve_lai()
        kq = subprocess.run([sys.executable, str(SRC / "chuoi_tan_cong.py"), *log, "--khong-slm", "--nguong", str(nguong),
                             "--ra", str(thu_muc / "chuoi")], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                            errors="replace", env=moi_truong)
        chuoi = ve.doc_chuoi(kq.stdout)
    return d, chuoi


def trang_quet():
    with st.sidebar:
        st.html(ve.khung(f'<div class="hieu">{ve.hinh("buoc-5")}<div><b>Agent điều tra log</b><span>SLM đề xuất, Python quyết định</span></div></div>'))
    o_may = quet_va_hien()
    co = mo_hinh_da_tai()             # hỏi Ollama sau cùng để lúc Ollama chưa mở thì trang vẫn hiện ngay
    o_may.html(ve.khung('<div class="may-nay"><b>Máy này</b>'
                        + (f'<p class="on">Ollama đang mở, có {len(co)} mô hình</p>' if co is not None else '<p class="off">Ollama chưa mở, vẫn quét được khi không dùng SLM</p>')
                        + '<p class="on">Log chỉ xử lý tại máy</p></div>'))


def quet_va_hien():
    with st.sidebar:
        files = st.file_uploader("File log Windows (.evtx)", type=["evtx"], accept_multiple_files=True)
        che_do = st.segmented_control("Cách điều tra", ["Không SLM", "Có SLM"], default="Không SLM", width="stretch",
                                      help="Không SLM: nhanh, chỉ dùng luật và dấu vết. Có SLM: mô hình chạy trên máy này tự gọi "
                                           "công cụ, mỗi phiên nghi vấn mất khoảng 2 phút.")
        dung_slm, model, so_luot, canh_bao, noi_chuoi = che_do == "Có SLM", MO_HINH_NHOM[0], 6, False, False
        if dung_slm:
            co = mo_hinh_da_tai()
            if co is None:
                st.error("Ollama chưa mở. Mở Ollama rồi bấm R để tải lại trang.")
            ds = [m for m in MO_HINH_NHOM if co and m in co] + [m for m in co or [] if m not in MO_HINH_NHOM]
            model = st.selectbox("Mô hình", ds or MO_HINH_NHOM, disabled=not ds)
            so_luot = st.slider("Số lượt tối đa", 3, 12, 6, help="Hai lượt cuối SLM chỉ được kết luận.")
            canh_bao = st.toggle("Viết cảnh báo sau khi kết luận", True)
        else:
            noi_chuoi = st.toggle("Nối thành chuỗi tấn công", True, help="Phát lại từng sự kiện, nên chậm với file lớn. "
                                  "Tắt khi quét log vài ngày.")
        nguong = st.slider("Ngưỡng điểm ở bước 2", 0.1, 0.9, 0.5, 0.05, format="%.2f",
                           help="0,50 là mức đã khóa khi đo chính thức. Hạ xuống thì xét nhiều phiên hơn và báo nhầm nhiều hơn.")
        bam = st.button("Quét log", type="primary", width="stretch", disabled=not files or (dung_slm and not mo_hinh_da_tai()))
        o_may = st.empty()

    dang_chay, cho = st.empty(), st.empty()          # màn hình lúc chạy và kết quả nằm ở hai ô riêng, để cái này không còn sót lại dưới cái kia
    if bam:
        cho.empty()
        st.session_state.pop("quet", None)
        try:
            st.session_state["quet"] = chay_agent(files, dung_slm, model, so_luot, canh_bao, nguong, noi_chuoi, dang_chay)
        except (RuntimeError, ValueError, OSError) as loi:
            dang_chay.empty()
            dong = [d for d in str(loi).splitlines() if d.strip() and not d.lower().startswith(("dang nap", "da nap"))]
            with cho.container():
                st.error("Quét không xong. Thông báo của agent:")
                st.code(re.sub(r"\b\d+_(?=\S+\.evtx)", "", "\n".join(dong)), language=None, wrap_lines=True)
            return o_may
        dang_chay.empty()
    with cho.container():
        if "quet" in st.session_state:
            d, chuoi = st.session_state["quet"]
            hien_bao_cao(d, "quet", chuoi)
            return o_may
        st.html(ve.khung(
            '<div class="phan"><div><h1>Đưa file log vào để tìm dấu vết tấn công</h1><p class="tom">Chọn file .evtx ở cột bên trái '
            "rồi bấm Quét log. Mọi thứ chạy trên máy này, log không được gửi đi đâu.</p></div></div>"))
        st.html(ve.khung(
            ve.muc("Agent tìm tám kỹ thuật này", "Kỹ thuật ngoài tuyến sẽ không được báo. Trên bộ thử, agent mới bắt được T1003.001 và một phần T1053.005.")
            + ve.tuyen_tan_cong([]), the=True))
        st.html(ve.khung(ve.muc("Mỗi phiên đi qua sáu bước", "SLM chỉ tham gia bước 4 và bước 6. Tắt SLM thì agent vẫn phát hiện được.")
                         + ve.day_sau_buoc(), the=True))
        st.page_link(TRANG_MAU, label="Chưa có file log? Xem hồ sơ đã quét sẵn", icon=":material/folder_open:")
    return o_may


# ---------------------------------------------------------------- trang 2: hồ sơ mẫu
def trang_mau():
    mau = {p.parent.name: p for p in sorted(MAU_BAO_CAO.glob("*/bao_cao.json"))}
    if not mau:
        st.warning("Chưa có hồ sơ nào trong docs/bao-cao-mau.")
        return
    ten = sorted(mau, key=lambda t: list(TEN_MAU).index(t) if t in TEN_MAU else 99)
    chon = st.pills("Hồ sơ", ten, default=ten[0], format_func=lambda t: TEN_MAU.get(t, t), required=True, label_visibility="collapsed")
    hien_bao_cao(doc_json(mau[chon]), f"mau_{chon}")


# ---------------------------------------------------------------- trang 3: kết quả đo
def trang_ket_qua():
    d = json.loads((KET_QUA / "tinh-lai-26-12.json").read_text(encoding="utf-8"))
    hang = {h["cach"]: h for h in d["nhan_dang_dung"]}
    cot = lambda khoa, toi_da: '<div class="cot">' + "".join(
        f'<span>{ve.e(hang[k]["ten"])}</span><span class="r"><i class="{"sg" if k == "sigma_8" else ""}" '
        f'style="width:{max(82 * hang[k][khoa] / toi_da, 0.6):.1f}%"></i><b>{hang[k][khoa]}</b></span>'
        for k in ("khong_slm", "goc", "ft", "sigma_8")) + "</div>"
    dong = "".join(
        f'<tr><td>{ve.e(h["ten"])}</td><td class="n">{h["dung"]}/{d["so_phien_tan_cong"]}</td><td class="n">{h["sai_ma"]}</td>'
        f'<td class="n">{h["bao_nham"]}</td><td class="n">{ve.so_vn(h["ty_le_bao_nham"], 2)}%</td><td class="n">{ve.so_vn(h["precision"])}</td>'
        f'<td class="n">{ve.so_vn(h["recall"])}</td><td class="n">{ve.so_vn(h["f1"])}</td></tr>' for h in d["nhan_dang_dung"])
    a, b = d["hieu_f1_khoang_95"]["khong_slm-sigma_8"]
    st.html(ve.khung(
        '<div class="phan yen"><div><h1>Báo nhầm ít hơn Sigma, nhưng bỏ sót nhiều hơn</h1><p class="tom">'
        f'Đo trên {d["so_phien_tan_cong"]} phiên tấn công và {ve.so_vn(d["so_phien_binh_thuong"])} phiên bình thường. '
        "SLM không giúp bắt thêm phiên nào.</p></div></div>"))
    st.html(ve.khung(
        '<div class="kq2"><div><h3>Phiên tấn công bắt đúng, trên 29</h3>' + cot("dung", 29)
        + '</div><div><h3>Phiên bình thường bị báo nhầm, trên 3.290</h3>' + cot("bao_nham", 90) + "</div></div>", the=True))
    st.html(ve.khung(
        ve.muc("Số liệu đầy đủ", "Agent chỉ báo 8 kỹ thuật, nên dòng Sigma đúng 8 kỹ thuật mới so được công bằng.")
        + '<table class="bang"><tr><th>Cách</th><th class="n">Bắt đúng</th><th class="n">Sai mã</th><th class="n">Báo nhầm</th>'
          '<th class="n">Tỷ lệ báo nhầm</th><th class="n">Precision</th><th class="n">Recall</th><th class="n">F1</th></tr>' + dong + "</table>"
        + ve.muc("Đọc số này thế nào")
        + f'<p style="max-width:76ch">F1 của agent không SLM và Sigma chênh {ve.so_vn(hang["khong_slm"]["f1"] - hang["sigma_8"]["f1"])}, '
          f'khoảng tin cậy 95% của mức chênh từ {ve.so_vn(a)} đến {ve.so_vn(b)}. Khoảng này chứa số 0, nên chưa thể nói bên nào có F1 cao hơn. '
          'Hai điều chắc chắn hơn: agent báo nhầm ít hơn, còn Sigma bắt được nhiều phiên tấn công hơn.</p>', the=True))
    with st.expander("Mở file kết quả gốc của từng lần đo"):
        tai_lieu = sorted(KET_QUA.glob("*.md"))
        if tai_lieu:
            f = st.selectbox("File", tai_lieu, format_func=lambda p: p.name)
            st.markdown(f.read_text(encoding="utf-8-sig"))


# ---------------------------------------------------------------- trang 4: quyền và tham số
QUYEN = [
    ("Đọc log trong phiên đang xét", True, "Chỉ sự kiện cùng máy, cùng lần đăng nhập (kèm PowerShell 4104 của máy đó), trong vòng 30 phút quanh thời điểm hỏi. Câu truy vấn do Python viết, SLM chỉ điền thời điểm và số phút."),
    ("Tra nghĩa Event ID và mô tả kỹ thuật", True, "Từ bảng viết sẵn trong mã nguồn, không truy cập Internet."),
    ("Đề xuất kết luận", True, "Chỉ được chọn mã trong danh sách ứng viên. Python kiểm tra dấu vết và dòng bằng chứng, sai thì từ chối."),
    ("Bỏ qua một phiên đáng nghi", False, "SLM nói bình thường mà phiên đủ dấu vết thì phiên vẫn được ghi Chưa xác nhận để người xem lại."),
    ("Chạy lệnh, sửa file, chặn tiến trình", False, "Không có công cụ nào làm việc này. Agent chỉ đọc và viết báo cáo."),
    ("Gửi log ra ngoài", False, "SLM chạy qua Ollama tại localhost. Giao diện cũng chỉ mở trên máy này."),
]
THAM_SO = [
    ("Mô hình SLM", "phi4-mini", "Chọn ở cột bên trái, hoặc --model", "Đổi được ngay, không sửa mã nguồn. Đã thử với 4 mô hình khác họ."),
    ("Ngưỡng điểm bước 2", "0,50", "Thanh trượt, hoặc --nguong", "Trên bộ thử, hạ xuống 0,30 không bắt thêm phiên nào mà báo nhầm tăng từ 18 lên 23."),
    ("Số lượt điều tra", "6", "Thanh trượt, hoặc --so-luot", "Nhiều lượt hơn thì chậm hơn, mỗi lượt khoảng 10 đến 40 giây."),
    ("Số ứng viên", "3", "--so-ung-vien", "Số kỹ thuật điểm cao nhất được xét tiếp."),
    ("Dấu vết bắt buộc", "8 kỹ thuật", "Bảng DAU_VET trong dau_vet.py", "Thêm kỹ thuật mới cần thêm dấu vết và học lại mẫu chuỗi."),
]


def khong_ngat(chu: str) -> str:
    """Giữ tên tham số như --so-luot trên một dòng."""
    return re.sub(r"--[a-z-]+", r'<span style="white-space:nowrap">\g<0></span>', ve.e(chu))


def trang_cach_lam():
    q = "".join(f'<tr><td>{ve.e(t)}</td><td class="{"co" if co else "khong"}">{"Được" if co else "Không được"}</td><td>{ve.e(g)}</td></tr>'
                for t, co, g in QUYEN)
    t = "".join(f"<tr><td>{ve.e(a)}</td><td>{ve.e(b)}</td><td>{khong_ngat(c)}</td><td>{ve.e(d)}</td></tr>" for a, b, c, d in THAM_SO)
    st.html(ve.khung(
        '<div class="phan yen"><div><h1>SLM đề xuất, Python quyết định</h1><p class="tom">Mô hình nhỏ hay nhầm, nên nó không được tự kết luận. '
        "Mọi đề xuất phải khớp với dòng log có thật.</p></div></div>"))
    st.html(ve.khung(ve.muc("Sáu bước, ai làm bước nào") + ve.day_sau_buoc(), the=True))
    st.html(ve.khung(ve.muc("Quyền của agent") + f'<table class="bang dong-quyen">{q}</table>', the=True))
    st.html(ve.khung(ve.muc("Tham số đổi được") + '<table class="bang dong-quyen"><tr><th>Tham số</th><th>Mặc định</th><th>Đổi ở đâu</th><th>Ảnh hưởng</th></tr>'
        + t + "</table>", the=True))


TRANG_MAU = st.Page(trang_mau, title="Hồ sơ mẫu", icon=":material/folder_open:", url_path="ho-so-mau")
st.navigation([
    st.Page(trang_quet, title="Quét log", icon=":material/search:", default=True),
    TRANG_MAU,
    st.Page(trang_ket_qua, title="Kết quả đo", icon=":material/bar_chart:", url_path="ket-qua-do"),
    st.Page(trang_cach_lam, title="Cách agent làm việc", icon=":material/rule:", url_path="cach-lam"),
], position="top").run()

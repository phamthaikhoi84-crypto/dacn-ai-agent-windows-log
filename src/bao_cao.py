"""Báo cáo tự động sau mỗi lần quét (tuần 9, K1).

agent.py --bao-cao <thư mục> ghi 2 file vào thư mục đó:
  bao_cao.json  dữ liệu đầy đủ, cho giao diện Streamlit (giao_dien.py) đọc. Định dạng: docs/dinh-dang-bao-cao.md
  bao_cao.md    bản dễ đọc cho người phân tích: tổng kết, rồi từng phiên đáng chú ý kèm bằng chứng.

Module này CHỈ GHI LẠI những gì agent.py đã tính, không tự tính lại điểm, dấu vết hay kết luận.
Khi không bật --bao-cao (mặc định, và khi danh_gia.py / theo_doi.py gọi agent.xu_ly_phien),
BAT = False và mọi hàm ở đây không làm gì, nên kết quả phát hiện và số đo không đổi.
"""
import datetime as _dt
import hashlib
import json
import os
import subprocess

PHIEN_BAN_DINH_DANG = 1
SO_KY_HIEU_GHI = 40          # chỉ ghi tối đa chừng này ký hiệu đầu chuỗi (phiên máy thật có thể dài hàng nghìn)

BAT = False
_cac_phien = []              # mỗi phần tử là dict của 1 phiên, theo thứ tự agent xét
_hien_tai = None             # phiên agent đang xét

TEN_KET_QUA = {"BINH_THUONG": "Bình thường", "CHUA_XAC_NHAN": "Chưa xác nhận",
               "KET_LUAN": "Kết luận tấn công", "LOI_SLM": "SLM lỗi"}


def _ten_ky_thuat(ma):
    try:
        import slm
        return slm.TEN_KY_THUAT.get(ma, "")
    except Exception:
        return ""


def _gio(t):
    return t.isoformat(sep=" ") if hasattr(t, "isoformat") else (str(t) if t is not None else None)


# ---------------------------------------------------------------- các hàm agent.py gọi khi đang xét phiên
def bat_dau_phien(so, may, logon, ds, seq, diem, ung_vien, luat_startup=None):
    """Gọi sau bước 2 (đã có chuỗi ký hiệu và ứng viên), trước khi agent quyết định dừng hay đi tiếp."""
    global _hien_tai
    if not BAT:
        return
    _hien_tai = {
        "so": so, "may": may, "nguoi_dung": ds[0]["nguoi_dung"], "logon_id": str(logon),
        "so_su_kien": len(ds), "so_cay_tien_trinh": len({e["goc"] for e in ds}),
        "bat_dau": _gio(ds[0]["thoi_gian"]), "ket_thuc": _gio(ds[-1]["thoi_gian"]),
        "do_dai_chuoi": len(seq), "chuoi_ky_hieu": list(seq[:SO_KY_HIEU_GHI]),
        "ung_vien": [{"ma": m, "ten": _ten_ky_thuat(m), "diem": round(float(diem[m]), 4)} for m in ung_vien],
        "diem_cao_nhat": round(float(diem[ung_vien[0]]) if ung_vien else 0.0, 4),
        "luat_startup": luat_startup,
        "doan_khop_nhat": None, "dau_vet": None, "buoc_4": None, "dieu_tra": None,
        "kiem_chung": None, "canh_bao": None,
        "buoc_dung": 2, "ket_qua": None, "ma": None, "diem": None, "ly_do": "", "bang_chung": [],
    }
    if luat_startup and ung_vien:
        # điểm của T1547.001 có thể được ĐẶT bằng luật Startup, ghi rõ để người xem không nhầm là điểm khớp chuỗi
        for u in _hien_tai["ung_vien"]:
            u["diem_dat_bang_luat"] = (u["ma"] == "T1547.001")
    _cac_phien.append(_hien_tai)


def ghi(**kv):
    """Ghi thêm thông tin cho phiên đang xét (doan_khop_nhat, ...)."""
    if BAT and _hien_tai is not None:
        _hien_tai.update(kv)


def ghi_dau_vet(nguong, ung_vien, dv):
    """Bước 3: ung_vien là danh sách đã lọc theo ngưỡng; dv là kết quả dau_vet.kiem_tra của từng ứng viên."""
    if not (BAT and _hien_tai is not None):
        return
    _hien_tai["buoc_dung"] = 3
    for u in _hien_tai["ung_vien"]:
        u["dat_nguong"] = u["diem"] >= nguong
    _hien_tai["dau_vet"] = {
        m: {"du": bool(dv[m]["du"]), "thieu": list(dv[m]["thieu"]),
            "bang_chung": [{"ten": ten, "dong": list(dong)} for ten, dong in dv[m]["bang_chung"]]}
        for m in ung_vien}


def ghi_buoc_4(cach, nguon, giay, tra_ve=None, so_dong_gui=None):
    """cach: "khong_slm" | "hoi_mot_lan" | "dieu_tra"."""
    if BAT and _hien_tai is not None:
        _hien_tai["buoc_dung"] = 5
        _hien_tai["buoc_4"] = {"cach": cach, "nguon": nguon, "giay": round(float(giay), 2),
                               "so_dong_gui": so_dong_gui, "tra_ve": tra_ve}


def ghi_kiem_chung(ma, trong_ung_vien, du_dau_vet, bang_chung_that=None, bang_chung_slm=None):
    if BAT and _hien_tai is not None:
        _hien_tai["kiem_chung"] = {"ma": ma, "trong_ung_vien": bool(trong_ung_vien), "du_dau_vet": bool(du_dau_vet),
                                   "bang_chung_that": bang_chung_that, "bang_chung_slm": bang_chung_slm}


def ghi_dieu_tra(kq, model):
    """kq: dict dieu_tra.dieu_tra() trả về (ket_qua, ma, bang_chung, giai_thich, so_luot, giay, luot)."""
    if not (BAT and _hien_tai is not None):
        return
    _hien_tai["buoc_dung"] = 5
    _hien_tai["buoc_4"] = {"cach": "dieu_tra", "nguon": f"dieu_tra.py, {model}", "giay": round(float(kq["giay"]), 2),
                           "so_dong_gui": None, "tra_ve": None}
    _hien_tai["dieu_tra"] = {
        "ket_qua": kq["ket_qua"], "so_luot": kq["so_luot"], "giay": round(float(kq["giay"]), 2),
        "giai_thich_cuoi": kq.get("giai_thich", ""),
        "luot": [{"luot": l["luot"], "hanh_dong": l["hanh_dong"], "tham_so": l["tham_so"],
                  "giai_thich": l["giai_thich"], "ket_qua": l["ket_qua"], "giay": round(float(l["giay"]), 2)}
                 for l in kq.get("luot", [])]}
    if kq["ket_qua"] == "KET_LUAN":
        if not _hien_tai.get("kiem_chung"):
            _hien_tai["kiem_chung"] = {
                "ma": kq["ma"],
                "trong_ung_vien": True,
                "du_dau_vet": True,
                "bang_chung_that": None,
                "bang_chung_slm": None,
            }
        _hien_tai["bang_chung"] = list(kq.get("bang_chung", []))


def ghi_canh_bao(ma, cb, loi, giay):
    if BAT and _hien_tai is not None:
        _hien_tai["canh_bao"] = {"ma": ma, "ten": _ten_ky_thuat(ma),
                                 "giai_thich": cb["giai_thich"] if cb else None,
                                 "de_xuat": cb["de_xuat"] if cb else None,
                                 "loi": loi or None, "giay": round(float(giay), 2)}


def ket_thuc_phien(kq, ma, diem):
    """agent.py gọi sau khi xu_ly_phien trả về (kết quả, mã, điểm): ghi kết quả và một câu lý do ngắn."""
    global _hien_tai
    if not (BAT and _hien_tai is not None):
        return
    p = _hien_tai
    p["ket_qua"], p["ma"], p["diem"] = kq, ma, round(float(diem), 4)
    if kq == "KET_LUAN" and not p["bang_chung"]:
        # chế độ không SLM / hỏi một lần: bằng chứng là các dòng dấu vết bắt buộc của kỹ thuật được kết luận
        p["bang_chung"] = [d for b in (p["dau_vet"] or {}).get(ma, {}).get("bang_chung", []) for d in b["dong"]]
    p["ly_do"] = _ly_do(p)
    _hien_tai = None


def _ly_do(p):
    kq, ma = p["ket_qua"], p["ma"]
    if kq == "BINH_THUONG":
        return "Không đoạn nào khớp mẫu đã train." if not p["ung_vien"] else \
            f"Điểm khớp cao nhất {p['diem_cao_nhat']:.3f} dưới ngưỡng, dừng ở bước 2."
    if kq == "KET_LUAN":
        return f"{ma} nằm trong ứng viên và đủ dấu vết bắt buộc (bước 5 kiểm chứng đạt)."
    if kq == "LOI_SLM":
        return "Mô hình ngôn ngữ lỗi, không kết luận."
    if p["buoc_4"] is None:
        return f"Chuỗi giống {ma} nhưng không ứng viên nào đủ dấu vết bắt buộc, chờ thêm sự kiện."
    if ma == "SLM_BINH_THUONG":
        return "SLM cho là hoạt động bình thường; phiên vẫn giữ để người phân tích xem lại."
    if ma == "HET_LUOT":
        return "Hết lượt điều tra mà chưa có kết luận qua kiểm chứng."
    if ma == "SLM_BAC":
        return "SLM cho rằng log không thể hiện kỹ thuật nào."
    return f"SLM chọn {ma} nhưng không qua kiểm chứng (ngoài ứng viên hoặc thiếu dấu vết)."


# ---------------------------------------------------------------- ghi file
def _commit_git():
    try:
        goc = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return subprocess.run(["git", "-C", goc, "-c", "safe.directory=*", "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, timeout=10).stdout.strip() or None
    except Exception:
        return None


def _sha256(duong, n=12):
    try:
        with open(duong, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()[:n]
    except OSError:
        return None


def xuat(thu_muc, cau_hinh, cac_log, tong_su_kien, so_phien_gom):
    """Ghi bao_cao.json và bao_cao.md vào `thu_muc`. Trả về (đường dẫn json, đường dẫn md)."""
    os.makedirs(thu_muc, exist_ok=True)
    cau_hinh = dict(cau_hinh)
    cau_hinh["mo_hinh_sha256"] = _sha256(cau_hinh.get("mo_hinh", ""))
    goc = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    mh = os.path.abspath(cau_hinh.get("mo_hinh", ""))
    if mh.startswith(goc + os.sep):                 # mẫu chuỗi trong repo: ghi tương đối, ví dụ models/mau_chuoi.json
        cau_hinh["mo_hinh"] = os.path.relpath(mh, goc).replace(os.sep, "/")
    cau_hinh["git_commit"] = _commit_git()
    dem = {k: sum(1 for p in _cac_phien if p["ket_qua"] == k) for k in TEN_KET_QUA}
    du_lieu = {
        "phien_ban_dinh_dang": PHIEN_BAN_DINH_DANG,
        "tao_luc": _dt.datetime.now().isoformat(sep=" ", timespec="seconds"),
        "cau_hinh": cau_hinh,
        "log": list(cac_log),                       # như khi gõ lệnh, không đổi sang đường dẫn tuyệt đối
        "tong_su_kien": tong_su_kien,
        "so_phien_gom": so_phien_gom,
        "tong_ket": {"so_phien_da_xet": len(_cac_phien), **dem},
        "phien": _cac_phien,
    }
    p_json = os.path.join(thu_muc, "bao_cao.json")
    with open(p_json, "w", encoding="utf-8") as f:
        json.dump(du_lieu, f, ensure_ascii=False, indent=1, default=str)
    p_md = os.path.join(thu_muc, "bao_cao.md")
    with open(p_md, "w", encoding="utf-8") as f:
        f.write(_markdown(du_lieu))
    return p_json, p_md


def _o(s):
    """Ô bảng Markdown: bỏ xuống dòng và dấu |."""
    return str(s if s is not None else "").replace("|", "\\|").replace("\n", " ")


CHE_DO = {"khong_slm": "Không SLM (luật + dấu vết bắt buộc)", "hoi_mot_lan": "Có SLM, hỏi một lần",
          "dieu_tra": "Có SLM, vòng lặp điều tra"}


def _markdown(d):
    ch, tk = d["cau_hinh"], d["tong_ket"]
    L = ["# Báo cáo quét log Windows (agent ĐACN)", "",
         f"- Thời điểm tạo: {d['tao_luc']}",
         f"- Log: " + ", ".join(f"`{os.path.basename(x)}`" for x in d["log"]),
         f"- Chế độ: {CHE_DO.get(ch['che_do'], ch['che_do'])}"
         + (f", model `{ch['model']}`" if ch["che_do"] != "khong_slm" else "")
         + (f", tối đa {ch['so_luot']} lượt" if ch["che_do"] == "dieu_tra" else ""),
         f"- Cấu hình: ngưỡng {ch['nguong']}, {ch['so_ung_vien']} ứng viên, mẫu chuỗi `{os.path.basename(ch['mo_hinh'])}` "
         f"(sha256 `{ch['mo_hinh_sha256']}`), luật Startup {'bật' if ch['luat_startup'] else 'tắt'}, "
         f"commit `{ch['git_commit']}`",
         f"- {d['tong_su_kien']} sự kiện, {d['so_phien_gom']} phiên, đã xét {tk['so_phien_da_xet']} phiên", "",
         "## Tổng kết", "",
         "| Kết luận tấn công | Chưa xác nhận | SLM lỗi | Bình thường (dừng ở bước 2) |",
         "|---|---|---|---|",
         f"| {tk['KET_LUAN']} | {tk['CHUA_XAC_NHAN']} | {tk['LOI_SLM']} | {tk['BINH_THUONG']} |", ""]
    chu_y = [p for p in d["phien"] if p["ket_qua"] != "BINH_THUONG"]
    chu_y.sort(key=lambda p: ({"KET_LUAN": 0, "LOI_SLM": 1, "CHUA_XAC_NHAN": 2}[p["ket_qua"]], p["so"]))
    if chu_y:
        L += ["| Phiên | Máy | Người dùng | Bắt đầu | Kết quả | Kỹ thuật | Điểm |", "|---|---|---|---|---|---|---|"]
        for p in chu_y:
            L.append(f"| #{p['so']} | {_o(p['may'])} | {_o(p['nguoi_dung'])} | {_o(p['bat_dau'])[:19]} | "
                     f"{TEN_KET_QUA[p['ket_qua']]} | {_o(p['ma'])} | {p['diem']:.3f} |")
        L.append("")
    else:
        L += ["Không phiên nào vượt ngưỡng.", ""]
    for p in chu_y:
        L += _md_phien(p)
    bt = [p for p in d["phien"] if p["ket_qua"] == "BINH_THUONG"]
    if bt:
        cao = sorted(bt, key=lambda p: -p["diem_cao_nhat"])[:10]
        L += ["## Phiên bình thường có điểm cao nhất (dưới ngưỡng)", "",
              "| Phiên | Máy | Người dùng | Số sự kiện | Ứng viên cao nhất | Điểm |", "|---|---|---|---|---|---|"]
        for p in cao:
            uv = p["ung_vien"][0]["ma"] if p["ung_vien"] else "-"
            L.append(f"| #{p['so']} | {_o(p['may'])} | {_o(p['nguoi_dung'])} | {p['so_su_kien']} | {uv} | "
                     f"{p['diem_cao_nhat']:.3f} |")
        L.append("")
    return "\n".join(L) + "\n"


def _md_phien(p):
    L = [f"## Phiên #{p['so']}: {TEN_KET_QUA[p['ket_qua']]}" + (f" {p['ma']}" if p["ma"] else ""), "",
         f"- Máy `{p['may']}`, người dùng `{p['nguoi_dung']}`, LogonId `{p['logon_id']}`",
         f"- {p['so_su_kien']} sự kiện, {p['so_cay_tien_trinh']} cây tiến trình, {p['bat_dau']} → {p['ket_thuc']} (UTC)",
         f"- Lý do: {p['ly_do']}", ""]
    L += ["**Bước 2. Ứng viên** (chuỗi " + str(p["do_dai_chuoi"]) + " ký hiệu)", ""]
    for u in p["ung_vien"]:
        dat = " (điểm đặt bằng luật Startup)" if u.get("diem_dat_bang_luat") else ""
        L.append(f"- {u['ma']} {u['ten']}: điểm {u['diem']:.3f}{dat}")
    if p["doan_khop_nhat"]:
        L.append(f"- Đoạn khớp nhất: `{' > '.join(p['doan_khop_nhat'])}`")
    if p["luat_startup"]:
        L.append(f"- Luật Startup: {p['luat_startup']}")
    L.append("")
    if p["dau_vet"]:
        L += ["**Bước 3. Dấu vết bắt buộc**", ""]
        for m, v in p["dau_vet"].items():
            if v["du"]:
                L.append(f"- {m}: ĐỦ")
                for b in v["bang_chung"]:
                    L.append(f"  - {b['ten']}")
                    L += [f"    - `{x}`" for x in b["dong"]]
            else:
                L.append(f"- {m}: THIẾU ({'; '.join(v['thieu'])})")
        L.append("")
    b4 = p["buoc_4"]
    if b4 and b4["cach"] == "khong_slm":
        L += ["**Bước 4. Không SLM**: chọn ứng viên điểm cao nhất có đủ dấu vết bắt buộc.", ""]
    elif b4:
        L += [f"**Bước 4. {CHE_DO.get(b4['cach'], b4['cach'])}** ({b4['nguon']}, {b4['giay']:.1f} giây)", ""]
        if p["dieu_tra"]:
            dt = p["dieu_tra"]
            L += [f"{dt['so_luot']} lượt, kết thúc: {dt['ket_qua']}", "",
                  "| Lượt | Hành động | Tham số | SLM nghĩ | Giây |", "|---|---|---|---|---|"]
            for l in dt["luot"]:
                L.append(f"| {l['luot']} | {_o(l['hanh_dong'])} | {_o(json.dumps(l['tham_so'], ensure_ascii=False))} | "
                         f"{_o(l['giai_thich'])[:300]} | {l['giay']:.1f} |")
            L.append("")
        elif b4["tra_ve"] is not None and b4["cach"] != "khong_slm":
            L += [f"SLM trả về: `{_o(json.dumps(b4['tra_ve'], ensure_ascii=False))[:600]}`", ""]
    kc = p["kiem_chung"]
    if kc:
        L += [f"**Bước 5. Kiểm chứng {kc['ma']}**: nằm trong ứng viên: {'có' if kc['trong_ung_vien'] else 'KHÔNG'}, "
              f"đủ dấu vết: {'có' if kc['du_dau_vet'] else 'KHÔNG'}"
              + (f", bằng chứng có thật trong log: {kc['bang_chung_that']}" if kc["bang_chung_that"] else ""), ""]
    if p["bang_chung"]:
        L += ["**Bằng chứng**", ""] + [f"- `{x}`" for x in p["bang_chung"]] + [""]
    cb = p["canh_bao"]
    if cb:
        L += [f"**Cảnh báo** (SLM viết sau khi đã kết luận, không ảnh hưởng kết luận): {cb['ma']} {cb['ten']}", ""]
        if cb["giai_thich"]:
            L += [f"- Giải thích: {cb['giai_thich']}", f"- Đề xuất: {cb['de_xuat']}", ""]
        else:
            L += [f"- Không viết được giải thích ({cb['loi']}).", ""]
    return L

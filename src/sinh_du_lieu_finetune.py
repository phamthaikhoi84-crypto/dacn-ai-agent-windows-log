# -*- coding: utf-8 -*-
"""T1 tuan 8: sinh du lieu fine-tune cho buoc ket luan cua SLM.

Nguon DUY NHAT: log huan luyen da gan nhan (data/nhan-file.csv + thu muc Splunk
dung de train models/mau_chuoi.json). KHONG dung bo thu, bo phat trien, log T1.

Voi moi file da gan nhan (DungHuanLuyen = co), lap lai dung buoc 1-3 cua agent.py
(gom phien, cham diem bang mau_chuoi.json ban 1, kiem tra dau vet DuckDB) de co dung
danh sach ung vien + dong log se gui SLM NHU LUC AGENT CHAY THAT. Phien khong qua
nguong hoac khong co ung vien du dau vet thi BO QUA (SLM khong duoc goi trong che do
that, nen khong sinh mau cho truong hop do).

Voi phien con lai, gan nhan THAT bang cach doi chieu voi chuoi hanh vi da biet
(gan_nhan.lay_chuoi) cua (cac) ky thuat duoc gan cho file: neu bang chung cua mot
ung vien trung voi chuoi hanh vi do thi nhan = ma ky thuat do; neu khong trung voi
ky thuat nao thi nhan = BINH_THUONG. Phien ma ky thuat that khong nam trong danh
sach ung vien hoac khong du dau vet thi BO QUA.

Dau ra: .jsonl, moi dong {"messages": [system, user, assistant]} dung dinh dang
goi Ollama trong slm.py (_tao_prompt_moi, co BINH_THUONG + trang thai DuckDB).

Chay (dung o thu muc goc repo):
  python src\\sinh_du_lieu_finetune.py
  python src\\sinh_du_lieu_finetune.py --gioi-han-file 3   (thu nhanh vai file truoc)
"""
import argparse
import collections
import csv
import json
import os
import sys

import duckdb

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import agent
import dau_vet
import doc_log
import gan_nhan
import train
from gom_phien import gom_phien
from ky_hieu import loc_su_kien, rut_gon_chuoi
from slm import TEN_KY_THUAT, _tao_prompt_moi, _tao_thong_tin_bang_chung

GOC_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HE_THONG = (
    "Bạn là bộ phân tích log bảo mật Windows. "
    "Phân tích bằng chứng chính xác. "
    "Chỉ trả về một JSON hợp lệ, không thêm Markdown."
)


def _khoa(e):
    return (e["nguon"], e["record_id"])


def ly_do_tan_cong(ma, dv_ma):
    ten = dv_ma["bang_chung"][0][0] if dv_ma["bang_chung"] else "bằng chứng bắt buộc"
    ten = ten[0].lower() + ten[1:] if ten else ten
    return f"Log thể hiện {ten}, phù hợp dấu hiệu của {ma}."


def ly_do_binh_thuong(du_m):
    if du_m:
        ds = ", ".join(du_m)
        return (f"Các ứng viên ({ds}) có đủ dấu vết bắt buộc nhưng log thực tế không thể "
                f"hiện hành vi tấn công tương ứng, chỉ là hoạt động hệ thống thông thường.")
    return "Không có ứng viên nào đủ bằng chứng bắt buộc, hoạt động bình thường."


def vi_tri_bang_chung(cac_dong, ds_loc, su_kien_keys):
    """Tim vi tri 1-based (L1, L2...) cua cac su kien trong danh sach dong da duoc
    chon + gop (agent.chon_dong_cho_slm). Sinh lai van ban tung su kien (agent.dong_day_du)
    roi tim trong cac_dong theo tien to (dong lap lai co them hau to '(lap lai N lan)')."""
    tao = {e["guid"]: e for e in ds_loc if e["event_id"] == 1 and e["guid"]}
    vi_tri = []
    for e in ds_loc:
        if _khoa(e) not in su_kien_keys:
            continue
        vb = agent.dong_day_du(e, tao)
        for i, dong in enumerate(cac_dong, 1):
            if dong == vb or dong.startswith(vb + " (lap lai"):
                if i not in vi_tri:
                    vi_tri.append(i)
                break
    return sorted(vi_tri)[:3]


def xu_ly_file(duong_dan, ds_ky_thuat, mh, nguong, so_ung_vien):
    mau = []
    con = duckdb.connect()
    doc_log.nap_log(con, [duong_dan])

    khoa_biet = {}
    for k in ds_ky_thuat:
        tap = set()
        for c in gan_nhan.lay_chuoi(con, k):
            tap |= {_khoa(e) for e in c}
        khoa_biet[k] = tap

    phien_list, _, _ = gom_phien(con)
    for (may, logon), ds in phien_list:
        ds_loc = loc_su_kien(ds)
        seq = [s for s, _ in rut_gon_chuoi(ds_loc)]
        if not seq:
            continue
        diem = train.diem_chuoi(seq, mh)
        ung_vien = sorted((m for m in diem if diem[m] > 0), key=lambda m: -diem[m])[:so_ung_vien]
        if not ung_vien or diem[ung_vien[0]] < nguong:
            continue
        ung_vien = [m for m in ung_vien if diem[m] >= nguong]
        dv = {m: dau_vet.kiem_tra(con, m, ds) for m in ung_vien}
        if not any(dv[m]["du"] for m in ung_vien):
            continue

        dong_log, _ = agent.chon_dong_cho_slm(ds_loc, dv, ung_vien)
        cac_dong = [d for d in dong_log if d.strip()]

        chon = None
        for m in ung_vien:
            if dv[m]["du"] and any(k in khoa_biet.get(m, ()) for k in dv[m]["su_kien"]):
                chon = m
                break

        if not chon:
            continue  # du dau vet nhung khong khop chuoi da biet: BO QUA, khong con suy ra binh thuong

        vi_tri = vi_tri_bang_chung(cac_dong, ds_loc, set(dv[chon]["su_kien"]))
        if not vi_tri:
            continue  # khong tim duoc vi tri bang chung thuc trong dong_log: BO QUA, khong bia bang chung

        mau.append({"ma_ky_thuat": chon, "cac_dong": cac_dong, "ung_vien": ung_vien,
                    "dv": dv, "bang_chung": vi_tri, "ly_do": ly_do_tan_cong(chon, dv[chon])})

    con.close()
    return mau


def tao_dong_jsonl(m):
    log_danh_so = "\n".join(f"L{i}: {d}" for i, d in enumerate(m["cac_dong"], 1))
    ds_ung_vien = "\n".join(f"- {u}: {TEN_KY_THUAT.get(u, 'khong ro ten')}" for u in m["ung_vien"])
    thong_tin_bang_chung = _tao_thong_tin_bang_chung(m["dv"], m["ung_vien"])
    user = _tao_prompt_moi(ds_ung_vien, log_danh_so, thong_tin_bang_chung)
    assistant = json.dumps({
        "ma_ky_thuat": m["ma_ky_thuat"],
        "bang_chung": m["bang_chung"],
        "ly_do": m["ly_do"],
    }, ensure_ascii=False)
    return {"messages": [
        {"role": "system", "content": HE_THONG},
        {"role": "user", "content": user},
        {"role": "assistant", "content": assistant},
    ]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nhan", default=os.path.join(GOC_REPO, "data", "nhan-file.csv"))
    ap.add_argument("--splunk", default=r"C:\DACN-logs\splunk\datasets\attack_techniques")
    ap.add_argument("--mo-hinh", default=os.path.join(GOC_REPO, "models", "mau_chuoi.json"))
    ap.add_argument("--nguong", type=float, default=0.5)
    ap.add_argument("--so-ung-vien", type=int, default=3)
    ap.add_argument("--ra", default=os.path.join(GOC_REPO, "data", "finetune-tuan8.jsonl"))
    ap.add_argument("--gioi-han-file", type=int, default=0, help="chi xu ly N file dau (thu nhanh)")
    ap.add_argument("--chi-ky-thuat", nargs="*", default=None, help="chi xu ly file co ky thuat nam trong danh sach nay")
    a = ap.parse_args()

    mh = agent.nap_mo_hinh(a.mo_hinh)

    with open(a.nhan, encoding="utf-8-sig", newline="") as f:
        dong = [r for r in csv.DictReader(f) if r["DungHuanLuyen"] == "co"]

    theo_file = collections.defaultdict(list)
    for r in dong:
        theo_file[r["Tep"]].append(r["KyThuat"])

    if a.chi_ky_thuat:
        theo_file = {tep: kt for tep, kt in theo_file.items() if set(kt) & set(a.chi_ky_thuat)}

    danh_sach = list(theo_file.items())
    if a.gioi_han_file:
        danh_sach = danh_sach[:a.gioi_han_file]

    tat_ca_mau = []
    dem = collections.Counter()
    for i, (tep, ky_thuat_list) in enumerate(danh_sach, 1):
        duong_day_du = os.path.join(a.splunk, *tep.split("/"))
        print(f"[{i}/{len(danh_sach)}] {tep} ({', '.join(ky_thuat_list)})", flush=True)
        mau = xu_ly_file(duong_day_du, ky_thuat_list, mh, a.nguong, a.so_ung_vien)
        for m in mau:
            dem[m["ma_ky_thuat"]] += 1
        tat_ca_mau.extend(mau)

    os.makedirs(os.path.dirname(a.ra), exist_ok=True)
    with open(a.ra, "w", encoding="utf-8") as f:
        for m in tat_ca_mau:
            f.write(json.dumps(tao_dong_jsonl(m), ensure_ascii=False) + "\n")

    print(f"\nDa sinh {len(tat_ca_mau)} mau -> {a.ra}")
    print("So mau theo nhan:")
    for k, c in dem.most_common():
        print(f"  {k}: {c}")


if __name__ == "__main__":
    main()
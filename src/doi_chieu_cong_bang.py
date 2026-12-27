# -*- coding: utf-8 -*-
"""Tính lại phép so với Sigma theo góp ý của giảng viên ngày 26/12/2026. KHÔNG chạy lại agent, KHÔNG đổi cấu hình khóa.

Ba việc:
  1. Sigma chỉ tính cảnh báo của đúng 8 kỹ thuật mà agent nhận ra (trước đây tính cảnh báo của mọi kỹ thuật).
  2. Tính cả hai cách gán nhãn phiên babyshark: T1003.001 (đang dùng) và T1059.001 (nhãn cũ).
  3. Kiểm định: McNemar chính xác theo từng phiên; bootstrap 5.000 lần cho F1 (lấy mẫu theo file tấn công).

Đầu vào: output/do-cuoi-goc và output/do-cuoi-ft (kết quả từng phiên của lần đo khóa), so_sanh_sigma.csv
(do doi_chieu_sigma.py ghi ra). Đầu ra: docs/ket-qua/tinh-lai-26-12.json, giao diện và báo cáo đọc file này.

  python src\\doi_chieu_cong_bang.py --sigma output\\bang_phien_bo_thu\\so_sanh_sigma.csv
"""
import argparse
import json
import os
from math import comb

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAM_MA = {"T1105", "T1059.001", "T1053.005", "T1547.001", "T1136.001", "T1003.001", "T1021.001", "T1070.001"}
TEN = {"khong_slm": "Không SLM", "goc": "Vòng lặp, phi4-mini gốc", "ft": "Vòng lặp, phi4-mini fine-tune",
       "sigma_moi": "Sigma, mọi kỹ thuật", "sigma_8": "Sigma, đúng 8 kỹ thuật"}


def doc(thu_muc, che_do):
    d = pd.read_csv(os.path.join(thu_muc, "ket_qua_phien.csv"), encoding="utf-8-sig", low_memory=False)
    d = d[(d.che_do == che_do) & (d.da_chinh == 0)].copy()
    d["tep"] = d.tep.map(os.path.basename)
    return d.set_index(["tep", "phien"])


def chi_so(dung, sai, nham):
    tp, fp = int(dung.sum()), int(sai.sum() + nham.sum())
    p, r = tp / (tp + fp) if tp + fp else 0.0, tp / len(dung)
    return p, r, 2 * p * r / (p + r) if p + r else 0.0


def mcnemar(a, b):
    """Số phiên chỉ a có, chỉ b có, và p hai phía của kiểm định McNemar chính xác."""
    chi_a, chi_b = int((a & ~b).sum()), int((~a & b).sum())
    n, k = chi_a + chi_b, min(chi_a, chi_b)
    return chi_a, chi_b, min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sigma", required=True)
    ap.add_argument("--goc", default=os.path.join(GOC, "output", "do-cuoi-goc"))
    ap.add_argument("--ft", default=os.path.join(GOC, "output", "do-cuoi-ft"))
    ap.add_argument("--ra", default=os.path.join(GOC, "docs", "ket-qua", "tinh-lai-26-12.json"))
    a = ap.parse_args()

    agent = {"khong_slm": doc(a.goc, "khong-slm"), "goc": doc(a.goc, "dieu-tra"), "ft": doc(a.ft, "dieu-tra")}
    moc = agent["khong_slm"]
    tc, bt = moc[moc.loai == "tan_cong"], moc[moc.loai == "binh_thuong"]
    s = pd.read_csv(a.sigma, encoding="utf-8-sig").fillna({"KyThuatSigma": ""})
    ma_sigma = {(t, p): {m for m in k.split(";") if m} for t, p, k in zip(s.Tep, s.Phien, s.KyThuatSigma)}

    ket = {}
    for ten_nhan, doi in (("nhan_dang_dung", False), ("nhan_cu", True)):
        nhan = tc.nhan_that.copy()
        if doi:
            nhan[[i for i in nhan.index if i[0].startswith("babyshark")]] = "T1059.001"
        bang = {}
        for k, d in agent.items():
            x, y = d.loc[tc.index], d.loc[bt.index]
            kl = x.ket_qua == "KET_LUAN"
            bang[k] = (kl & (x.ma == nhan), kl & (x.ma != nhan), y.ket_qua == "KET_LUAN")
        for k, loc in (("sigma_moi", None), ("sigma_8", TAM_MA)):
            m = lambda i: ma_sigma[i] & loc if loc else ma_sigma[i]
            bang[k] = (pd.Series([n in m(i) for i, n in nhan.items()], index=tc.index),
                       pd.Series([bool(m(i)) and n not in m(i) for i, n in nhan.items()], index=tc.index),
                       pd.Series([bool(m(i)) for i in bt.index], index=bt.index))
        ket[ten_nhan] = bang

    ra = {"so_phien_tan_cong": len(tc), "so_phien_binh_thuong": len(bt)}
    for ten_nhan, bang in ket.items():
        ra[ten_nhan] = []
        for k, (dung, sai, nham) in bang.items():
            p, r, f = chi_so(dung, sai, nham)
            ra[ten_nhan].append({"cach": k, "ten": TEN[k], "dung": int(dung.sum()), "sai_ma": int(sai.sum()),
                                 "bao_nham": int(nham.sum()), "ty_le_bao_nham": round(100 * nham.mean(), 2),
                                 "precision": round(p, 3), "recall": round(r, 3), "f1": round(f, 3)})
    bang = ket["nhan_dang_dung"]
    ra["theo_may"] = {k: {t: [int(g.sum()), len(g)] for t, g in v[2].groupby(level=0)} for k, v in bang.items()}
    ra["mcnemar"] = {f"{x}|{y}": {"tan_cong": mcnemar(bang[x][0], bang[y][0]), "bao_nham": mcnemar(bang[x][2], bang[y][2])}
                     for x, y in (("khong_slm", "goc"), ("khong_slm", "ft"), ("khong_slm", "sigma_8"), ("goc", "sigma_8"), ("ft", "sigma_8"))}

    rng = np.random.default_rng(2026)
    tep = sorted({i[0] for i in tc.index})
    vi_tri = {t: [j for j, i in enumerate(tc.index) if i[0] == t] for t in tep}
    mau = {k: [] for k in bang}
    for _ in range(5000):
        i = np.concatenate([vi_tri[tep[j]] for j in rng.integers(0, len(tep), len(tep))])
        u = rng.integers(0, len(bt), len(bt))
        for k, (d, x, n) in bang.items():
            mau[k].append(chi_so(d.values[i], x.values[i], n.values[u])[2])
    kc = lambda v: [round(float(x), 3) for x in np.percentile(v, [2.5, 97.5])]
    ra["f1_khoang_95"] = {k: kc(v) for k, v in mau.items()}
    ra["hieu_f1_khoang_95"] = {f"{x}-{y}": kc(np.array(mau[x]) - np.array(mau[y])) for x, y in (
        ("khong_slm", "sigma_8"), ("goc", "sigma_8"), ("ft", "sigma_8"), ("goc", "khong_slm"), ("ft", "khong_slm"))}
    with open(a.ra, "w", encoding="utf-8") as f:
        json.dump(ra, f, ensure_ascii=False, indent=1)
    print(json.dumps(ra, ensure_ascii=False, indent=1))
    print("Đã ghi", a.ra)


if __name__ == "__main__":
    main()

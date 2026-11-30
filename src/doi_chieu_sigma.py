# -*- coding: utf-8 -*-
"""T2 tuan 8: ghep canh bao Hayabusa (Sigma) voi bang phien cua agent (K3),
tinh TP/FP/FN/TN, Precision/Recall/F1, ty le bao nham tren bo phat trien + log binh thuong.
"""
import argparse
import os

import pandas as pd

GOC_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def doc_hayabusa(duong_dan):
    df = pd.read_csv(duong_dan, encoding="utf-8-sig")
    df["ThoiGian_so_sanh"] = df["Timestamp"].str.replace(r"\s*\+00:00$", "", regex=True)
    return df


def ghep_chinh_xac(hb, sk):
    sk2 = sk.rename(columns={"ThoiGianUTC": "ThoiGian_so_sanh"})[
        ["RecordID", "EventID", "ThoiGian_so_sanh", "Tep", "Phien"]
    ]
    return hb.merge(sk2, on=["RecordID", "EventID", "ThoiGian_so_sanh"], how="left")


def ghep_mo_ho(hb, bp):
    """Voi cac dong chua khop chinh xac (vi du canh bao tren EventID ma agent
    khong nap): tim phien cung may (Computer/May) co khoang
    [BatDauUTC, KetThucUTC] chua thoi diem canh bao, danh dau mo_ho=True."""
    bp = bp.copy()
    bp["BatDauUTC_dt"] = pd.to_datetime(bp["BatDauUTC"])
    bp["KetThucUTC_dt"] = pd.to_datetime(bp["KetThucUTC"])
    hb["ThoiGian_dt"] = pd.to_datetime(hb["ThoiGian_so_sanh"])
    hb["mo_ho"] = False

    chua_khop = hb["Phien"].isna()
    print(f"  Khop chinh xac (RecordID+EventID+ThoiGian): {(~chua_khop).sum()} / {len(hb)}")
    print(f"  Can khop mo ho (theo may + khoang thoi gian): {chua_khop.sum()}")

    khong_khop = 0
    for may, nhom in bp.groupby("May"):
        nhom = nhom.sort_values("BatDauUTC_dt").reset_index(drop=True)
        bat_dau = nhom["BatDauUTC_dt"].values
        ket_thuc = nhom["KetThucUTC_dt"].values

        chi_so_hang = hb.index[chua_khop & (hb["Computer"] == may)]
        if len(chi_so_hang) == 0:
            continue
        thoi_gian = hb.loc[chi_so_hang, "ThoiGian_dt"].values

        vi_tri = bat_dau.searchsorted(thoi_gian, side="right") - 1
        vi_tri_hop_le = vi_tri.clip(0, len(nhom) - 1)

        trong_khoang = (
            (thoi_gian >= bat_dau[vi_tri_hop_le])
            & (thoi_gian <= ket_thuc[vi_tri_hop_le])
            & (vi_tri >= 0)
        )

        hb.loc[chi_so_hang[trong_khoang], "Tep"] = nhom["Tep"].values[vi_tri_hop_le[trong_khoang]]
        hb.loc[chi_so_hang[trong_khoang], "Phien"] = nhom["Phien"].values[vi_tri_hop_le[trong_khoang]]
        hb.loc[chi_so_hang[trong_khoang], "mo_ho"] = True

        khong_khop += (~trong_khoang).sum()

    print(f"  Khong tim duoc phien nao chua thoi diem canh bao: {khong_khop}")
    return hb


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--thu-muc", default=os.path.join(GOC_REPO, "output", "bang_phien"))
    ap.add_argument("--ra", default=os.path.join(GOC_REPO, "output", "bang_phien", "so_sanh_sigma.csv"))
    a = ap.parse_args()

    hb1 = doc_hayabusa(os.path.join(a.thu_muc, "hayabusa-bo-phat-trien.csv"))
    hb2 = doc_hayabusa(os.path.join(a.thu_muc, "hayabusa-benign.csv"))
    hb = pd.concat([hb1, hb2], ignore_index=True)
    print(f"Tong so canh bao (medium tro len): {len(hb)}")

    sk = pd.read_csv(os.path.join(a.thu_muc, "su_kien_phien.csv"), encoding="utf-8-sig")
    bp = pd.read_csv(os.path.join(a.thu_muc, "bang_phien.csv"), encoding="utf-8-sig")

    hb = ghep_chinh_xac(hb, sk)
    hb = ghep_mo_ho(hb, bp)

    khop = hb.dropna(subset=["Phien"]).copy()
    khop["Phien"] = khop["Phien"].astype(int)
    print(f"Tong canh bao khop duoc voi mot phien: {len(khop)} / {len(hb)}")

    phien_co_canh_bao = set(zip(khop["Tep"], khop["Phien"]))

    bp = bp.copy()
    bp["CoCanhBaoSigma"] = [
        (t, p) in phien_co_canh_bao for t, p in zip(bp["Tep"], bp["Phien"])
    ]

    bp.to_csv(a.ra, index=False, encoding="utf-8-sig")
    print(f"Da ghi {a.ra}")

    tan_cong = bp[bp["Loai"] == "tan_cong"]
    binh_thuong = bp[bp["Loai"] == "binh_thuong"]
    con_lai = bp[bp["Loai"] == "con_lai"]

    tp = int(tan_cong["CoCanhBaoSigma"].sum())
    fn = len(tan_cong) - tp
    fp = int(binh_thuong["CoCanhBaoSigma"].sum())
    tn = len(binh_thuong) - fp

    precision = tp / (tp + fp) if (tp + fp) else float("nan")
    recall = tp / (tp + fn) if (tp + fn) else float("nan")
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else float("nan")
    ty_le_bao_nham = fp / (fp + tn) if (fp + tn) else float("nan")

    print()
    print("=== Ket qua Sigma (Hayabusa, medium tro len) tren bo phat trien + log binh thuong ===")
    print(f"So phien tan_cong (nhan that): {len(tan_cong)}  -> TP={tp} FN={fn}")
    print(f"So phien binh_thuong: {len(binh_thuong)}  -> FP={fp} TN={tn}")
    print(f"So phien con_lai (khong ro nhan, LOAI TRU khoi do): {len(con_lai)}")
    print(f"Precision = {precision:.4f}")
    print(f"Recall    = {recall:.4f}")
    print(f"F1        = {f1:.4f}")
    print(f"Ty le bao nham (FP / (FP+TN)) = {ty_le_bao_nham:.6f}  ({fp}/{fp + tn})")

    print()
    print("Chi tiet theo ky thuat (tan_cong):")
    for kt, nhom in tan_cong.groupby("NhanThat"):
        dung = int(nhom["CoCanhBaoSigma"].sum())
        print(f"  {kt}: {dung}/{len(nhom)} phien duoc Sigma phat hien")


if __name__ == "__main__":
    main()
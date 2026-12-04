# -*- coding: utf-8 -*-
"""T2 tuan 8 (ban sua lan 4): ghep canh bao Hayabusa (Sigma) voi bang phien
cua agent (K3).

Ghep theo (Tep, EventID, UtcTime) - UtcTime lay tu truong EventData goc (qua
cot AllFieldInfo, profile all-field-info-verbose cua Hayabusa), KHONG dung
cot Timestamp mac dinh (do la TimeCreated, lech vai mili giay so voi UtcTime
that su duoc Sysmon ghi trong EventData, cung la gia tri ThoiGianUTC trong
su_kien_phien.csv).

Ghi chu: khong ghep theo RecordID duoc, vi doc_log.py (bo nap log cua agent)
va Hayabusa doc RecordID tu hai truong khac nhau trong EVTX: Hayabusa doc
truong EventRecordID goc nhung trong XML cua EVTX, con doc_log.py dung so
thu tu rieng khi nap file (khong doc EventRecordID). Hai gia tri nay khac
nhau nen khong the dung lam khoa ghep, du ghep theo may hay theo ten file.

TP duoc tinh theo dung ky thuat (MitreTags chua dung ma NhanThat), khong chi
"co canh bao bat ky". Phien tan_cong co canh bao nhung sai ky thuat: tinh FN
(bo sot ky thuat dung) VA FP (bao nham ky thuat sai), theo quy tac cua agent.
"""
import argparse
import os

import pandas as pd

GOC_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def lay_utctime(s):
    if not isinstance(s, str):
        return None
    for doan in s.split("¦"):
        doan = doan.strip()
        if doan.startswith("UtcTime:"):
            return doan[len("UtcTime:"):].strip()
    return None


def doc_hayabusa(duong_dan):
    df = pd.read_csv(duong_dan, encoding="utf-8-sig")
    df["KyThuat"] = df["MitreTags"].fillna("").apply(
        lambda s: [t.strip() for t in s.split("¦") if t.strip()]
    )
    df["Tep"] = df["EvtxFile"].apply(
        lambda p: os.path.basename(str(p)) if pd.notna(p) else None
    )
    df["UtcTime"] = df["AllFieldInfo"].apply(lay_utctime)
    return df


def ghep_chinh_xac(hb, sk):
    sk2 = sk.rename(columns={"ThoiGianUTC": "UtcTime"})[
        ["Tep", "EventID", "UtcTime", "Phien"]
    ]
    return hb.merge(sk2, on=["Tep", "EventID", "UtcTime"], how="left")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--thu-muc", default=os.path.join(GOC_REPO, "output", "bang_phien"))
    ap.add_argument("--ra", default=os.path.join(GOC_REPO, "output", "bang_phien", "so_sanh_sigma.csv"))
    ap.add_argument("--loai-tru-tep", nargs="*", default=[],
                     help="Basename file se bi loai khoi pham vi tinh chi so rieng (vd: file da dung de chinh agent)")
    a = ap.parse_args()

    hb1 = doc_hayabusa(os.path.join(a.thu_muc, "hayabusa-bo-phat-trien.csv"))
    hb2 = doc_hayabusa(os.path.join(a.thu_muc, "hayabusa-benign.csv"))
    hb = pd.concat([hb1, hb2], ignore_index=True)
    tong_canh_bao = len(hb)
    print(f"Tong so canh bao (medium tro len): {tong_canh_bao}")
    thieu_utctime = hb["UtcTime"].isna().sum()
    print(f"  Thieu UtcTime trong AllFieldInfo (canh bao tren su kien khong co EventData, "
          f"vi du khong phai Sysmon): {thieu_utctime}")

    sk = pd.read_csv(os.path.join(a.thu_muc, "su_kien_phien.csv"), encoding="utf-8-sig")
    bp = pd.read_csv(os.path.join(a.thu_muc, "bang_phien.csv"), encoding="utf-8-sig")
    # Chuan hoa Tep ve basename (bo thu muc con) de khop voi Tep cua Hayabusa
    # (doc_hayabusa() cung lay basename) - can thiet vi bo thu co file tan cong
    # nam trong thu muc con theo ky thuat (evtx-samples/<Ky thuat>/...).
    sk["Tep"] = sk["Tep"].apply(os.path.basename)
    bp["Tep"] = bp["Tep"].apply(os.path.basename)

    khoa_sk = set(zip(sk["Tep"], sk["EventID"], sk["ThoiGianUTC"]))
    hb["CoKhop"] = [
        (t, e, u) in khoa_sk for t, e, u in zip(hb["Tep"], hb["EventID"], hb["UtcTime"])
    ]
    so_khong_khop = int((~hb["CoKhop"]).sum())
    print(f"  Canh bao khong ghep duoc voi phien nao (Tep+EventID+UtcTime khong co trong "
          f"su_kien_phien.csv): {so_khong_khop} / {tong_canh_bao}")

    hb = ghep_chinh_xac(hb, sk)
    print(f"So dong sau khi ghep (phai = {tong_canh_bao} neu khong bi nhan ban do trung "
          f"(Tep,EventID,UtcTime) trong su_kien_phien.csv): {len(hb)}")

    khop = hb.dropna(subset=["Phien"]).copy()
    khop["Phien"] = khop["Phien"].astype(int)

    ky_thuat_theo_phien = {}
    for tep, phien, ky_thuat in zip(khop["Tep"], khop["Phien"], khop["KyThuat"]):
        ky_thuat_theo_phien.setdefault((tep, phien), set()).update(ky_thuat)

    bp = bp.copy()
    bp["KyThuatSigma"] = [
        ky_thuat_theo_phien.get((t, p), set()) for t, p in zip(bp["Tep"], bp["Phien"])
    ]
    bp["CoCanhBaoBatKy"] = bp["KyThuatSigma"].apply(len) > 0
    bp["CoCanhBaoDungKyThuat"] = [
        (nhan in ks) if nhan and isinstance(nhan, str) else False
        for nhan, ks in zip(bp["NhanThat"], bp["KyThuatSigma"])
    ]

    bp_ra = bp.drop(columns=["KyThuatSigma"]).copy()
    bp_ra["KyThuatSigma"] = [";".join(sorted(ks)) for ks in bp["KyThuatSigma"]]
    bp_ra.to_csv(a.ra, index=False, encoding="utf-8-sig")
    print(f"\nDa ghi {a.ra}")

    tan_cong = bp[bp["Loai"] == "tan_cong"]
    binh_thuong = bp[bp["Loai"] == "binh_thuong"]
    con_lai = bp[bp["Loai"] == "con_lai"]

    tp_bat_ky = int(tan_cong["CoCanhBaoBatKy"].sum())
    fn_bat_ky = len(tan_cong) - tp_bat_ky
    fp_bat_ky = int(binh_thuong["CoCanhBaoBatKy"].sum())
    tn_bat_ky = len(binh_thuong) - fp_bat_ky

    tp = int(tan_cong["CoCanhBaoDungKyThuat"].sum())
    fn = len(tan_cong) - tp
    sai_ky_thuat = tan_cong[~tan_cong["CoCanhBaoDungKyThuat"] & tan_cong["CoCanhBaoBatKy"]]
    fp_tu_tan_cong_sai = len(sai_ky_thuat)
    fp_tu_binh_thuong = int(binh_thuong["CoCanhBaoBatKy"].sum())
    fp = fp_tu_binh_thuong + fp_tu_tan_cong_sai
    tn = len(binh_thuong) - fp_tu_binh_thuong

    def tinh_chi_so(tp, fn, fp):
        precision = tp / (tp + fp) if (tp + fp) else float("nan")
        recall = tp / (tp + fn) if (tp + fn) else float("nan")
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else float("nan")
        return precision, recall, f1

    p1, r1, f1_1 = tinh_chi_so(tp_bat_ky, fn_bat_ky, fp_bat_ky)
    p2, r2, f1_2 = tinh_chi_so(tp, fn, fp)
    ty_le_bao_nham_binh_thuong = fp_tu_binh_thuong / (fp_tu_binh_thuong + tn) if (fp_tu_binh_thuong + tn) else float("nan")

    print()
    print("=== (1) Co canh bao Sigma bat ky (khong phan biet dung/sai ky thuat) ===")
    print(f"tan_cong: TP={tp_bat_ky} FN={fn_bat_ky} / {len(tan_cong)}")
    print(f"binh_thuong: FP={fp_bat_ky} TN={tn_bat_ky} / {len(binh_thuong)}")
    print(f"Precision={p1:.4f}  Recall={r1:.4f}  F1={f1_1:.4f}")

    print()
    print("=== (2) Dung ky thuat (chinh thuc, theo MitreTags == NhanThat) ===")
    print(f"TP (dung ky thuat) = {tp}")
    print(f"FN (bo sot ky thuat dung, gom ca truong hop co canh bao sai ky thuat) = {fn}")
    print(f"  trong do co canh bao nhung SAI ky thuat: {fp_tu_tan_cong_sai} phien")
    print(f"FP tu binh_thuong (co canh bao bat ky) = {fp_tu_binh_thuong}")
    print(f"FP tong (binh_thuong + tan_cong sai ky thuat) = {fp}")
    print(f"TN (binh_thuong, khong canh bao) = {tn}")
    print(f"Precision={p2:.4f}  Recall={r2:.4f}  F1={f1_2:.4f}")
    print(f"Ty le bao nham tren binh_thuong (FP_binh_thuong/(FP_binh_thuong+TN)) = {ty_le_bao_nham_binh_thuong:.6f}")

    print()
    print(f"So phien con_lai (khong ro nhan, LOAI TRU khoi do): {len(con_lai)}")

    print()
    print("Chi tiet theo ky thuat (tan_cong, dung ky thuat):")
    for kt, nhom in tan_cong.groupby("NhanThat"):
        dung = int(nhom["CoCanhBaoDungKyThuat"].sum())
        bat_ky = int(nhom["CoCanhBaoBatKy"].sum())
        print(f"  {kt}: dung ky thuat {dung}/{len(nhom)}, co canh bao bat ky {bat_ky}/{len(nhom)}")


    if a.loai_tru_tep:
        loai_tru = set(a.loai_tru_tep)
        print()
        print(f"=== Pham vi chua dung de chinh (da loai {len(loai_tru)} file: "
              f"{', '.join(sorted(loai_tru))}) ===")
        bp3 = bp[~bp["Tep"].isin(loai_tru)].copy()
        tan_cong3 = bp3[bp3["Loai"] == "tan_cong"]
        binh_thuong3 = bp3[bp3["Loai"] == "binh_thuong"]
        con_lai3 = bp3[bp3["Loai"] == "con_lai"]

        tp_bat_ky3 = int(tan_cong3["CoCanhBaoBatKy"].sum())
        fn_bat_ky3 = len(tan_cong3) - tp_bat_ky3
        fp_bat_ky3 = int(binh_thuong3["CoCanhBaoBatKy"].sum())
        tn_bat_ky3 = len(binh_thuong3) - fp_bat_ky3

        tp3 = int(tan_cong3["CoCanhBaoDungKyThuat"].sum())
        fn3 = len(tan_cong3) - tp3
        sai_ky_thuat3 = tan_cong3[~tan_cong3["CoCanhBaoDungKyThuat"] & tan_cong3["CoCanhBaoBatKy"]]
        fp_tu_tan_cong_sai3 = len(sai_ky_thuat3)
        fp_tu_binh_thuong3 = int(binh_thuong3["CoCanhBaoBatKy"].sum())
        fp3 = fp_tu_binh_thuong3 + fp_tu_tan_cong_sai3
        tn3 = len(binh_thuong3) - fp_tu_binh_thuong3

        p1b, r1b, f1_1b = tinh_chi_so(tp_bat_ky3, fn_bat_ky3, fp_bat_ky3)
        p2b, r2b, f1_2b = tinh_chi_so(tp3, fn3, fp3)
        ty_le3 = fp_tu_binh_thuong3 / (fp_tu_binh_thuong3 + tn3) if (fp_tu_binh_thuong3 + tn3) else float("nan")

        print()
        print("--- (1) Co canh bao Sigma bat ky ---")
        print(f"tan_cong: TP={tp_bat_ky3} FN={fn_bat_ky3} / {len(tan_cong3)}")
        print(f"binh_thuong: FP={fp_bat_ky3} TN={tn_bat_ky3} / {len(binh_thuong3)}")
        print(f"Precision={p1b:.4f}  Recall={r1b:.4f}  F1={f1_1b:.4f}")

        print()
        print("--- (2) Dung ky thuat ---")
        print(f"TP={tp3} FN={fn3} (trong do co canh bao sai ky thuat: {fp_tu_tan_cong_sai3})")
        print(f"FP={fp3} (tu binh_thuong {fp_tu_binh_thuong3} + tu tan_cong sai ky thuat "
              f"{fp_tu_tan_cong_sai3})  TN={tn3}")
        print(f"Precision={p2b:.4f}  Recall={r2b:.4f}  F1={f1_2b:.4f}")
        print(f"Ty le bao nham tren binh_thuong = {ty_le3:.6f}")
        print(f"So phien con_lai (loai tru): {len(con_lai3)}")

        print()
        print("Chi tiet theo ky thuat (pham vi chua dung de chinh):")
        for kt, nhom in tan_cong3.groupby("NhanThat"):
            dung = int(nhom["CoCanhBaoDungKyThuat"].sum())
            bat_ky = int(nhom["CoCanhBaoBatKy"].sum())
            print(f"  {kt}: dung ky thuat {dung}/{len(nhom)}, co canh bao bat ky {bat_ky}/{len(nhom)}")


if __name__ == "__main__":
    main()

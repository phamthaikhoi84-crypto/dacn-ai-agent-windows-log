# -*- coding: utf-8 -*-
"""Trả lời câu hỏi "bỏ ngưỡng ở bước 2 thì agent bắt thêm được bao nhiêu phiên" (góp ý ngày 26/12/2026).

Với mỗi phiên của bộ thử: tính điểm bước 2 và kiểm dấu vết của CẢ 8 kỹ thuật (bình thường agent chỉ kiểm các ứng viên
đạt ngưỡng), rồi thử nhiều mức ngưỡng. Đây là PHÂN TÍCH THÊM sau khi đã biết kết quả bộ thử, chỉ để tìm nguyên nhân,
KHÔNG dùng để chọn ngưỡng mới và không thay số đo chính thức. Không gọi SLM.

  python src\\kiem_tran_dau_vet.py --thu-muc D:\\DoAnChuyenNganh\\log D:\\DoAnChuyenNganh\\log-binh-thuong --cache output\\do-cuoi-goc
"""
import argparse
import os

import agent
import danh_gia
import train
from dau_vet import DAU_VET
from gom_phien import gom_phien
from ky_hieu import loai_quyen, loc_su_kien, rut_gon_chuoi


def su_kien_dau_vet(con):
    """Chạy điều kiện dấu vết một lần trên cả file (nhanh hơn chạy từng phiên). Trả về {mã: tập khóa sự kiện}."""
    quyen = [q for (q,) in con.execute("SELECT DISTINCT quyen FROM su_kien WHERE event_id = 10").fetchall()
             if loai_quyen(q) in ("DAY_DU", "DOC_BO_NHO")]
    con.execute("CREATE OR REPLACE TEMP TABLE quyen_doc (q VARCHAR)")
    if quyen:
        con.executemany("INSERT INTO quyen_doc VALUES (?)", [(q,) for q in quyen])
    con.execute("CREATE OR REPLACE TEMP VIEW ca_file AS SELECT *, coalesce(quyen IN (SELECT q FROM quyen_doc), false) "
                "AS doc_bo_nho FROM su_kien")
    return {ma: {tuple(r) for r in con.execute(f"SELECT nguon, may, record_id FROM ca_file WHERE ({ds[0][1]})").fetchall()}
            for ma, ds in DAU_VET.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bo-thu", default=os.path.join(danh_gia.GOC_REPO, "data", "bo-thu.csv"))
    ap.add_argument("--thu-muc", nargs="+", required=True)
    ap.add_argument("--cache", required=True)
    a = ap.parse_args()
    mh = agent.nap_mo_hinh(os.path.join(danh_gia.GOC_REPO, "models", "mau_chuoi.json"))
    phien = []
    for t in danh_gia.doc_bo_thu(a.bo_thu)[0]:
        if t["da_chinh"]:
            continue
        con = danh_gia.mo_csdl(danh_gia.tim_file(t["tep"], a.thu_muc), a.cache)
        khoa_dv = su_kien_dau_vet(con)
        for so, (_, ds) in enumerate(gom_phien(con)[0], 1):
            if t["loai"] == "tan_cong" and so not in t["nhan"]:
                continue
            seq = [k for k, _ in rut_gon_chuoi(loc_su_kien(ds))]
            khoa = {(e["nguon"], e["may"], e["record_id"]) for e in ds}
            phien.append({"tep": os.path.basename(t["tep"]), "so": so, "nhan": ";".join(t["nhan"].get(so, [])),
                          "diem": train.diem_chuoi(seq, mh) if seq else {}, "du": [m for m in khoa_dv if khoa_dv[m] & khoa]})
        con.close()
    tc, bt = [p for p in phien if p["nhan"]], [p for p in phien if not p["nhan"]]
    print(f"\nPhiên tấn công có dấu vết của đúng kỹ thuật: {sum(p['nhan'] in p['du'] for p in tc)}/{len(tc)}")
    for p in tc:
        if p["nhan"] not in p["du"]:
            print(f"   ngoài tầm bộ dấu vết: {p['nhan']:<10} {p['tep']} phiên {p['so']}")

    def chon(p, ng):
        c = [m for m in p["du"] if p["diem"].get(m, 0.0) >= ng]
        return max(c, key=lambda m: p["diem"].get(m, 0.0)) if c else None

    print("\nNgưỡng | Đúng | Sai mã | Báo nhầm")
    for ng in (0.5, 0.4, 0.3, 0.2, 0.1, 0.0):
        k = [chon(p, ng) for p in tc]
        print(f"{ng:6} | {sum(x == p['nhan'] for x, p in zip(k, tc)):4} | "
              f"{sum(bool(x) and x != p['nhan'] for x, p in zip(k, tc)):6} | {sum(bool(chon(p, ng)) for p in bt)}/{len(bt)}")


if __name__ == "__main__":
    main()

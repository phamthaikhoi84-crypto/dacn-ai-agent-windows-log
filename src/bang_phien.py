# -*- coding: utf-8 -*-
"""K3 tuần 8: xuất BẢNG PHIÊN để gán cảnh báo Sigma (Hayabusa/Chainsaw) vào đúng phiên mà agent được chấm.

Số thứ tự phiên giống hệt danh_gia.py: chạy gom_phien trên RIÊNG từng file, đánh số 1, 2, 3... theo thứ tự
gom_phien trả về. File có số phiên khác cột SoPhien của bộ đo thì bị BỎ (như danh_gia.py), vì số thứ tự đã lệch.

Ra 2 file (mặc định trong output/bang_phien/):
  bang_phien.csv     mỗi phiên 1 dòng:
                     Tep, Phien, May, LogonId, NguoiDung, BatDauUTC, KetThucUTC, SoSuKien, Loai, NhanThat
                     Loai: tan_cong (phiên được gán nhãn) | con_lai (phiên khác trong file tấn công) | binh_thuong
  su_kien_phien.csv  mỗi sự kiện agent đọc được 1 dòng: Tep, May, RecordID, EventID, ThoiGianUTC, Phien
                     -> gán cảnh báo theo (May, RecordID, EventID) là CHÍNH XÁC, không phụ thuộc giờ.

Cách gán cảnh báo Sigma vào phiên (đề xuất cho T2):
  1. Tra su_kien_phien.csv theo (May, RecordID, EventID), với May = cột Computer của Hayabusa.
     KHÔNG ghép theo giờ: giờ ở đây là UtcTime của Sysmon, còn Timestamp của Hayabusa là TimeCreated của
     Windows; hai giờ này lệch nhau vài mili giây ở khoảng 98% sự kiện (đã đo trên log T1 và log Dũng).
  2. Không tra được (vd sự kiện agent không đọc như Event 4688, 4624): lấy phiên cùng máy có
     BatDauUTC <= thời điểm cảnh báo <= KetThucUTC; nhiều phiên trùng giờ thì ghi tất cả và đánh dấu "mo_ho".
  Giờ trong bảng là UTC (UtcTime của Sysmon). Hayabusa mặc định in giờ máy: chạy Hayabusa với --UTC.

Cách chạy (PowerShell, ở thư mục gốc repo, không cần Ollama):
  python src\\bang_phien.py --thu-muc <thư mục chứa các file .evtx của bộ phát triển và log bình thường>
  python src\\bang_phien.py --bo-thu data\\bo-thu.csv --thu-muc ... --ra output\\bang_phien_bo_thu   (đo cuối)
Dùng chung bộ nhớ đệm DuckDB với danh_gia.py (output/danh_gia/cache), file đã nạp thì không đọc lại .evtx.
"""
import argparse
import csv
import os
import sys

import danh_gia
from gom_phien import gom_phien

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

GOC_REPO = danh_gia.GOC_REPO


def main():
    ap = argparse.ArgumentParser(description="Xuất bảng phiên (đánh số như danh_gia.py) để gán cảnh báo Sigma")
    ap.add_argument("--bo-thu", default=os.path.join(GOC_REPO, "data", "bo-phat-trien-so-sanh-v1-v2.csv"),
                    help="bộ đo (mặc định: bộ phát triển + log Dũng + log Thiên tuần 1, đúng bộ của K2/T2)")
    ap.add_argument("--thu-muc", nargs="+", required=True, help="các thư mục chứa file log (tìm cả thư mục con)")
    ap.add_argument("--ra", default=os.path.join(GOC_REPO, "output", "bang_phien"))
    ap.add_argument("--cache", default=os.path.join(GOC_REPO, "output", "danh_gia"),
                    help="thư mục chứa cache/ của danh_gia.py (dùng lại log đã nạp)")
    a = ap.parse_args()

    cac_tep, bo_qua = danh_gia.doc_bo_thu(a.bo_thu)
    print(f"Bộ đo: {a.bo_thu} | {len(cac_tep)} file | bỏ qua {len(bo_qua)} dòng (còn 'can kiem tra'...)")
    os.makedirs(a.ra, exist_ok=True)
    f_phien = open(os.path.join(a.ra, "bang_phien.csv"), "w", encoding="utf-8-sig", newline="")
    f_sk = open(os.path.join(a.ra, "su_kien_phien.csv"), "w", encoding="utf-8-sig", newline="")
    w_phien, w_sk = csv.writer(f_phien), csv.writer(f_sk)
    w_phien.writerow(["Tep", "Phien", "May", "LogonId", "NguoiDung", "BatDauUTC", "KetThucUTC", "SoSuKien",
                      "Loai", "NhanThat"])
    w_sk.writerow(["Tep", "May", "RecordID", "EventID", "ThoiGianUTC", "Phien"])

    loi, tong_phien = [], 0
    for t in cac_tep:
        duong = danh_gia.tim_file(t["tep"], a.thu_muc)
        if not duong:
            loi.append((t["tep"], f"không tìm thấy file trong {a.thu_muc}"))
            continue
        print(f"  {t['tep']} ...", flush=True)
        con = danh_gia.mo_csdl(duong, a.cache)
        phien_list, _, _ = gom_phien(con)
        con.close()
        if len(phien_list) != t["so_phien"]:
            loi.append((t["tep"], f"gom được {len(phien_list)} phiên, bộ đo ghi SoPhien = {t['so_phien']}: "
                                  f"số thứ tự lệch, BỎ (agent cũng không được chấm trên file này)"))
            continue
        for so, ((may, logon), ds) in enumerate(phien_list, 1):
            if t["loai"] == "binh_thuong":
                loai, nhan = "binh_thuong", ""
            elif so in t["nhan"]:
                loai, nhan = "tan_cong", ";".join(sorted(t["nhan"][so]))
            else:
                loai, nhan = "con_lai", ""
            w_phien.writerow([t["tep"], so, may, logon, ds[0]["nguoi_dung"] or "",
                              f"{ds[0]['thoi_gian']:%Y-%m-%d %H:%M:%S.%f}"[:23],
                              f"{ds[-1]['thoi_gian']:%Y-%m-%d %H:%M:%S.%f}"[:23], len(ds), loai, nhan])
            for e in ds:
                w_sk.writerow([t["tep"], e["may"], e["record_id"], e["event_id"],
                               f"{e['thoi_gian']:%Y-%m-%d %H:%M:%S.%f}"[:23], so])
        tong_phien += len(phien_list)
        print(f"     {len(phien_list)} phiên", flush=True)
    f_phien.close()
    f_sk.close()

    print(f"\nĐã ghi {tong_phien} phiên vào {os.path.join(a.ra, 'bang_phien.csv')}")
    print(f"       và từng sự kiện vào {os.path.join(a.ra, 'su_kien_phien.csv')}")
    for tep, ly_do in loi:
        print(f"  BỎ {tep}: {ly_do}")


if __name__ == "__main__":
    main()

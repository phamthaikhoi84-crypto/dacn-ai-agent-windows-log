"""Kiểm tra tự động cho dấu vết, gom phiên, bước kiểm chứng và tham số dòng lệnh. Không cần Ollama, không cần file log.

Cách chạy (PowerShell thường, đứng ở thư mục gốc repo):
  python -m unittest discover tests -v
"""
import os
import sys
import unittest
from datetime import datetime, timedelta

import duckdb

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

import agent                                      # noqa: E402
import dacn                                       # noqa: E402
import dau_vet                                    # noqa: E402
import dieu_tra                                   # noqa: E402
from doc_log import COT, TAO_BANG                 # noqa: E402
from gom_phien import gom_phien                   # noqa: E402

GIO = datetime(2026, 11, 24, 17, 0, 0)
S32 = "C:\\Windows\\System32\\"
PS = S32 + "WindowsPowerShell\\v1.0\\powershell.exe"
LSASS = S32 + "lsass.exe"


def su_kien(so, eid, image, lenh=None, doi_tuong=None, quyen=None, giay=0, guid="{p1}", cha="{goc}", logon="0x1", may="PC1"):
    """Một sự kiện đủ 14 cột như doc_log trả về."""
    la_1 = eid == 1
    return dict(zip(COT, ("thu.evtx", so, GIO + timedelta(seconds=giay), eid, may, guid, cha if la_1 else None, image,
                          S32 + "cmd.exe" if la_1 else None, lenh, "PC1\\an" if la_1 else None,
                          logon if la_1 else None, doi_tuong, quyen)))


def nap(cac_e):
    """Nạp sự kiện vào bảng su_kien trong bộ nhớ, như agent làm sau khi đọc log."""
    con = duckdb.connect()
    con.execute(TAO_BANG)
    con.executemany(f"INSERT INTO su_kien VALUES ({','.join('?' * len(COT))})", [[e[c] for c in COT] for e in cac_e])
    return con


def du(ma, *cac_e):
    return dau_vet.kiem_tra(nap(cac_e), ma, list(cac_e))["du"]


class DauVet(unittest.TestCase):
    """Mỗi kỹ thuật: một trường hợp phải khớp và một trường hợp gần giống nhưng không được khớp."""

    def test_t1003_001(self):
        self.assertTrue(du("T1003.001", su_kien(1, 10, "C:\\Temp\\a.exe", doi_tuong=LSASS, quyen="0x1010")))
        self.assertFalse(du("T1003.001", su_kien(1, 10, S32 + "svchost.exe", doi_tuong=LSASS, quyen="0x1000")))

    def test_t1003_001_bo_qua_tien_trinh_khoi_dong(self):
        self.assertFalse(du("T1003.001", su_kien(1, 10, S32 + "wininit.exe", doi_tuong=LSASS, quyen="0x1fffff")))

    def test_t1021_001(self):
        self.assertTrue(du("T1021.001", su_kien(1, 3, "C:\\Temp\\a.exe", doi_tuong="10.0.0.5:3389")))
        self.assertFalse(du("T1021.001", su_kien(1, 3, "C:\\Temp\\a.exe", doi_tuong="10.0.0.5:443")))

    def test_t1053_005(self):
        self.assertTrue(du("T1053.005", su_kien(1, 1, S32 + "schtasks.exe", "schtasks.exe /create /tn a /tr b.exe")))
        self.assertFalse(du("T1053.005", su_kien(1, 1, S32 + "schtasks.exe", "schtasks.exe /query")))

    def test_t1059_001(self):
        self.assertTrue(du("T1059.001", su_kien(1, 1, PS, "powershell.exe -enc JgAgACgA")))
        self.assertFalse(du("T1059.001", su_kien(1, 1, PS, "powershell.exe Get-Date")))

    def test_t1070_001(self):
        self.assertTrue(du("T1070.001", su_kien(1, 1, S32 + "wevtutil.exe", "wevtutil.exe cl Application")))
        self.assertFalse(du("T1070.001", su_kien(1, 1, S32 + "wevtutil.exe", "wevtutil.exe epl Application a.evtx")))

    def test_t1105(self):
        self.assertTrue(du("T1105", su_kien(1, 1, S32 + "certutil.exe", "certutil.exe -urlcache -f http://a/b.txt b.txt")))
        self.assertFalse(du("T1105", su_kien(1, 1, S32 + "certutil.exe", "certutil.exe -hashfile b.txt")))

    def test_t1136_001(self):
        self.assertTrue(du("T1136.001", su_kien(1, 1, S32 + "net.exe", "net.exe user thu MatKhau1! /add")))
        self.assertFalse(du("T1136.001", su_kien(1, 1, S32 + "net.exe", "net.exe user")))

    def test_t1547_001(self):
        khoa = "HKU\\S-1\\Software\\Microsoft\\Windows\\CurrentVersion\\Run\\a"
        self.assertTrue(du("T1547.001", su_kien(1, 13, S32 + "reg.exe", doi_tuong=khoa)))
        self.assertFalse(du("T1547.001", su_kien(1, 12, S32 + "reg.exe", doi_tuong=khoa)), "xóa khóa không phải dấu vết")


class GomPhien(unittest.TestCase):
    def gom(self, *cac_e):
        return [len(ds) for _, ds in gom_phien(nap(cac_e))[0]]

    def test_cung_dang_nhap_gan_nhau(self):
        self.assertEqual(self.gom(su_kien(1, 1, PS, "a"), su_kien(2, 1, PS, "b", giay=299, guid="{p2}")), [2])

    def test_cach_qua_300_giay_thi_tach(self):
        self.assertEqual(self.gom(su_kien(1, 1, PS, "a"), su_kien(2, 1, PS, "b", giay=301, guid="{p2}")), [1, 1])

    def test_khac_dang_nhap_thi_tach(self):
        self.assertEqual(self.gom(su_kien(1, 1, PS, "a"), su_kien(2, 1, PS, "b", guid="{p2}", logon="0x2")), [1, 1])

    def test_su_kien_khong_co_logon_id_theo_tien_trinh(self):
        self.assertEqual(self.gom(su_kien(1, 1, PS, "a"), su_kien(2, 10, PS, doi_tuong=LSASS, quyen="0x1010", giay=1)), [2])


class KiemChung(unittest.TestCase):
    """Bước 5: Python quyết định, SLM chỉ đề xuất. L1 là dòng tạo tiến trình, L2 là dòng đọc bộ nhớ LSASS."""

    def setUp(self):
        self.ds = [su_kien(1, 1, "C:\\Temp\\a.exe", "a.exe"),
                   su_kien(2, 10, "C:\\Temp\\a.exe", doi_tuong=LSASS, quyen="0x1fffff", giay=1)]
        con = nap(self.ds)
        ung_vien = ["T1003.001", "T1053.005"]
        dv = {m: dau_vet.kiem_tra(con, m, self.ds) for m in ung_vien}
        bang = dieu_tra.BangDong(agent.dong_day_du)
        bang.them(self.ds)
        self.cc = dieu_tra.CongCu(con, "PC1", "0x1", self.ds, ung_vien, dv, bang)

    def goi(self, ma, bang_chung):
        return self.cc.ket_luan({"ma": ma, "bang_chung": bang_chung})

    def test_nhan_khi_du_ba_dieu_kien(self):
        nhan, _, kq = self.goi("T1003.001", [2])
        self.assertTrue(nhan)
        self.assertEqual(kq["ma"], "T1003.001")

    def test_tu_choi_ma_ngoai_ung_vien(self):
        nhan, ly_do, kq = self.goi("T1105", [2])
        self.assertFalse(nhan)
        self.assertIsNone(kq)
        self.assertIn("không nằm trong danh sách ứng viên", ly_do)

    def test_tu_choi_ma_thieu_dau_vet(self):
        nhan, ly_do, _ = self.goi("T1053.005", [1])
        self.assertFalse(nhan)
        self.assertIn("thiếu dấu vết bắt buộc", ly_do)

    def test_tu_choi_dong_khong_phai_dau_vet(self):
        nhan, ly_do, _ = self.goi("T1003.001", [1])
        self.assertFalse(nhan)
        self.assertIn("L2", ly_do)

    def test_tu_choi_dong_khong_co_that(self):
        nhan, ly_do, _ = self.goi("T1003.001", [99])
        self.assertFalse(nhan)
        self.assertIn("số dòng có thật", ly_do)

    def test_binh_thuong_bi_hoi_lai_mot_lan(self):
        self.assertFalse(self.goi("BINH_THUONG", [])[0])
        self.assertTrue(self.goi("BINH_THUONG", [])[0])


class KhuonJson(unittest.TestCase):
    def test_cong_cu_bi_khoa_khong_con_trong_khuon(self):
        k = dieu_tra.khuon_json(["tra_mitre", "ket_luan"])
        self.assertEqual(k["properties"]["hanh_dong"]["enum"], ["tra_mitre", "ket_luan"])

    def test_luot_cuoi_chi_chon_ung_vien(self):
        k = dieu_tra.khuon_json(["ket_luan"], so_dong=5, ung_vien=["T1003.001"])
        self.assertEqual(k["properties"]["ma"]["enum"], ["T1003.001", "BINH_THUONG"])
        self.assertEqual(k["properties"]["bang_chung"]["items"]["maximum"], 5)
        self.assertIn("bang_chung", k["required"])


class ThamSoDongLenh(unittest.TestCase):
    def test_thu_muc_bao_cao_khong_bi_coi_la_file_log(self):
        ts = ["a.evtx", "--dieu-tra", "--so-luot", "6", "--canh-bao", "--bao-cao", "ket-qua"]
        self.assertEqual(dacn.duong_dan_trong(ts), ["a.evtx"])


if __name__ == "__main__":
    unittest.main()

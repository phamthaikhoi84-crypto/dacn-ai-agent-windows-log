# -*- coding: utf-8 -*-
"""Bước 4 dạng agent: VÒNG LẶP ĐIỀU TRA (tuần 8, K1).

Thay cho việc hỏi SLM một lần, SLM tự chọn công cụ, Python chạy công cụ rồi trả kết quả,
lặp đến khi SLM gọi ket_luan và kết luận qua được bước kiểm chứng (tối đa SO_LUOT_TOI_DA lượt).

Mỗi lượt SLM trả về đúng một JSON:
    {"giai_thich": "...", "hanh_dong": "<tên>", <tham số>}

  hanh_dong       tham số                       Python làm gì
  tra_event_id    id                            trả ý nghĩa Event ID (bảng EVENT_ID bên dưới)
  tra_mitre       ma                            tên, mô tả ngắn, dấu vết bắt buộc, cách phân biệt với hoạt động bình thường
  lay_log_quanh   thoi_diem ("L5"/"HH:MM:SS"),  lấy sự kiện từ DuckDB cùng máy, cùng LogonId, trong ± phút
                  phut
  kiem_dau_vet    ma                            chạy dấu vết bắt buộc (dau_vet.DAU_VET) trên phiên
  ket_luan        ma (mã hoặc BINH_THUONG),     kết thúc, nếu qua kiểm chứng
                  bang_chung (số dòng)

Kiểm chứng ket_luan (không đổi so với bước 5 cũ, thêm điều kiện về dòng bằng chứng):
  - mã nằm trong danh sách ứng viên của bước 2-3,
  - phiên đủ dấu vết bắt buộc của mã đó (bước 3),
  - bang_chung là số dòng có thật, và ít nhất một dòng là sự kiện thỏa dấu vết bắt buộc của mã đó.
  Không qua thì trả lý do cho SLM, SLM điều tra tiếp trong số lượt còn lại.
  BINH_THUONG: chấp nhận, nhưng agent.py vẫn ghi phiên là CHƯA XÁC NHẬN (SLM_BINH_THUONG), như bước 5 cũ:
  SLM chỉ được chặn kết luận, không được giấu phiên.
Hết lượt mà chưa có kết luận qua kiểm chứng: HET_LUOT (agent.py ghi CHƯA XÁC NHẬN).

Không dùng framework: gọi thẳng API /api/chat của Ollama, ép định dạng JSON bằng tham số "format",
nên chạy được với cả 4 SLM của nhóm (đổi bằng biến môi trường SLM_MODEL như slm.py).

Gọi từ agent.py (cờ --dieu-tra). Không sửa slm.py, chỉ dùng lại địa chỉ Ollama, tên mô hình,
tên 8 kỹ thuật và hàm đọc JSON của slm.py.
"""
import json
import re
import socket
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta

import dau_vet
import slm
from doc_log import COT
from ky_hieu import giu_lai

SO_LUOT_TOI_DA = 6
SO_DONG_BAN_DAU = 30          # số dòng log đưa cho SLM ở lượt đầu (chọn quanh dấu vết, như bước 4 cũ)
SO_DONG_MOI_LAN_LAY = 20      # lay_log_quanh trả tối đa chừng này dòng mới mỗi lần, gần thời điểm nhất trước
PHUT_TOI_DA = 30
CUA_SO_GIAY = 60              # cửa sổ chọn dòng lượt đầu (giống agent.CUA_SO_GIAY_SLM)
SO_BAC_TIEN_TRINH = 3
NUM_CTX = 8192
SO_TOKEN_TRA_LOI = 512

HANH_DONG = ["tra_event_id", "tra_mitre", "lay_log_quanh", "kiem_dau_vet", "ket_luan"]

# ---------------------------------------------------------------- bảng tra cho 2 công cụ tra cứu
EVENT_ID = {
    1: "Sysmon 1 - Tạo tiến trình: ghi chương trình được chạy (Image), dòng lệnh (CommandLine), tiến trình cha, "
       "người dùng, LogonId. Dùng để biết ai chạy lệnh gì, từ đâu.",
    3: "Sysmon 3 - Kết nối mạng: tiến trình nào kết nối tới địa chỉ, cổng nào (ví dụ :3389 là RDP, :445 là SMB, "
       ":5985/:5986 là WinRM).",
    5: "Sysmon 5 - Tiến trình kết thúc.",
    7: "Sysmon 7 - Nạp DLL vào tiến trình (Image nạp ImageLoaded).",
    8: "Sysmon 8 - CreateRemoteThread: tiến trình tạo luồng trong tiến trình khác, hay gặp khi tiêm mã.",
    10: "Sysmon 10 - Mở tiến trình khác (ProcessAccess). GrantedAccess là quyền xin: có bit 0x10 (PROCESS_VM_READ) "
        "là ĐỌC ĐƯỢC bộ nhớ; 0x1fffff là toàn quyền. Mở lsass.exe với quyền đọc bộ nhớ là dấu hiệu lấy mật khẩu "
        "(T1003.001). Quyền 0x1000, 0x1400 chỉ truy vấn thông tin, thường do Defender/phần mềm hệ thống.",
    11: "Sysmon 11 - Tạo file (TargetFilename). File trong ...\\Start Menu\\Programs\\Startup\\ sẽ tự chạy khi đăng "
        "nhập; file .dmp có thể là bản dump bộ nhớ.",
    12: "Sysmon 12 - Tạo hoặc xóa khóa registry. Khóa ...\\CurrentVersion\\Run, \\RunOnce làm chương trình tự chạy "
        "khi đăng nhập.",
    13: "Sysmon 13 - Ghi giá trị registry (SetValue). Ghi vào \\CurrentVersion\\Run, \\RunOnce là đăng ký tự chạy.",
    14: "Sysmon 14 - Đổi tên khóa/giá trị registry.",
    15: "Sysmon 15 - Tạo luồng dữ liệu phụ (ADS) cho file, ví dụ Zone.Identifier đánh dấu file tải từ Internet.",
    17: "Sysmon 17 - Tạo named pipe.",
    18: "Sysmon 18 - Kết nối named pipe.",
    22: "Sysmon 22 - Truy vấn DNS: tiến trình nào hỏi tên miền nào.",
    23: "Sysmon 23 - Xóa file (có lưu bản sao).",
    25: "Sysmon 25 - Tiến trình bị thay đổi ảnh (process tampering).",
    4104: "PowerShell 4104 - Script Block Logging: nội dung đoạn script PowerShell thực sự chạy (đã giải mã nếu "
          "lệnh dùng -EncodedCommand). Xem để biết lệnh PowerShell mã hóa thực chất làm gì.",
    4624: "Security 4624 - Đăng nhập thành công (LogonType 10 là RDP, 3 là qua mạng).",
    4688: "Security 4688 - Tạo tiến trình (bản của Windows, tương tự Sysmon 1).",
    4720: "Security 4720 - Tạo tài khoản người dùng.",
    1102: "Security 1102 - Nhật ký Security bị xóa.",
    104: "System 104 - Một nhật ký sự kiện bị xóa.",
}

MO_TA_KY_THUAT = {
    "T1003.001": ("Đọc bộ nhớ lsass.exe để lấy mật khẩu/hash (mimikatz, procdump -ma lsass, comsvcs.dll MiniDump, "
                  "Dumpert), thường tạo file .dmp ngay sau đó.",
                  "Defender/EDR, svchost, wininit, csrss mở lsass chỉ với quyền truy vấn (0x1000, 0x1400), không có "
                  "bit 0x10. Đáng ngờ: tiến trình lạ ở thư mục người dùng/Temp/Downloads mở lsass với 0x1010, 0x1410, "
                  "0x1fffff."),
    "T1021.001": ("Dùng Remote Desktop để điều khiển máy khác: mstsc.exe, SharpRDP, kết nối cổng 3389, ghi khóa "
                  "Terminal Server Client, file .rdp.",
                  "Quản trị viên dùng mstsc có chủ đích. Cần xem máy đích, tiến trình cha, có lệnh lạ chạy kèm không."),
    "T1053.005": ("Tạo tác vụ hẹn giờ để chạy mã: schtasks /create, Register-ScheduledTask, thường kèm /sc onlogon "
                  "hoặc onstart, /ru system, chương trình nằm ở Public/Temp/AppData.",
                  "Trình cập nhật phần mềm (Google, Adobe, OneDrive...) tạo task trỏ tới Program Files của chính nó."),
    "T1059.001": ("Dùng PowerShell chạy lệnh/script độc: -EncodedCommand, -nop, -w hidden, -ExecutionPolicy Bypass, "
                  "IEX, DownloadString, FromBase64String.",
                  "Công cụ quản trị/triển khai (Ansible, SCCM, Intune, WinRM) cũng dùng -EncodedCommand. Xem tiến "
                  "trình cha (wsmprovhost.exe là WinRM từ xa) và nội dung script 4104 để biết lệnh thực chất làm gì."),
    "T1070.001": ("Xóa nhật ký sự kiện Windows để che dấu vết: wevtutil cl, Clear-EventLog.",
                  "Hiếm khi là hoạt động bình thường trên máy người dùng."),
    "T1105": ("Tải công cụ từ ngoài vào máy: certutil -urlcache, bitsadmin /transfer, Invoke-WebRequest, curl, "
              "DownloadFile, thường lưu vào Temp/Public rồi chạy.",
              "Trình cài đặt, trình cập nhật, người dùng tải file bằng trình duyệt."),
    "T1136.001": ("Tạo tài khoản cục bộ: net user <tên> <mật khẩu> /add, New-LocalUser, thường tiếp theo là "
                  "net localgroup administrators <tên> /add.",
                  "Quản trị viên tạo tài khoản có chủ đích; hiếm trên máy cá nhân."),
    "T1547.001": ("Duy trì quyền: ghi khóa Run/RunOnce hoặc đặt file vào thư mục Startup để mã tự chạy khi đăng nhập.",
                  "Rất nhiều phần mềm hợp lệ (OneDrive, Teams, Discord, trình cập nhật) ghi khóa Run trỏ tới Program "
                  "Files/AppData của chính nó. Đáng ngờ khi giá trị trỏ tới script, powershell, thư mục Temp/Public, "
                  "hoặc do cmd.exe/powershell.exe/reg.exe ghi."),
}


# ---------------------------------------------------------------- danh sách dòng log đánh số L1, L2...
def khoa(e):
    return (e["nguon"], e["record_id"])


class BangDong:
    """Các dòng log đã đưa cho SLM, đánh số L1, L2... theo thứ tự đưa vào (dòng mới nối vào cuối).
    Một dòng ứng với 1 hoặc nhiều sự kiện: các dòng giống hệt nhau liền nhau trong cùng một lần thêm được gộp."""

    def __init__(self, ham_dong):
        self.ham_dong = ham_dong      # agent.dong_day_du(e, tao) -> "HH:MM:SS [eid] ..."
        self.dong = []
        self.su_kien = []             # self.su_kien[i] = các sự kiện của dòng L(i+1)
        self.vi_tri = {}              # khóa sự kiện -> số dòng
        self.tao = {}                 # guid -> Event 1, để in tiến trình cha

    def them(self, cac_e):
        """Thêm sự kiện, trả về số dòng MỚI (sự kiện đã có thì bỏ qua)."""
        for e in cac_e:
            if e["event_id"] == 1 and e["guid"]:
                self.tao.setdefault(e["guid"], e)
        moi = []
        for e in sorted(cac_e, key=lambda e: (e["thoi_gian"], e["record_id"] or 0)):
            k = khoa(e)
            if k in self.vi_tri:
                continue
            vb = self.ham_dong(e, self.tao)
            if moi and self.dong[moi[-1] - 1][9:] == vb[9:]:      # bỏ "HH:MM:SS " rồi so nội dung
                self.su_kien[moi[-1] - 1].append(e)
                self.vi_tri[k] = moi[-1]
                continue
            self.dong.append(vb)
            self.su_kien.append([e])
            self.vi_tri[k] = len(self.dong)
            moi.append(len(self.dong))
        return moi

    def van_ban(self, so):
        n = len(self.su_kien[so - 1])
        return f"L{so}: {self.dong[so - 1]}" + (f" (lặp lại {n} lần)" if n > 1 else "")

    def thoi_gian(self, so):
        return self.su_kien[so - 1][0]["thoi_gian"]


def chon_su_kien_ban_dau(ds_loc, dv, ung_vien, toi_da=SO_DONG_BAN_DAU):
    """Như agent.chon_dong_cho_slm nhưng trả về SỰ KIỆN: ưu tiên sự kiện dấu vết của ứng viên đủ dấu vết,
    rồi Event 1 của tiến trình thực hiện / cha / ông, rồi sự kiện gần dấu vết (trong CUA_SO_GIAY giây)."""
    tao = {e["guid"]: e for e in ds_loc if e["event_id"] == 1 and e["guid"]}
    bc = {k for m in ung_vien if dv[m]["du"] for k in dv[m].get("su_kien", [])}
    moc = [e for e in ds_loc if khoa(e) in bc]
    if not moc:
        return ds_loc[:toi_da]
    uu_tien = {}

    def them(e, muc):
        if khoa(e) not in uu_tien or muc < uu_tien[khoa(e)]:
            uu_tien[khoa(e)] = muc

    for e in moc:
        them(e, (0, 0.0))
        g = e["guid"]
        for bac in range(1, SO_BAC_TIEN_TRINH + 1):
            t = tao.get(g)
            if not t:
                break
            them(t, (1, float(bac)))
            g = t["parent_guid"]
    for e in ds_loc:
        gan = min(abs((e["thoi_gian"] - m["thoi_gian"]).total_seconds()) for m in moc)
        if gan <= CUA_SO_GIAY:
            them(e, (2, gan))
    giu = set(sorted(uu_tien, key=uu_tien.get)[:toi_da])
    return [e for e in ds_loc if khoa(e) in giu]


# ---------------------------------------------------------------- dấu vết bắt buộc trên một tập sự kiện bất kỳ
def dau_vet_theo_su_kien(con, ma, cac_e, so_dong=5):
    """Chạy từng điều kiện dấu vết của `ma` (dau_vet.DAU_VET, KHÔNG viết lại điều kiện) trên tập sự kiện `cac_e`.
    Trả về [(tên dấu vết, [khóa sự kiện thỏa, ...]), ...]. Dùng cho kiem_dau_vet và để kiểm chứng dòng bằng chứng."""
    if not cac_e:
        return [(ten, []) for ten, _ in dau_vet.DAU_VET[ma]]
    dau_vet._chuan_bi(con, cac_e)
    kq = []
    for ten, dieu_kien in dau_vet.DAU_VET[ma]:
        rows = con.execute(f"SELECT nguon, record_id FROM phien WHERE ({dieu_kien}) "
                           f"ORDER BY thoi_gian LIMIT {so_dong}").fetchall()
        kq.append((ten, [(r[0], r[1]) for r in rows]))
    return kq


# ---------------------------------------------------------------- 5 công cụ
class CongCu:
    def __init__(self, con, may, logon, ds, ung_vien, dv, bang):
        self.con, self.may, self.logon, self.ds = con, may, logon, ds
        self.ung_vien, self.dv, self.bang = ung_vien, dv, bang
        self.theo_khoa = {khoa(e): e for e in ds}
        self.guid_phien = sorted({e["guid"] for e in ds if e["guid"]})
        self.ma_thieu_dau_vet = set()

    # --- tra_event_id
    def tra_event_id(self, ts):
        try:
            eid = int(str(ts.get("id", "")).strip().strip("[]"))
        except ValueError:
            return False, "Thiếu tham số id (số nguyên), ví dụ {\"hanh_dong\": \"tra_event_id\", \"id\": 10}."
        if eid not in EVENT_ID:
            return True, f"Event ID {eid}: không có trong bảng tra của nhóm. Có: {', '.join(map(str, EVENT_ID))}."
        return True, f"Event ID {eid}: {EVENT_ID[eid]}"

    # --- tra_mitre
    def tra_mitre(self, ts):
        ma = chuan_ma(ts.get("ma"))
        if ma not in MO_TA_KY_THUAT:
            return False, f"Mã '{ts.get('ma')}' không thuộc 8 kỹ thuật nhóm hỗ trợ: {', '.join(MO_TA_KY_THUAT)}."
        mo_ta, binh_thuong = MO_TA_KY_THUAT[ma]
        dv = "; ".join(ten for ten, _ in dau_vet.DAU_VET[ma])
        trong = "CÓ" if ma in self.ung_vien else "KHÔNG (không được kết luận mã này)"
        return True, (f"{ma} - {slm.TEN_KY_THUAT.get(ma, '')}\n"
                      f"Mô tả: {mo_ta}\n"
                      f"Dấu vết bắt buộc: {dv}\n"
                      f"Hoạt động bình thường dễ nhầm: {binh_thuong}\n"
                      f"Nằm trong danh sách ứng viên của phiên: {trong}")

    # --- lay_log_quanh
    def _moc_thoi_gian(self, thoi_diem):
        td = str(thoi_diem or "").strip()
        m = re.fullmatch(r"[Ll]?(\d+)", td)
        if m:
            so = int(m.group(1))
            if 1 <= so <= len(self.bang.dong):
                return self.bang.thoi_gian(so), f"dòng L{so}"
            return None, f"không có dòng L{so} (chỉ có L1-L{len(self.bang.dong)})"
        m = re.search(r"(\d{1,2}):(\d{2}):(\d{2})", td)
        if m:
            h, mi, s = map(int, m.groups())
            goc = self.ds[0]["thoi_gian"]
            cac = [datetime(d.year, d.month, d.day, h, mi, s)
                   for d in (goc - timedelta(days=1), goc, goc + timedelta(days=1))]
            giua = self.ds[len(self.ds) // 2]["thoi_gian"]
            return min(cac, key=lambda t: abs((t - giua).total_seconds())), f"{h:02d}:{mi:02d}:{s:02d}"
        return None, f"thoi_diem '{td}' không đọc được, dùng 'L5' hoặc 'HH:MM:SS'"

    def lay_log_quanh(self, ts):
        moc, ten_moc = self._moc_thoi_gian(ts.get("thoi_diem"))
        if moc is None:
            return False, f"Lỗi tham số: {ten_moc}."
        try:
            phut = float(ts.get("phut", 2))
        except (TypeError, ValueError):
            phut = 2.0
        phut = min(max(phut, 0.1), PHUT_TOI_DA)
        tu, den = moc - timedelta(minutes=phut), moc + timedelta(minutes=phut)

        self.con.execute("CREATE OR REPLACE TEMP TABLE guid_dieu_tra (guid VARCHAR)")
        self.con.executemany("INSERT INTO guid_dieu_tra VALUES (?)", [(g,) for g in self.guid_phien])
        co_logon = not str(self.logon).startswith("(")       # gom_phien đặt "(không rõ LogonId, ...)" khi không có
        dk_logon = ("logon_id = ? OR guid IN (SELECT guid FROM su_kien WHERE event_id = 1 AND logon_id = ?) OR "
                    if co_logon else "")
        tham_so = [self.may, tu, den] + ([self.logon, self.logon] if co_logon else [])
        rows = self.con.execute(
            "SELECT * FROM su_kien WHERE may IS NOT DISTINCT FROM ? AND thoi_gian BETWEEN ? AND ? AND ("
            + dk_logon + "guid IN (SELECT guid FROM guid_dieu_tra) OR event_id = 4104) "
            "ORDER BY thoi_gian, record_id", tham_so).fetchall()
        cac_e = [dict(zip(COT, r)) for r in rows]
        cac_e = [e for e in cac_e if giu_lai(e) or e["event_id"] == 4104]
        for e in cac_e:
            self.theo_khoa.setdefault(khoa(e), e)
        chua_co = [e for e in cac_e if khoa(e) not in self.bang.vi_tri]
        chua_co.sort(key=lambda e: abs((e["thoi_gian"] - moc).total_seconds()))
        lay = chua_co[:SO_DONG_MOI_LAN_LAY]
        moi = self.bang.them(lay)
        dau = (f"Quanh {ten_moc} ({moc:%H:%M:%S}) ±{phut:g} phút, cùng máy, cùng LogonId (kèm PowerShell 4104 "
               f"cùng máy): {len(cac_e)} sự kiện, {len(cac_e) - len(chua_co)} đã có trong log.")
        if not moi:
            return True, dau + " Không có dòng mới."
        cat = f" (chỉ lấy {len(lay)} sự kiện gần nhất)" if len(chua_co) > len(lay) else ""
        return True, dau + f" Thêm {len(moi)} dòng mới{cat}:\n" + "\n".join(
            self.bang.van_ban(s) for s in sorted(moi, key=self.bang.thoi_gian))

    # --- kiem_dau_vet
    def kiem_dau_vet(self, ts):
        ma = chuan_ma(ts.get("ma"))
        if ma not in dau_vet.DAU_VET:
            return False, f"Mã '{ts.get('ma')}' không có dấu vết bắt buộc. Có: {', '.join(dau_vet.DAU_VET)}."
        kq = dau_vet_theo_su_kien(self.con, ma, self.ds)
        du = bool(kq) and all(bool(k) for _, k in kq)
        if ma in self.ung_vien:
            if du:
                self.ma_thieu_dau_vet.discard(ma)
                self.dv[ma]["du"] = True
                self.dv[ma]["thieu"] = []
            else:
                self.ma_thieu_dau_vet.add(ma)
                self.dv[ma]["du"] = False
                self.dv[ma]["thieu"] = [ten for ten, cac_k in kq if not cac_k]
        dong = [f"{ma}: {'ĐỦ' if du else 'THIẾU'} dấu vết bắt buộc trong phiên (DuckDB)."]
        for ten, cac_k in kq:
            if not cac_k:
                dong.append(f"- {ten}: KHÔNG tìm thấy")
                continue
            self.bang.them([self.theo_khoa[k] for k in cac_k if k in self.theo_khoa])
            so = sorted({self.bang.vi_tri[k] for k in cac_k if k in self.bang.vi_tri})
            dong.append(f"- {ten}: CÓ, ở dòng {', '.join(f'L{s}' for s in so)}")
            dong += [f"    {self.bang.van_ban(s)}" for s in so]
        if ma not in self.ung_vien:
            dong.append(f"Lưu ý: {ma} KHÔNG nằm trong danh sách ứng viên nên không được kết luận.")
        elif du:
            vd = sorted({self.bang.vi_tri[k] for _, cac_k in kq for k in cac_k if k in self.bang.vi_tri})[:2]
            dong.append(f"Bước tiếp theo: nếu các dòng trên là hành vi tấn công thật thì gọi ket_luan với "
                        f"\"ma\": \"{ma}\" và \"bang_chung\": {vd}; nếu là hoạt động hợp lệ thì ket_luan với "
                        f"\"ma\": \"BINH_THUONG\"; nếu chưa chắc thì lay_log_quanh hoặc tra_mitre.")
        return True, "\n".join(dong)

    # --- ket_luan: trả (hợp lệ, nội dung, kết luận hay None)
    def ket_luan(self, ts):
        ma = chuan_ma(ts.get("ma") or ts.get("ma_ky_thuat"))
        so = doc_so_dong(ts.get("bang_chung"))
        if ma == "BINH_THUONG":
            # SLM khong duoc phu nhan bang chung da duoc DuckDB xac nhan.
            du = [
                m for m in self.ung_vien
                if self.dv.get(m, {}).get("du")
            ]
            if du:
                dong = []
                for m in du:
                    cac_k = [
                        k
                        for _, ks in dau_vet_theo_su_kien(self.con, m, self.ds)
                        for k in ks
                    ]
                    self.bang.them([
                        self.theo_khoa[k] for k in cac_k
                        if k in self.theo_khoa
                    ])
                    so_dv = sorted({
                        self.bang.vi_tri[k] for k in cac_k
                        if k in self.bang.vi_tri
                    })
                    dong.append(
                        f"- {m}: DU dau vet bat buoc tai "
                        f"{', '.join(f'L{x}' for x in so_dv)}"
                    )
                    dong.extend(
                        f"    {self.bang.van_ban(x)}"
                        for x in so_dv[:3]
                    )

                return False, (
                    "TU CHOI BINH_THUONG: DuckDB da xac nhan du dau vet "
                    "bat buoc cua ky thuat ung vien. Khong duoc dung giai "
                    "thich cua SLM de phu nhan bang chung. Hay ket luan "
                    "ma ky thuat tuong ung va chon 1-3 dong bang chung:\n"
                    + "\n".join(dong)
                ), None

            return True, (
                "SLM nhan dinh BINH_THUONG; khong co ung vien nao duoc "
                "DuckDB xac nhan du dau vet bat buoc. Ket qua nay van "
                "duoc Agent ghi nhan la CHUA XAC NHAN, khong phai da "
                "xac nhan phien sach."
            ), {"ma": "BINH_THUONG", "bang_chung": []}

        if not ma:
            return False, "ket_luan thiếu tham số ma (một mã ứng viên hoặc BINH_THUONG).", None
        ly_do = []
        if ma not in self.ung_vien:
            ly_do.append(f"{ma} không nằm trong danh sách ứng viên ({', '.join(self.ung_vien)})")
        elif not self.dv[ma]["du"]:
            self.ma_thieu_dau_vet.add(ma)
            ly_do.append(f"phiên thiếu dấu vết bắt buộc của {ma}: {'; '.join(self.dv[ma]['thieu'])}")
        if ma in self.ung_vien and ma not in dau_vet.DAU_VET:
            ly_do.append(
             f"{ma} chưa có cấu hình dấu vết bắt buộc trong dau_vet.DAU_VET"
    )
        hop_le = [s for s in so if 1 <= s <= len(self.bang.dong)][:3]
        dong_da_xac_minh = []

        if not hop_le:
            ly_do.append(f"bang_chung phải là 1-3 số dòng có thật (L1-L{len(self.bang.dong)}), nhận được {so}")
        elif ma in dau_vet.DAU_VET and not ly_do:
            cac_e = [e for s in hop_le for e in self.bang.su_kien[s - 1]]
            kq_dau_vet = dau_vet_theo_su_kien(self.con, ma, cac_e)

            khoa_dau_vet = {
                k
                for _, cac_k in kq_dau_vet
                for k in cac_k
            }

            dong_co_dau_vet = {
                self.bang.vi_tri[k]
                for k in khoa_dau_vet
                if k in self.bang.vi_tri
            }

            dong_da_xac_minh = sorted(set(hop_le) & dong_co_dau_vet)

            if not dong_da_xac_minh:
                ly_do.append(
                    f"Khong dong nao trong {', '.join(f'L{x}' for x in hop_le)} "
                    f"duoc DuckDB xac nhan la dau vet bat buoc cua {ma}."
                )
        if ly_do:
            goi_y = ""
            if ma in self.ung_vien and self.dv[ma]["du"]:     # chỉ sai phần bằng chứng: chỉ ra dòng dấu vết
                cac_k = [k for _, ks in dau_vet_theo_su_kien(self.con, ma, self.ds) for k in ks]
                self.bang.them([self.theo_khoa[k] for k in cac_k if k in self.theo_khoa])
                so_dv = sorted({self.bang.vi_tri[k] for k in cac_k if k in self.bang.vi_tri})
                if so_dv:
                    # Không gợi ý BINH_THUONG ở đây: SLM đã chọn mã, chỉ thiếu số dòng. Gợi ý BINH_THUONG làm
                    # phi4-mini đổi sang BINH_THUONG ở 2/3 phiên tấn công bị mất trong lần đo K2 đầu (2/12).
                    goi_y = (f" Dấu vết bắt buộc của {ma} nằm ở dòng {', '.join(f'L{s}' for s in so_dv)}:\n"
                             + "\n".join(self.bang.van_ban(s) for s in so_dv)
                             + f"\nGọi lại ket_luan với \"ma\": \"{ma}\" và \"bang_chung\" là số dòng, "
                               f"ví dụ {so_dv[:3]}.")
            return False, "KẾT LUẬN BỊ TỪ CHỐI: " + "; ".join(ly_do) + "." + (goi_y or
                                                                            " Hãy điều tra tiếp hoặc kết luận khác."), None
        return True, (f"Kiểm chứng {ma}: nằm trong ứng viên: có | đủ dấu vết: có | "
                      f"bằng chứng có thật và là dấu vết: có ({', '.join(f'L{s}' for s in hop_le)})"), \
            {
                "ma": ma,
                "bang_chung": [self.bang.van_ban(s) for s in hop_le],
                "dong_da_xac_minh": dong_da_xac_minh
            }


def khoa_hanh_dong(hd, ts):
    """Khóa để phát hiện gọi lặp: chỉ xét tham số của chính hành động đó (SLM hay kèm tham số thừa)."""
    if hd in ("tra_mitre", "kiem_dau_vet"):
        return (hd, chuan_ma(ts.get("ma")))
    if hd == "tra_event_id":
        return (hd, str(ts.get("id")).strip())
    if hd == "lay_log_quanh":
        return (hd, str(ts.get("thoi_diem")).strip().upper().lstrip("L"), str(ts.get("phut", 2)))
    return (hd, json.dumps(ts, sort_keys=True, ensure_ascii=False))


def chuan_ma(x):
    if not isinstance(x, str):
        return ""
    x = x.strip()
    if x.upper().replace(" ", "_") in ("BINH_THUONG", "BÌNH_THƯỜNG"):
        return "BINH_THUONG"
    m = re.search(r"T\d{4}(?:\.\d{3})?", x)
    return m.group(0) if m else x


def doc_so_dong(x):
    if x is None:
        return []
    if not isinstance(x, list):
        x = [x]
    so = []
    for v in x:
        if isinstance(v, bool):
            continue
        if isinstance(v, (int, float)):
            so.append(int(v))
        elif isinstance(v, str):
            so += [int(t) for t in re.findall(r"[Ll]?(\d+)", v)[:1]]
    return so


# ---------------------------------------------------------------- gọi Ollama
class LoiSLM(Exception):
    pass


def khuon_json(hanh_dong=None, so_dong=None, ung_vien=None, ma_cam_ket_luan=None):
    """Ép SLM trả đúng một hành động, bằng tham số "format" của Ollama (ràng buộc lúc sinh, không chỉ nhắc bằng lời).
    hanh_dong: các hành động còn được phép ở lượt này (hành động bị khóa vì gọi lặp thì không có trong enum).
    Nếu chỉ còn ket_luan (2 lượt cuối): bắt buộc có ma (ứng viên hoặc BINH_THUONG) và bang_chung.
    so_dong: bang_chung chỉ được là số dòng từ 1 đến so_dong."""
    hanh_dong = hanh_dong or HANH_DONG
    so_nguyen = {"type": "integer", "minimum": 1}
    if so_dong:
        so_nguyen["maximum"] = so_dong
    chi_ket_luan = hanh_dong == ["ket_luan"]
    ds_ma_goc = list(ung_vien) if chi_ket_luan and ung_vien else list(dau_vet.DAU_VET)
    ma_cam = set(ma_cam_ket_luan or []) if chi_ket_luan else set()
    ds_ma = [m for m in ds_ma_goc if m not in ma_cam] + ["BINH_THUONG"]
    return {
        "type": "object",
        "properties": {
            "giai_thich": {"type": "string", "maxLength": 300},
            "hanh_dong": {"type": "string", "enum": list(hanh_dong)},
            "id": {"type": "integer", "enum": sorted(EVENT_ID)},   # tránh nhầm mã kỹ thuật (1053) với Event ID
            "ma": {"type": "string", "enum": ds_ma},
            "thoi_diem": {"type": "string"},
            "phut": {"type": "number"},
            "bang_chung": {"type": "array", "items": so_nguyen, "maxItems": 3},
        },
        "required": ["giai_thich", "hanh_dong"] + (["ma", "bang_chung"] if chi_ket_luan else []),
    }


def goi_ollama(messages, model, khuon=None):
    """Một lượt chat với Ollama. Trả về (nội dung, số token prompt Ollama báo, done_reason, số giây).
    Lỗi kết nối / HTTP thì thử lại 1 lần rồi ném LoiSLM (agent ghi SLM LỖI, không kết luận)."""
    payload = {"model": model, "messages": messages, "stream": False, "format": khuon or khuon_json(),
               "options": {"temperature": 0, "num_ctx": NUM_CTX, "num_predict": SO_TOKEN_TRA_LOI}}
    req = urllib.request.Request(slm.OLLAMA_URL, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
    bat_dau = time.perf_counter()
    for lan in (1, 2):
        try:
            with urllib.request.urlopen(req, timeout=slm.THOI_GIAN_CHO) as r:
                ph = json.loads(r.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as loi:
            if loi.code >= 500 and lan == 1:
                time.sleep(5)
                continue
            raise LoiSLM(f"Ollama lỗi HTTP {loi.code}: {loi.reason}")
        except (TimeoutError, socket.timeout):
            raise LoiSLM(f"Ollama không trả lời sau {slm.THOI_GIAN_CHO} giây")
        except (urllib.error.URLError, OSError) as loi:
            if lan == 1:
                time.sleep(5)
                continue
            raise LoiSLM(f"Không gọi được Ollama: {loi}")
        except (json.JSONDecodeError, UnicodeDecodeError) as loi:
            raise LoiSLM(f"Phản hồi Ollama không hợp lệ: {loi}")
    return (ph.get("message", {}).get("content", ""), ph.get("prompt_eval_count"),
            ph.get("done_reason", ""), time.perf_counter() - bat_dau)


HE_THONG = """Bạn là agent điều tra log Windows (Sysmon, PowerShell). Bạn điều tra MỘT phiên bị nghi vấn bằng cách gọi công cụ, mỗi lượt đúng MỘT hành động, rồi kết luận.

Mỗi lượt chỉ trả về một JSON, không thêm gì khác:
{{"giai_thich": "<lý do chọn hành động, dựa trên dòng log cụ thể, tiếng Việt, ngắn>", "hanh_dong": "<tên>", <tham số>}}

Các hành động:
1. tra_event_id - ý nghĩa một Event ID. Ví dụ: {{"giai_thich": "...", "hanh_dong": "tra_event_id", "id": 10}}
2. tra_mitre - mô tả kỹ thuật, dấu vết bắt buộc, hoạt động bình thường dễ nhầm. Ví dụ: {{"giai_thich": "...", "hanh_dong": "tra_mitre", "ma": "T1003.001"}}
3. lay_log_quanh - provide exactly ONE reference: L5, L16, or HH:MM:SS. Never pass a range such as L16-L20. Example: {{"giai_thich": "...", "hanh_dong": "lay_log_quanh", "thoi_diem": "L16", "phut": 2}}
4. kiem_dau_vet - kiểm tra dấu vết bắt buộc của một kỹ thuật trên phiên bằng DuckDB, cho biết dấu vết ở dòng nào. Ví dụ: {{"giai_thich": "...", "hanh_dong": "kiem_dau_vet", "ma": "T1003.001"}}
5. ket_luan - kết thúc điều tra. ma là một mã ứng viên hoặc BINH_THUONG. Ví dụ: {{"giai_thich": "...", "hanh_dong": "ket_luan", "ma": "T1003.001", "bang_chung": [3, 5]}}

Quy tắc:
- Chỉ kết luận một kỹ thuật khi: mã nằm trong danh sách ứng viên, kiem_dau_vet báo ĐỦ, và bang_chung là 1-3 số dòng thể hiện trực tiếp hành vi (dòng dấu vết).
- Never conclude a technique if kiem_dau_vet reports missing mandatory evidence. Unrelated log lines cannot replace mandatory evidence.
- For lay_log_quanh, provide exactly one valid reference. If the tool rejects the format, correct it; never repeat an invalid range or send multiple references.
- If mandatory evidence is missing, inspect another candidate or gather more information. Never infer an attack without evidence. If no candidate has sufficient evidence, BINH_THUONG may be used only as an unresolved outcome; Agent records CHUA XAC NHAN.
- ket_luan một mã kỹ thuật BẮT BUỘC có bang_chung là danh sách số nguyên, ví dụ [15, 16] cho dòng L15, L16. Thiếu bang_chung thì bị từ chối.
- BINH_THUONG requires bang_chung=[]. Never choose BINH_THUONG if DuckDB confirms all mandatory evidence for any candidate technique. SLM explanations cannot override independent evidence.
- Không đoán. Chưa chắc thì gọi công cụ lấy thêm thông tin. Không lặp lại hành động đã gọi.
- Tối đa {so_luot} lượt; 2 lượt cuối chỉ được gọi ket_luan. Gọi lặp một hành động thì hành động đó bị khóa. Hết lượt mà chưa kết luận thì phiên bị ghi CHƯA XÁC NHẬN.
- Nếu kết luận bị hệ thống từ chối, đọc lý do và điều tra tiếp.
- Trong log, [số] đầu dòng là Event ID, giờ là UTC."""


def tao_tin_nhan_dau(may, logon, ds, ung_vien, diem, bang, so_luot):
    ds_uv = "\n".join(f"- {m} ({slm.TEN_KY_THUAT.get(m, 'không rõ tên')}): điểm khớp chuỗi {diem[m]:.3f}"
                      for m in ung_vien)
    log = "\n".join(bang.van_ban(s) for s in range(1, len(bang.dong) + 1))
    return (f"PHIÊN NGHI VẤN: máy {may}, người dùng {ds[0]['nguoi_dung']}, LogonId {logon}, "
            f"{ds[0]['thoi_gian']:%Y-%m-%d %H:%M:%S} -> {ds[-1]['thoi_gian']:%H:%M:%S} UTC, {len(ds)} sự kiện.\n\n"
            f"ỨNG VIÊN (từ so khớp chuỗi hành vi, điểm 0-1; dấu vết bắt buộc CHƯA được kiểm tra, dùng kiem_dau_vet):\n"
            f"{ds_uv}\n\n"
            f"LOG ({len(bang.dong)} dòng chọn quanh chỗ nghi vấn):\n{log}\n\n"
            f"Lượt 1/{so_luot}. Trả về JSON hành động đầu tiên.")


def mo_ta_hanh_dong(hd, ts):
    thu_tu = {"tra_event_id": ["id"], "tra_mitre": ["ma"], "lay_log_quanh": ["thoi_diem", "phut"],
              "kiem_dau_vet": ["ma"], "ket_luan": ["ma", "bang_chung"]}.get(hd, [])
    return f"{hd}(" + ", ".join(f"{k}={json.dumps(ts.get(k), ensure_ascii=False)}" for k in thu_tu if k in ts) + ")"


# ---------------------------------------------------------------- vòng lặp
def dieu_tra(con, may, logon, ds, ds_loc, ung_vien, diem, dv, ham_dong,
             so_luot=SO_LUOT_TOI_DA, ghi=print, model=None):
    """Điều tra 1 phiên đã qua bước 1-3. Trả về dict:
      ket_qua: "KET_LUAN" | "SLM_BINH_THUONG" | "HET_LUOT" | "LOI_SLM"
      ma, bang_chung (dòng log), giai_thich, so_luot (số lượt đã dùng), giay (tổng thời gian SLM),
      luot: [{"luot", "hanh_dong", "tham_so", "giai_thich", "ket_qua", "giay"}, ...]"""
    model = model or slm.MODEL_CHINH
    bang = BangDong(ham_dong)
    bang.tao.update({e["guid"]: e for e in ds if e["event_id"] == 1 and e["guid"]})
    bang.them(chon_su_kien_ban_dau(ds_loc, dv, ung_vien))
    cong_cu = CongCu(con, may, logon, ds, ung_vien, dv, bang)

    messages = [{"role": "system", "content": HE_THONG.format(so_luot=so_luot)},
                {"role": "user", "content": tao_tin_nhan_dau(may, logon, ds, ung_vien, diem, bang, so_luot)}]
    ghi(f"[4] VÒNG LẶP ĐIỀU TRA (model {model}, tối đa {so_luot} lượt): đưa SLM {len(bang.dong)} dòng log "
        f"quanh chỗ nghi vấn + ứng viên {ung_vien}")
    da_goi = {}
    bi_khoa = []          # hành động bị khóa vì SLM gọi lặp (gỡ khỏi enum của "format" ở các lượt sau)
    lich_su = []
    tong_giay = 0.0
    for luot in range(1, so_luot + 1):
        if luot >= so_luot - 1:
            cho_phep = ["ket_luan"]
        else:
            cho_phep = [h for h in HANH_DONG if h not in bi_khoa]

        if not cho_phep:
            ghi("    -- DUNG DIEU TRA: khong con cong cu hop le va chua du dau vet de ket luan.")
            return {
                "ket_qua": "HET_LUOT",
                "ma": None,
                "bang_chung": [],
                "giai_thich": "Khong du dau vet bat buoc; khong ep ket luan.",
                "so_luot": luot - 1,
                "giay": tong_giay,
                "luot": lich_su
            }

        ma_cam_ket_luan = [
            m for m in ung_vien
            if not dv.get(m, {}).get("du")
            or m in cong_cu.ma_thieu_dau_vet
        ]
        khuon = khuon_json(
            cho_phep, len(bang.dong), ung_vien,
            ma_cam_ket_luan=ma_cam_ket_luan
        )
        try:
            noi_dung, so_token, ly_do_dung, giay = goi_ollama(messages, model, khuon)
        except LoiSLM as ex:
            ghi(f"    -- Lượt {luot}/{so_luot}: SLM LỖI: {ex}")
            return {"ket_qua": "LOI_SLM", "ma": None, "bang_chung": [], "giai_thich": str(ex),
                    "so_luot": luot, "giay": tong_giay, "luot": lich_su}
        tong_giay += giay
        messages.append({"role": "assistant", "content": noi_dung})
        canh_bao = ""
        if isinstance(so_token, int) and so_token >= 0.9 * NUM_CTX:
            canh_bao = f" | CẢNH BÁO: gần hết ngữ cảnh {NUM_CTX} token"
        ghi(f"    -- Lượt {luot}/{so_luot} ({giay:.1f} giây, prompt {so_token if so_token is not None else '?'} "
            f"token{canh_bao})")

        hd, ts, giai_thich, xong = None, {}, "", None
        try:
            du_lieu = slm._doc_json(noi_dung)
            if not isinstance(du_lieu, dict):
                raise ValueError("JSON không phải một đối tượng")
        except (ValueError, TypeError) as ex:
            ket_qua = (f"JSON không hợp lệ ({ex}"
                       f"{', bị cắt vì quá dài' if ly_do_dung == 'length' else ''}). Trả về đúng một JSON hành động.")
            ghi(f"       SLM trả về: {noi_dung[:300]!r}")
        else:
            ts = dict(du_lieu.get("tham_so") or {}) if isinstance(du_lieu.get("tham_so"), dict) else {}
            ts.update({k: v for k, v in du_lieu.items() if k not in ("hanh_dong", "giai_thich", "tham_so")})
            hd = str(du_lieu.get("hanh_dong", "")).strip()
            giai_thich = str(du_lieu.get("giai_thich", "")).strip()
            ghi(f"       SLM nghĩ: {giai_thich[:300]}")
            ghi(f"       Hành động: {mo_ta_hanh_dong(hd, ts)}")
            khoa_goi = khoa_hanh_dong(hd, ts)
            if hd not in HANH_DONG:
                ket_qua = f"Không có hành động '{hd}'. Chọn một trong: {', '.join(HANH_DONG)}."
            elif hd != "ket_luan" and khoa_goi in da_goi:
                if hd not in bi_khoa:
                    bi_khoa.append(hd)
                ket_qua = (f"Bạn đã gọi đúng hành động này ở lượt {da_goi[khoa_goi]}, kết quả không đổi, xem lại kết "
                           f"quả lượt đó. Hành động {hd} bị KHÓA từ giờ. Chọn hành động khác hoặc ket_luan (mã kỹ "
                           f"thuật kèm bang_chung là số dòng, hoặc BINH_THUONG).")
            elif hd == "ket_luan":
                _, ket_qua, xong = cong_cu.ket_luan(ts)
            else:
                da_goi[khoa_goi] = luot
                _, ket_qua = getattr(cong_cu, hd)(ts)
        ghi("       Kết quả: " + ket_qua.replace("\n", "\n                "))
        lich_su.append({"luot": luot, "hanh_dong": hd, "tham_so": ts, "giai_thich": giai_thich,
                        "ket_qua": ket_qua, "giay": giay})
        if xong:
            kq = "SLM_BINH_THUONG" if xong["ma"] == "BINH_THUONG" else "KET_LUAN"
            return {
                "ket_qua": kq,
                "ma": xong["ma"],
                "bang_chung": xong["bang_chung"],
                "dong_da_xac_minh": xong.get("dong_da_xac_minh", []),
                "giai_thich": giai_thich,
                "so_luot": luot,
                "giay": tong_giay,
                "luot": lich_su
            }
        con_lai = so_luot - luot
        if con_lai == 0:
            break
        nhac = (f" Từ lượt này chỉ còn được gọi ket_luan (mã kỹ thuật kèm bang_chung là số dòng, hoặc BINH_THUONG)"
                f"{', đây là lượt CUỐI' if con_lai == 1 else ''}." if luot + 1 >= so_luot - 1 else "")
        messages.append({"role": "user", "content": f"KẾT QUẢ {hd or 'lỗi'}:\n{ket_qua}\n\n"
                                                    f"Lượt {luot + 1}/{so_luot}.{nhac} Trả về JSON hành động tiếp theo."})
    return {"ket_qua": "HET_LUOT", "ma": None, "bang_chung": [], "giai_thich": "",
            "so_luot": so_luot, "giay": tong_giay, "luot": lich_su}


# ---------------------------------------------------------------- viết cảnh báo (chỉ dùng khi demo, K4)
def viet_canh_bao(ma, bang_chung, may, nguoi_dung, model=None):
    """Gọi SLM THÊM MỘT LẦN, SAU KHI phiên đã KẾT LUẬN và qua kiểm chứng, để viết câu cảnh báo cho người phân tích.
    Không ảnh hưởng kết luận (đã xong trước đó). Chỉ đưa các dòng bằng chứng đã kiểm chứng.
    Trả về (dict {"giai_thich", "de_xuat"} hoặc None, lỗi hoặc "", số giây)."""
    model = model or slm.MODEL_CHINH
    mo_ta = MO_TA_KY_THUAT.get(ma, ("", ""))[0]
    dong = "\n".join(bang_chung)
    messages = [
        {"role": "system", "content": "Bạn là chuyên viên SOC viết cảnh báo ngắn cho người phân tích. Chỉ dùng thông "
                                      "tin có trong các dòng log được cung cấp. Chỉ trả về một JSON."},
        {"role": "user", "content": (
            f"Agent đã KẾT LUẬN một phiên trên máy {may}, người dùng {nguoi_dung or 'không rõ'}, là kỹ thuật {ma} "
            f"({slm.TEN_KY_THUAT.get(ma, '')}).\nMô tả kỹ thuật: {mo_ta}\n\n"
            f"Các dòng log bằng chứng đã được kiểm chứng ([số] đầu dòng là Event ID, giờ UTC):\n{dong}\n\n"
            f"Viết:\n- giai_thich: 2-3 câu tiếng Việt: tiến trình nào, làm gì, vì sao đó là dấu hiệu của {ma}. "
            f"Chỉ nêu chi tiết có trong các dòng trên (tên tiến trình, đường dẫn, dòng lệnh, quyền). Không bịa thêm.\n"
            f"- de_xuat: 1-2 hành động ứng phó ngắn cho người phân tích.\n"
            f'Chỉ trả về JSON: {{"giai_thich": "...", "de_xuat": "..."}}')},
    ]
    khuon = {"type": "object",
             "properties": {"giai_thich": {"type": "string", "maxLength": 600},
                            "de_xuat": {"type": "string", "maxLength": 300}},
             "required": ["giai_thich", "de_xuat"]}
    try:
        noi_dung, _, _, giay = goi_ollama(messages, model, khuon)
        du_lieu = slm._doc_json(noi_dung)
        if not isinstance(du_lieu, dict):
            raise ValueError("JSON không phải một đối tượng")
        return ({"giai_thich": str(du_lieu.get("giai_thich", "")).strip(),
                 "de_xuat": str(du_lieu.get("de_xuat", "")).strip()}, "", giay)
    except (LoiSLM, ValueError, TypeError) as ex:
        return None, str(ex), 0.0

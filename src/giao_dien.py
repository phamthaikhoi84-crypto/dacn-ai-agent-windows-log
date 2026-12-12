from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
AGENT = ROOT / "src" / "agent.py"
MAU_BAO_CAO = ROOT / "docs" / "bao-cao-mau"
KET_QUA = ROOT / "docs" / "ket-qua"

st.set_page_config(
    page_title="AI Agent Windows Log",
    page_icon="🛡️",
    layout="wide",
)

TEN_KET_QUA = {
    "BINH_THUONG": "Bình thường",
    "CHUA_XAC_NHAN": "Chưa xác nhận",
    "KET_LUAN": "Kết luận tấn công",
    "LOI_SLM": "SLM lỗi",
}


def doc_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if data.get("phien_ban_dinh_dang") != 1:
        raise ValueError("Phiên bản định dạng báo cáo không được hỗ trợ.")
    if not isinstance(data.get("phien"), list):
        raise ValueError("Báo cáo không có danh sách phiên hợp lệ.")
    return data


def hien_bao_cao(data: dict, khoa: str):
    tk = data.get("tong_ket", {})
    cau_hinh = data.get("cau_hinh", {})

    st.subheader("Tổng quan lần quét")
    a, b, c, d, e = st.columns(5)
    a.metric("Sự kiện", data.get("tong_su_kien", 0))
    b.metric("Phiên đã xét", tk.get("so_phien_da_xet", 0))
    c.metric("Kết luận", tk.get("KET_LUAN", 0))
    d.metric("Chưa xác nhận", tk.get("CHUA_XAC_NHAN", 0))
    e.metric("SLM lỗi", tk.get("LOI_SLM", 0))

    st.caption(
        f"Tạo lúc: {data.get('tao_luc', 'Không rõ')} | "
        f"Chế độ: {cau_hinh.get('che_do', 'Không rõ')} | "
        f"Model: {cau_hinh.get('model') or 'Không sử dụng'}"
    )
    with st.expander("Thông tin cấu hình"):
        st.json(cau_hinh)

    phien = data.get("phien", [])
    st.subheader("Danh sách phiên")

    chi_hien_bat_thuong = st.checkbox(
        "Bao gồm cả phiên bình thường",
        value=False,
        key=f"{khoa}_bao_gom_binh_thuong",
    )

    hien_thi = phien if chi_hien_bat_thuong else [
        p for p in phien if p.get("ket_qua") != "BINH_THUONG"
    ]

    st.caption(f"Đang hiển thị {len(hien_thi)}/{len(phien)} phiên")

    if not hien_thi:
        st.info("Không có phiên cần chú ý theo bộ lọc hiện tại.")
        return

    bang = []
    for p in hien_thi:
        bang.append({
            "Phiên": p.get("so"),
            "Máy": p.get("may"),
            "Người dùng": p.get("nguoi_dung"),
            "Bắt đầu": p.get("bat_dau"),
            "Sự kiện": p.get("so_su_kien"),
            "Kết quả": TEN_KET_QUA.get(
                p.get("ket_qua"), p.get("ket_qua")
            ),
            "Kỹ thuật": p.get("ma") or "-",
            "Điểm": p.get("diem"),
        })

    st.dataframe(bang, use_container_width=True, hide_index=True)

    lua_chon = st.selectbox(
        "Chọn phiên để xem chi tiết",
        hien_thi,
        format_func=lambda p: (
            f"Phiên #{p.get('so')} | "
            f"{TEN_KET_QUA.get(p.get('ket_qua'), p.get('ket_qua'))} | "
            f"{p.get('ma') or 'Không có mã kỹ thuật'}"
        ),
        key=f"{khoa}_chon_phien",
    )

    hien_chi_tiet(lua_chon)


def hien_chi_tiet(p: dict):
    st.divider()
    st.subheader(f"Chi tiết phiên #{p.get('so')}")

    st.write(
        f"**Máy:** {p.get('may') or 'Không rõ'}  \n"
        f"**Người dùng:** {p.get('nguoi_dung') or 'Không rõ'}  \n"
        f"**LogonId:** {p.get('logon_id') or 'Không rõ'}  \n"
        f"**Thời gian:** {p.get('bat_dau')} → {p.get('ket_thuc')}  \n"
        f"**Số sự kiện:** {p.get('so_su_kien', 0)}  \n"
        f"**Kết quả:** {TEN_KET_QUA.get(p.get('ket_qua'), p.get('ket_qua'))}  \n"
        f"**Lý do:** {p.get('ly_do') or 'Không có'}"
    )

    with st.expander("Ứng viên và điểm"):
        ung_vien = p.get("ung_vien") or []
        if ung_vien:
            st.dataframe(ung_vien, use_container_width=True, hide_index=True)
        else:
            st.info("Không có ứng viên.")

        st.write("**Đoạn khớp nhất**")
        st.code(" → ".join(p.get("doan_khop_nhat") or []) or "Không có")

        st.write("**Chuỗi ký hiệu**")
        st.code(" → ".join(p.get("chuoi_ky_hieu") or []) or "Không có")

    with st.expander("Dấu vết bắt buộc (bước 3)"):
        dau_vet = p.get("dau_vet") or {}
        if not dau_vet:
            st.info("Phiên không có dữ liệu dấu vết ở bước 3.")
        for ma, v in dau_vet.items():
            st.markdown(
                f"**{ma}** — {'ĐỦ dấu vết' if v.get('du') else 'THIẾU dấu vết'}"
            )
            if v.get("thieu"):
                st.write("Thiếu:", ", ".join(v["thieu"]))
            for bang_chung in v.get("bang_chung", []):
                st.write(f"- {bang_chung.get('ten', 'Bằng chứng')}")
                for dong in bang_chung.get("dong", []):
                    st.code(str(dong))

    with st.expander("Thông tin bước 4 và kiểm chứng bước 5"):
        st.write("**Bước 4**")
        st.json(p.get("buoc_4") or {})
        st.write("**Kiểm chứng**")
        st.json(p.get("kiem_chung") or {})

    st.markdown("### Quá trình điều tra")
    dieu_tra = p.get("dieu_tra")
    if dieu_tra:
        x, y, z = st.columns(3)
        x.metric("Số lượt", dieu_tra.get("so_luot", 0))
        y.metric("Thời gian (giây)", dieu_tra.get("giay", 0))
        z.metric("Kết quả điều tra", dieu_tra.get("ket_qua", "Không rõ"))

        st.write("**Giải thích cuối:**")
        st.write(dieu_tra.get("giai_thich_cuoi") or "Không có")

        for luot in dieu_tra.get("luot", []):
            with st.expander(
                f"Lượt {luot.get('luot')}: {luot.get('hanh_dong')}"
            ):
                st.write("**Tham số:**")
                st.json(luot.get("tham_so") or {})
                st.write("**Giải thích của SLM:**")
                st.write(luot.get("giai_thich") or "Không có")
                st.write("**Kết quả công cụ:**")
                st.text(luot.get("ket_qua") or "")
                st.caption(f"Thời gian: {luot.get('giay', 0)} giây")
    else:
        st.info("Phiên này không có dữ liệu vòng lặp điều tra.")

    st.markdown("### Bằng chứng")
    bang_chung = p.get("bang_chung") or []
    if bang_chung:
        for dong in bang_chung:
            st.code(str(dong))
    else:
        st.info("Không có bằng chứng kết luận được ghi trong báo cáo.")

    st.markdown("### Cảnh báo")
    canh_bao = p.get("canh_bao")
    if canh_bao:
        st.warning(
            "Cảnh báo do SLM viết sau khi kết luận. "
            "Cần đối chiếu với bằng chứng log."
        )
        st.write(f"**Kỹ thuật:** {canh_bao.get('ma')} - {canh_bao.get('ten')}")
        st.write("**Giải thích:**", canh_bao.get("giai_thich") or "Không có")
        st.write("**Đề xuất:**", canh_bao.get("de_xuat") or "Không có")
        if canh_bao.get("loi"):
            st.error(canh_bao["loi"])
    else:
        st.info("Không có cảnh báo được ghi trong báo cáo.")


def trang_quan_ly_bao_cao():
    st.title("🛡️ AI Agent phát hiện mối đe dọa trên log Windows")
    st.caption("Giao diện đọc báo cáo do agent.py tạo ra.")

    tab_quet, tab_mau, tab_bang = st.tabs([
        "Quét log mới", "Báo cáo mẫu", "Bảng kết quả đồ án"
    ])

    with tab_quet:
        st.subheader("Chọn file EVTX")
        files = st.file_uploader(
            "Tải lên một hoặc nhiều file .evtx",
            type=["evtx"],
            accept_multiple_files=True,
            key="quet_file_evtx",
        )

        if files:
            st.markdown("**Danh sách file sẽ được phân tích:**")
            for uploaded in files:
                st.write(
                    f"- {Path(uploaded.name).name} "
                    f"({uploaded.size / 1024 / 1024:.2f} MB)"
                )
        else:
            st.info("Vui lòng tải lên file EVTX trước khi bắt đầu quét.")

        che_do = st.radio(
            "Chế độ phân tích",
            ["Không SLM", "Vòng lặp điều tra"],
            horizontal=True,
        )

        bat_canh_bao = False
        so_luot = 6
        if che_do == "Vòng lặp điều tra":
            bat_canh_bao = st.checkbox(
                "Tạo cảnh báo sau khi kết luận",
                value=True,
            )
            so_luot = st.number_input(
                "Số lượt điều tra tối đa",
                min_value=1,
                max_value=20,
                value=6,
            )

        if st.button("▶ Bắt đầu quét", type="primary", disabled=not files):
            try:
                from datetime import datetime
                from contextlib import nullcontext

                thoi_diem = datetime.now().strftime("%Y%m%d_%H%M%S")
                tmp_path = ROOT / "output" / "tuan9" / f"lan_quet_{thoi_diem}"
                tmp_path.mkdir(parents=True, exist_ok=False)

                with nullcontext(tmp_path) as tmp:
                    tmp_path = Path(tmp)
                    log_paths = []

                    for index, uploaded in enumerate(files):
                        # Chỉ nhận file EVTX, tránh tên đường dẫn do người dùng tải lên.
                        ten = Path(uploaded.name).name
                        if not ten.lower().endswith(".evtx"):
                            raise ValueError(f"File không phải EVTX: {ten}")
                        dest = tmp_path / f"{index}_{ten}"
                        dest.write_bytes(uploaded.getvalue())
                        log_paths.append(str(dest))

                    thu_muc_bao_cao = tmp_path / "bao_cao"
                    db_path = tmp_path / "agent.duckdb"
                    file_dieu_tra = tmp_path / "chi_tiet.txt"

                    lenh = [
                        sys.executable,
                        str(AGENT),
                        *log_paths,
                        "--bao-cao", str(thu_muc_bao_cao),
                        "--db", str(db_path),
                    ]

                    if che_do == "Không SLM":
                        lenh.append("--khong-slm")
                    else:
                        lenh.extend([
                            "--dieu-tra",
                            "--so-luot", str(int(so_luot)),
                            "--file-dieu-tra", str(file_dieu_tra),
                        ])
                        if bat_canh_bao:
                            lenh.append("--canh-bao")

                    st.code(subprocess.list2cmdline(lenh), language="powershell")

                    with st.spinner("Agent đang phân tích log. Vui lòng chờ..."):
                        ket_qua = subprocess.run(
                            lenh,
                            cwd=str(ROOT),
                            capture_output=True,
                            text=True,
                            encoding="utf-8",
                            errors="replace",
                        )

                    with st.expander("Nhật ký chạy agent"):
                        st.text(ket_qua.stdout or "Không có đầu ra.")
                        if ket_qua.stderr:
                            st.text("Thông báo lỗi:")
                            st.text(ket_qua.stderr)

                    if ket_qua.returncode != 0:
                        st.error(
                            f"Agent kết thúc với mã lỗi {ket_qua.returncode}."
                        )
                    else:
                        json_path = thu_muc_bao_cao / "bao_cao.json"
                        if not json_path.exists():
                            st.error("Agent chạy xong nhưng không tạo bao_cao.json.")
                        else:
                            data = doc_json(json_path)
                            st.session_state["bao_cao_hien_tai"] = data
                            st.success("Đã quét xong và đọc được báo cáo.")
                            hien_bao_cao(data, "quet")

            except Exception as exc:
                st.error(f"Không thể chạy quét: {exc}")

        elif "bao_cao_hien_tai" in st.session_state:
            st.info("Đang giữ báo cáo của lần quét gần nhất.")
            hien_bao_cao(st.session_state["bao_cao_hien_tai"], "quet")

    with tab_mau:
        st.subheader("Mở báo cáo mẫu có sẵn")
        mau = sorted(MAU_BAO_CAO.glob("*/bao_cao.json"))
        if not mau:
            st.info("Không tìm thấy báo cáo mẫu.")
        else:
            chon = st.selectbox(
                "Chọn báo cáo",
                mau,
                format_func=lambda p: p.parent.name,
            )
            if st.button("Đọc báo cáo mẫu"):
                try:
                    st.session_state["bao_cao_mau"] = doc_json(chon)
                    st.success(f"Đã đọc {chon.parent.name}")
                except Exception as exc:
                    st.error(f"Không đọc được báo cáo: {exc}")

            if "bao_cao_mau" in st.session_state:
                hien_bao_cao(st.session_state["bao_cao_mau"], "mau")

    with tab_bang:
        st.subheader("Bảng kết quả đồ án")
        if not KET_QUA.exists():
            st.info("Chưa tìm thấy thư mục docs/ket-qua.")
        else:
            tai_lieu = sorted(
                list(KET_QUA.rglob("*.md")) + list(KET_QUA.rglob("*.csv"))
            )
            if not tai_lieu:
                st.info("Chưa có file Markdown hoặc CSV trong docs/ket-qua.")
            else:
                mac_dinh = next(
                    (i for i, p in enumerate(tai_lieu) if p.name == "tuan8-do-cuoi.md"),
                    0,
                )

                chon_file = st.selectbox(
                    "Chọn tài liệu kết quả",
                    tai_lieu,
                    index=mac_dinh,
                    format_func=lambda p: str(p.relative_to(ROOT)),
                )
                if chon_file.suffix.lower() == ".md":
                    st.markdown(
                        chon_file.read_text(encoding="utf-8-sig"),
                        unsafe_allow_html=False,
                    )
                else:
                    import pandas as pd
                    st.dataframe(
                        pd.read_csv(chon_file),
                        use_container_width=True,
                    )


if not AGENT.exists():
    st.error(f"Không tìm thấy agent: {AGENT}")
else:
    trang_quan_ly_bao_cao()

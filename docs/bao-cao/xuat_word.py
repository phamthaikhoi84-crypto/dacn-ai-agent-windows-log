"""Dựng báo cáo Word hoàn chỉnh từ các file Markdown trong thư mục này: bìa, phần đầu, mục lục, danh mục, 4 chương, phụ lục.

Định dạng theo hướng dẫn của khoa: A4, Times New Roman 13, giãn dòng 1,5, lề trên 2 / dưới 2,5 / trái 3 / phải 2 cm, tiêu đề
chương 16 đậm, mục 14 đậm, tiểu mục 14 nghiêng, số trang giữa dưới. Theo góp ý ngày 26/12/2026: gạch đầu dòng bằng dấu gạch,
mã nguồn đặt trong khung nền xám, chương đánh số La Mã (thêm --so-thuong để quay lại số thường như hướng dẫn của khoa).

Cần pandoc, LibreOffice (đo số trang) và python-docx. Cách chạy:
    python3 xuat_word.py <thư mục docs/bao-cao> <file .docx ra> [--so-thuong]
Số trang trong mục lục đo bằng LibreOffice; mở bằng Word thì bấm Ctrl + A rồi F9 để Word tính lại."""
import argparse
import copy
import os
import re
import subprocess
import tempfile

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as CAN, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Times New Roman"
CHUONG = ["chuong-1-tong-quan.md", "chuong-2-co-so-ly-thuyet.md", "chuong-3-ket-qua-thuc-nghiem.md", "chuong-4-ket-luan.md",
          "tai-lieu-tham-khao.md", "phu-luc.md"]
LA_MA = {"1": "I", "2": "II", "3": "III", "4": "IV"}
VIET_TAT = [("AI", "Trí tuệ nhân tạo (Artificial Intelligence)"), ("API", "Giao diện lập trình ứng dụng (Application Programming Interface)"),
            ("ATT&CK", "Khung tri thức về hành vi tấn công của MITRE (Adversarial Tactics, Techniques, and Common Knowledge)"),
            ("CPU", "Bộ xử lý trung tâm (Central Processing Unit)"), ("DLL", "Thư viện liên kết động (Dynamic-Link Library)"), ("DNS", "Hệ thống phân giải tên miền (Domain Name System)"),
            ("EVTX", "Định dạng file nhật ký sự kiện Windows (Windows Event Log)"), ("FN", "Bỏ sót (False Negative)"),
            ("FP", "Báo nhầm (False Positive)"), ("GGUF", "Định dạng file mô hình ngôn ngữ đã lượng tử hóa (GGML Universal File Format)"),
            ("GPU", "Bộ xử lý đồ họa (Graphics Processing Unit)"), ("JSON", "Định dạng dữ liệu dạng văn bản (JavaScript Object Notation)"),
            ("LOLBAS", "Công cụ có sẵn của Windows bị lợi dụng (Living Off The Land Binaries And Scripts)"),
            ("LoRA", "Tinh chỉnh bằng ma trận hạng thấp (Low-Rank Adaptation)"),
            ("LSASS", "Tiến trình quản lý đăng nhập của Windows (Local Security Authority Subsystem Service)"),
            ("LSTM", "Mạng nhớ dài ngắn hạn (Long Short-Term Memory)"), ("QLoRA", "LoRA trên mô hình đã lượng tử hóa (Quantized LoRA)"),
            ("RAG", "Sinh văn bản có truy xuất tài liệu (Retrieval-Augmented Generation)"), ("RAM", "Bộ nhớ trong (Random Access Memory)"),
            ("RDP", "Giao thức điều khiển máy từ xa (Remote Desktop Protocol)"),
            ("ReAct", "Mẫu agent xen kẽ suy luận và hành động (Reasoning and Acting)"),
            ("SAM", "Cơ sở dữ liệu tài khoản cục bộ của Windows (Security Account Manager)"),
            ("SIEM", "Hệ thống quản lý thông tin và sự kiện an ninh (Security Information and Event Management)"),
            ("SLM", "Mô hình ngôn ngữ nhỏ (Small Language Model)"), ("SOC", "Trung tâm điều hành an ninh (Security Operations Center)"),
            ("SQL", "Ngôn ngữ truy vấn dữ liệu (Structured Query Language)"), ("TP", "Phát hiện đúng (True Positive)"),
            ("UML", "Ngôn ngữ mô hình hóa thống nhất (Unified Modeling Language)"), ("VRAM", "Bộ nhớ của GPU (Video Random Access Memory)"), ("YAML", "Định dạng văn bản để viết cấu hình (YAML Ain't Markup Language)")]
TEN_DE_TAI = "XÂY DỰNG AI AGENT SỬ DỤNG MÔ HÌNH NGÔN NGỮ NHỎ\nPHÁT HIỆN MỐI ĐE DỌA DỰA TRÊN LOG WINDOWS"
SINH_VIEN = [("Phạm Thái Khôi (nhóm trưởng)", "2380601102"), ("Trần Trọng Thiên", "2380602102"), ("Nguyễn Châu Anh Dũng", "2380600296")]


# ---------------------------------------------------------------- kiểu chữ
def phan_tu(ten, **tt):
    e = OxmlElement(ten)
    for k, v in tt.items():
        e.set(qn("w:" + k), str(v))
    return e


# Word bắt các thẻ con đứng đúng thứ tự trong chuẩn OOXML; sai thứ tự có thể bị báo hỏng file
THU_TU = {
    "w:tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing "
               "tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption tblDescription",
    "w:pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs "
             "suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi "
             "adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection "
             "textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange",
    "w:tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark",
    "w:style": "name aliases basedOn next link autoRedefine hidden uiPriority semiHidden unhideWhenUsed qFormat locked "
               "personal personalCompose personalReply rsid pPr rPr tblPr trPr tcPr tblStylePr",
}


def xep_dung_thu_tu(d):
    for goc in (d.element, d.styles.element):
        for ten, thu_tu in THU_TU.items():
            vi_tri = {qn("w:" + t): i for i, t in enumerate(thu_tu.split())}
            for e in goc.iter(qn(ten)):
                e[:] = sorted(e, key=lambda c: vi_tri.get(c.tag, 99))
        for r in goc.iter(qn("w:rPr")):
            r.text = None
            for c in r:
                c.tail = None
        for m in goc.iter(qn("w:pgMar")):
            for k, v in (("header", "720"), ("footer", "720"), ("gutter", "0")):
                if m.get(qn("w:" + k)) is None:
                    m.set(qn("w:" + k), v)


def kieu_ten(d, ten):
    """Tìm kiểu theo đúng tên: python-docx tự đổi 'Heading 1' thành 'heading 1' nên không thấy kiểu của pandoc."""
    return next(s for s in d.styles if s.name == ten)


def dat_font(style, size, bold=None, italic=None, font=FONT):
    f = style.font
    f.name, f.size, f.color.rgb = font, Pt(size), RGBColor(0, 0, 0)
    f.bold, f.italic, f.underline = bold, italic, False
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    for k in list(rf.attrib):
        del rf.attrib[k]
    for k in ("ascii", "hAnsi", "cs", "eastAsia"):
        rf.set(qn("w:" + k), font)


def tao_mau(duong):
    open(duong, "wb").write(subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"], capture_output=True).stdout)
    d = Document(duong)
    kieu = {s.name: s for s in d.styles}
    for ten in ("Normal", "Body Text", "First Paragraph", "Compact"):
        dat_font(kieu[ten], 13)
        pf = kieu[ten].paragraph_format
        pf.line_spacing, pf.space_before, pf.space_after, pf.alignment = 1.5, Pt(0), Pt(4 if ten == "Compact" else 6), CAN.JUSTIFY
    for ten, size, b, i in (("Heading 1", 16, True, False), ("Heading 2", 14, True, False), ("Heading 3", 14, False, True)):
        dat_font(kieu[ten], size, b, i)
        pf = kieu[ten].paragraph_format
        pf.line_spacing, pf.space_before, pf.space_after, pf.keep_with_next = 1.5, Pt(0 if size == 16 else 10), Pt(16 if size == 16 else 6), True
        pf.alignment = CAN.CENTER if size == 16 else CAN.LEFT
    from docx.enum.style import WD_STYLE_TYPE
    for ten in ("Chu thich bang", "Chu thich hinh", "Giua", "Ma nguon"):
        st = d.styles.add_style(ten, WD_STYLE_TYPE.PARAGRAPH)
        st.base_style = kieu["Normal"]
        dat_font(st, 13, italic=ten.startswith("Chu"))
        st.paragraph_format.alignment, st.paragraph_format.line_spacing = CAN.CENTER, 1.3
    d.styles["Giua"].paragraph_format.left_indent = Cm(7)          # khối chữ ký: nửa phải trang, căn giữa trong nửa đó
    d.styles["Chu thich bang"].paragraph_format.keep_with_next = True
    d.styles["Chu thich bang"].paragraph_format.space_before = Pt(6)
    d.styles["Chu thich hinh"].paragraph_format.space_after = Pt(10)
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.top_margin, s.bottom_margin, s.left_margin, s.right_margin = Cm(2), Cm(2.5), Cm(3), Cm(2)
    p = s.footer.paragraphs[0]
    p.alignment = CAN.CENTER
    truong(p, "PAGE", "1")
    xep_dung_thu_tu(d)
    d.save(duong)


def truong(p, lenh, chu):
    """Chèn một trường của Word (PAGE, TOC...) kèm chữ hiển thị sẵn."""
    r = p.add_run()._r
    r.append(phan_tu("w:fldChar", fldCharType="begin"))
    i = phan_tu("w:instrText")
    i.set(qn("xml:space"), "preserve")
    i.text = f" {lenh} "
    r.append(i)
    r.append(phan_tu("w:fldChar", fldCharType="separate"))
    p.add_run(chu)
    p.add_run()._r.append(phan_tu("w:fldChar", fldCharType="end"))


# ---------------------------------------------------------------- Markdown
def ghep(thu_muc, la_ma):
    doc = lambda f: open(os.path.join(thu_muc, f), encoding="utf-8-sig").read().replace("\r\n", "\n").strip()
    phan = [doc("phan-dau.md")] + [doc(f) for f in CHUONG]
    phan = [re.sub(r"^# (?!Chương|Phụ lục)(.*)$", lambda m: "# " + m[1].upper(), s, flags=re.M) for s in phan]
    s = "\n\n".join(phan)
    s = re.sub(r"^# (Chương \d+\. )(.*)$", lambda m: "# " + m[1] + m[2].upper(), s, flags=re.M)
    if la_ma:
        s = re.sub(r"\bChương\s+(\d)\b", lambda m: "Chương " + LA_MA[m[1]], s)
    s = re.sub(r"^\*((?:Bảng) [\dA-Z]+\.\d+\..*)\*$", r'::: {custom-style="Chu thich bang"}\n\1\n:::', s, flags=re.M)
    return re.sub(r"^\*((?:Hình) [\dA-Z]+\.\d+\..*)\*$", r'::: {custom-style="Chu thich hinh"}\n\1\n:::', s, flags=re.M)


# ---------------------------------------------------------------- hậu xử lý
def dinh_dang(d):
    # gạch đầu dòng bằng dấu gạch
    for lvl in d.part.numbering_part._element.iter(qn("w:lvl")):
        if lvl.find(qn("w:numFmt")).get(qn("w:val")) == "bullet":
            lvl.find(qn("w:lvlText")).set(qn("w:val"), "-")
            for r in lvl.findall(qn("w:rPr")):
                lvl.remove(r)
            r = phan_tu("w:rPr")
            r.append(phan_tu("w:rFonts", ascii=FONT, hAnsi=FONT, cs=FONT))
            lvl.append(r)
    dau_chuong = True
    for p in d.paragraphs:
        ten = p.style.name
        if ten == "Heading 1":
            p.paragraph_format.page_break_before = True
        elif p._p.pPr is not None and p._p.pPr.pStyle is not None and p._p.pPr.pStyle.val == "SourceCode":
            p.style = d.styles["Ma nguon"]
            p.alignment, pf = CAN.LEFT, p.paragraph_format
            pf.line_spacing, pf.space_before, pf.space_after = 1.0, Pt(4), Pt(10)
            pf.left_indent = pf.right_indent = Cm(0.15)
            ppr = p._p.get_or_add_pPr()
            vien = phan_tu("w:pBdr")
            for c in ("top", "left", "bottom", "right"):
                vien.append(phan_tu("w:" + c, val="single", sz=4, space=4, color="BFBFBF"))
            moc = ppr.find(qn("w:spacing"))
            moc.addprevious(vien)
            moc.addprevious(phan_tu("w:shd", val="clear", color="auto", fill="EDEDED"))
            for r in p.runs:
                r.style = None
                r.font.name, r.font.size, r.font.bold, r.font.color.rgb = "Courier New", Pt(9.5), False, RGBColor(0, 0, 0)
                r._r.rPr.find(qn("w:rFonts")).set(qn("w:cs"), "Courier New")
        if p._p.xpath(".//w:drawing"):
            p.alignment = CAN.CENTER
            p.paragraph_format.keep_with_next, p.paragraph_format.line_spacing = True, 1.0
    o_bang = [p for tb in d.tables for h in tb.rows for c in h.cells for p in c.paragraphs]
    for p in list(d.paragraphs) + o_bang:
        if p.style.name == "Giua" and p.text.startswith(("Phạm Thái Khôi", "Trần Trọng Thiên", "Nguyễn Châu Anh Dũng")):
            p.paragraph_format.space_before = Pt(56)       # chỗ ký tên của từng người
        for r in p.runs:                                   # mã nằm trong dòng văn
            if r.style is not None and r.style.name == "Verbatim Char":
                r.style = None
                r.font.name, r.font.size = "Courier New", Pt(11)
            if "⇥" in r.text:                              # công thức: đánh số ở lề phải
                r.text = r.text.replace("⇥", "\t").lstrip(" ")
                p.paragraph_format.tab_stops.add_tab_stop(Cm(16), WD_TAB_ALIGNMENT.RIGHT)
                p.paragraph_format.left_indent, p.alignment = Cm(0), CAN.LEFT
    for r in d.element.body.iter(qn("w:hyperlink")):
        for x in r.iter(qn("w:rStyle")):
            x.getparent().remove(x)
    for tb in d.tables:
        ke_bang(tb)
    trong_tltk = False
    for p in d.paragraphs:
        if p.style.name == "Heading 1":
            trong_tltk = p.text.startswith("TÀI LIỆU")
        elif trong_tltk:
            p.alignment, p.paragraph_format.line_spacing = CAN.LEFT, 1.3
            p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Cm(0.9), Cm(-0.9)


def ke_bang(tb, cot=None, co=12):
    n = len(tb.columns)
    if cot is None:                                        # chia 16 cm theo lượng chữ, không ngắt giữa từ
        dai, tu = [0] * n, [0] * n
        for h in tb.rows:
            for k, c in enumerate(h.cells):
                dai[k] = max(dai[k], min(len(c.text), 90))
                tu[k] = max([tu[k]] + [len(w) for w in c.text.split()])
        nen = [t * 0.235 + 0.5 for t in tu]
        them = [max(a - b, 0) for a, b in zip(dai, tu)]
        du = 16 - sum(nen)
        cot = [x * 16 / sum(nen) for x in nen] if du <= 0 else [a + du * (b / sum(them) if sum(them) else 1 / n) for a, b in zip(nen, them)]
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    pr = tb._tbl.tblPr
    for t in ("w:tblW", "w:tblLayout", "w:tblBorders"):
        for e in pr.findall(qn(t)):
            pr.remove(e)
    tb.autofit = False
    vien = phan_tu("w:tblBorders")
    for k in ("top", "left", "bottom", "right", "insideH", "insideV"):
        vien.append(phan_tu("w:" + k, val="single", sz=4, space=0, color="000000"))
    pr.append(vien)
    for k, g in enumerate(tb._tbl.tblGrid.findall(qn("w:gridCol"))):
        g.set(qn("w:w"), str(int(cot[k] * 567)))
    so_dong = len(tb.rows)
    for i, h in enumerate(tb.rows):
        tr = h._tr.get_or_add_trPr()
        for e in tr.findall(qn("w:tblHeader")):
            tr.remove(e)
        tr.append(phan_tu("w:cantSplit"))
        if i == 0:
            tr.append(phan_tu("w:tblHeader"))
        for k, c in enumerate(h.cells):
            c.width = Cm(cot[k])
            for p in c.paragraphs:
                p.alignment = CAN.LEFT
                pf = p.paragraph_format
                pf.line_spacing, pf.space_before, pf.space_after = 1.0, Pt(2), Pt(2)
                pf.keep_with_next = i < so_dong - 1 and so_dong <= 7
                for r in p.runs:
                    r.font.size = Pt(co if r.font.name != "Courier New" else 10)
                    if i == 0:
                        r.font.bold = True
    sau = tb._tbl.getnext()
    if sau is not None and sau.tag == qn("w:p"):
        ppr = sau.get_or_add_pPr()
        if ppr.find(qn("w:spacing")) is None:
            ppr.append(phan_tu("w:spacing", before=160))


# ---------------------------------------------------------------- bìa, mục lục, danh mục
def bia(d, truoc, vien, logo):
    """Một trang bìa theo mẫu của khoa. vien=True: có khung viền (bìa ngoài); False: trang phụ bìa."""
    def dong(chu="", size=13, dam=False, can=CAN.CENTER, tren=0, duoi=4):
        p = truoc.insert_paragraph_before()
        p.alignment = can
        pf = p.paragraph_format
        pf.line_spacing, pf.space_before, pf.space_after = 1.25, Pt(tren), Pt(duoi)
        for i, x in enumerate(chu.split("\n")):
            r = p.add_run(x)
            r.font.size, r.font.bold = Pt(size), dam
            if i < chu.count("\n"):
                r.add_break()
        return p
    dong("BỘ GIÁO DỤC VÀ ĐÀO TẠO", 14, True, tren=10)
    dong("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ TP. HCM", 14, True)
    p = dong(tren=16, duoi=16)
    p.add_run().add_picture(logo, height=Cm(3.6))
    dong("ĐỒ ÁN CHUYÊN NGÀNH", 24, True, tren=14, duoi=22)
    dong(TEN_DE_TAI, 15, True, duoi=30)
    trai = lambda chu, tren=0: dong(chu, 14, can=CAN.LEFT, tren=tren)
    def cap(a, b, tren=0):
        p = trai("", tren)
        p.paragraph_format.left_indent = Cm(1.2)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(6.6))
        r = p.add_run(a + "\t")
        r.font.size, r.font.bold = Pt(14), True
        p.add_run(b).font.size = Pt(14)
    cap("Ngành:", "CÔNG NGHỆ THÔNG TIN")
    cap("Chuyên ngành:", "AN TOÀN THÔNG TIN")
    cap("Giảng viên hướng dẫn:", "Đinh Phương Nam", 16)
    for i, (t, m) in enumerate(SINH_VIEN):
        cap("Sinh viên thực hiện:" if i == 0 else "", f"{t}", 0)
        cap("", f"MSSV: {m}     Lớp: 23DTHE3")
    cuoi = dong("TP. Hồ Chí Minh, 2026", 14, True, tren=44)
    goc = d.sections[-1]._sectPr
    sp = copy.deepcopy(goc)
    for e in list(sp):
        if e.tag in (qn("w:footerReference"), qn("w:headerReference"), qn("w:pgBorders"), qn("w:type")):
            sp.remove(e)
    if vien:
        v = phan_tu("w:pgBorders", offsetFrom="page")
        for c in ("top", "left", "bottom", "right"):
            v.append(phan_tu("w:" + c, val="thinThickSmallGap", sz=24, space=24, color="000000"))
        moc = sp.find(qn("w:pgMar"))
        moc.addnext(v)
    cuoi._p.get_or_add_pPr().append(sp)


def bang_muc(d, truoc, tieu_de, cac_dong, lenh):
    """Một trang danh mục: tiêu đề + các dòng 'chữ ... số trang' nằm trong trường TOC để Word cập nhật được."""
    h = truoc.insert_paragraph_before(tieu_de)
    h.style = kieu_ten(d, "Heading 1")
    h.paragraph_format.page_break_before = True
    for i, (cap, chu, trang) in enumerate(cac_dong):
        p = truoc.insert_paragraph_before()
        p.alignment, pf = CAN.LEFT, p.paragraph_format
        pf.line_spacing, pf.space_after = 1.15, Pt(3)
        pf.left_indent, pf.right_indent = Cm(0.7 * (cap - 1)), Cm(0.8 if len(chu) >= 78 else 0)
        pf.tab_stops.add_tab_stop(Cm(16), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        if i == 0:
            r = p.add_run()._r
            r.append(phan_tu("w:fldChar", fldCharType="begin"))
            t = phan_tu("w:instrText")
            t.set(qn("xml:space"), "preserve")
            t.text = f" {lenh} "
            r.append(t)
            r.append(phan_tu("w:fldChar", fldCharType="separate"))
        r = p.add_run(f"{chu}\t{trang}")
        r.font.bold = cap == 1 and lenh.startswith("TOC \\o")
        if i == len(cac_dong) - 1:
            p.add_run()._r.append(phan_tu("w:fldChar", fldCharType="end"))


def so_trang_pdf(docx, tam):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", tam, docx], check=True, capture_output=True)
    pdf = os.path.join(tam, os.path.splitext(os.path.basename(docx))[0] + ".pdf")
    chu = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout
    return [re.sub(r"\s+", " ", t) for t in chu.split("\f")][:-1]


def dung(goc_docx, ra, logo, trang):
    """Ghép bìa + danh mục vào thân bài. trang: hàm(chữ) -> số trang, dùng cho mục lục."""
    d = Document(goc_docx)
    dinh_dang(d)
    h1 = [p for p in d.paragraphs if p.style.name == "Heading 1"]
    dau, chuong1 = h1[0], next(p for p in h1 if p.text.startswith("Chương"))
    muc = [(1, p.text) for p in h1[:h1.index(chuong1)]] + [(1, t) for t in ("MỤC LỤC", "DANH MỤC CÁC TỪ VIẾT TẮT", "DANH MỤC BẢNG", "DANH MỤC HÌNH")]
    than = False
    for p in d.paragraphs:
        than = than or p._p is chuong1._p
        if than and p.style.name in ("Heading 1", "Heading 2", "Heading 3"):
            muc.append((int(p.style.name[-1]), p.text))
    bang = [(1, p.text) for p in d.paragraphs if p.style.name == "Chu thich bang"]
    hinh = [(1, p.text) for p in d.paragraphs if p.style.name == "Chu thich hinh"]
    co = lambda ds: [(c, t, trang(t)) for c, t in ds]
    bang_muc(d, chuong1, "MỤC LỤC", co(muc), 'TOC \\o "1-3" \\h \\z')
    h = chuong1.insert_paragraph_before("DANH MỤC CÁC TỪ VIẾT TẮT")
    h.style = kieu_ten(d, "Heading 1")
    h.paragraph_format.page_break_before = True
    tb = d.add_table(rows=1, cols=2)
    tb.rows[0].cells[0].text, tb.rows[0].cells[1].text = "Viết tắt", "Nghĩa"
    for a, b in VIET_TAT:
        o = tb.add_row().cells
        o[0].text, o[1].text = a, b
    chuong1._p.addprevious(tb._tbl)
    ke_bang(tb, [3, 13])
    bang_muc(d, chuong1, "DANH MỤC BẢNG", co(bang), 'TOC \\h \\z \\t "Chu thich bang,1"')
    bang_muc(d, chuong1, "DANH MỤC HÌNH", co(hinh), 'TOC \\h \\z \\t "Chu thich hinh,1"')
    dau.paragraph_format.page_break_before = False         # trang phụ bìa đã ngắt bằng section
    bia(d, dau, True, logo)
    bia(d, dau, False, logo)
    d.core_properties.title, d.core_properties.author = TEN_DE_TAI.replace("\n", " "), "Phạm Thái Khôi, Trần Trọng Thiên, Nguyễn Châu Anh Dũng"
    xep_dung_thu_tu(d)
    d.save(ra)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("thu_muc")
    ap.add_argument("ra")
    ap.add_argument("--so-thuong", action="store_true", help="chương đánh số 1, 2, 3, 4 như hướng dẫn của khoa")
    a = ap.parse_args()
    logo = os.path.join(a.thu_muc, "hinh", "logo-hutech.png")
    with tempfile.TemporaryDirectory() as tam:
        mau, md, goc = (os.path.join(tam, t) for t in ("mau.docx", "bao-cao.md", "goc.docx"))
        tao_mau(mau)
        open(md, "w", encoding="utf-8").write(ghep(a.thu_muc, not a.so_thuong))
        subprocess.run(["pandoc", md, "-f", "markdown-implicit_figures", "-o", goc, "--reference-doc", mau, "--no-highlight",
                        "--resource-path", a.thu_muc], check=True)
        dung(goc, a.ra, logo, lambda t: "0")
        for _ in range(2):                                 # lần 1 đo trang, lần 2 kiểm lại vì mục lục có thể đổi số trang
            cac = so_trang_pdf(a.ra, tam)
            dau_than = next(i for i, t in enumerate(cac) if re.search(r"^\s*Chương (1|I)\. ", t))
            def tim(t):
                k = re.sub(r"\s+", " ", t)
                if t == "MỤC LỤC":                         # trang ngay sau phần khai báo
                    return next(i for i, x in enumerate(cac) if x.strip().startswith("MỤC LỤC")) + 1
                for bd in ((dau_than, 0) if not t.isupper() or t.startswith("TÀI") else (2,)):
                    for i in range(bd, len(cac)):
                        if k[:60] in cac[i] and not re.search(re.escape(k[:40]) + r"[^.]*\.{5,}", cac[i]):
                            return i + 1
                return "?"
            dung(goc, a.ra, logo, tim)
        print(f"Đã ghi {a.ra}: {len(cac)} trang, thân bài bắt đầu ở trang {dau_than + 1}")


if __name__ == "__main__":
    main()

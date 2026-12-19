"""Dựng bản Word nháp của báo cáo ĐACN từ 4 chương Markdown + tài liệu tham khảo, theo định dạng của khoa
([4] Huong dan viet DACN.doc): A4, Times New Roman 13, giãn dòng 1,5, lề trên 2 / dưới 2,5 / trái 3 / phải 2 cm,
tiêu đề chương 16 đậm, mục 14 đậm, tiểu mục 14 nghiêng, tiểu mục con 13 gạch chân, số trang giữa dưới.
Cần pandoc, python-docx (chạy trên Linux/máy ảo). Cách chạy:
    python3 xuat_word.py <thư mục docs/bao-cao> <file .docx ra>
Phần đầu (phụ bìa, lời cam đoan, mục lục, danh mục) làm tay trong Word sau khi dựng."""
import re, subprocess, sys, os, tempfile
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT = "Times New Roman"
CHUONG = ["chuong-1-tong-quan.md", "chuong-2-co-so-ly-thuyet.md", "chuong-3-ket-qua-thuc-nghiem.md",
          "chuong-4-ket-luan.md", "tai-lieu-tham-khao.md", "phu-luc.md"]
NGAT_TRANG = '\n```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n'

def kieu(d, ten):
    for st in d.styles:
        if st.name == ten: return st
    raise KeyError(ten)

def dat_font(style, size, bold=None, italic=None, underline=None):
    f = style.font; f.name = FONT; f.size = Pt(size); f.color.rgb = RGBColor(0, 0, 0)
    if bold is not None: f.bold = bold
    if italic is not None: f.italic = italic
    if underline is not None: f.underline = underline
    rpr = style.element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
    if rf is None: rf = OxmlElement("w:rFonts"); rpr.append(rf)
    for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(k), FONT)
    for k in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(k)) is not None: del rf.attrib[qn(k)]

def tao_mau(duong_dan):
    raw = subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"], capture_output=True).stdout
    open(duong_dan, "wb").write(raw)
    d = Document(duong_dan)
    for ten in ["Normal", "Body Text", "First Paragraph", "Compact", "Block Text"]:
        try: st = kieu(d, ten)
        except KeyError: continue
        dat_font(st, 13)
        pf = st.paragraph_format; pf.line_spacing = 1.5; pf.space_before = Pt(0); pf.space_after = Pt(6)
        if ten != "Compact": pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for ten, size, b, i, u in [("Heading 1", 16, True, False, False), ("Heading 2", 14, True, False, False),
                               ("Heading 3", 14, False, True, False), ("Heading 4", 13, False, False, True)]:
        st = kieu(d, ten); dat_font(st, size, b, i, u)
        pf = st.paragraph_format; pf.line_spacing = 1.5; pf.space_before = Pt(12 if ten != "Heading 1" else 0)
        pf.space_after = Pt(6); pf.keep_with_next = True
        if ten == "Heading 1": pf.alignment = WD_ALIGN_PARAGRAPH.CENTER; pf.space_after = Pt(18)
    for ten in ["Image Caption", "Table Caption", "Caption"]:
        try: dat_font(kieu(d, ten), 13, italic=True); kieu(d, ten).paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        except KeyError: pass
    try:
        st = kieu(d, "Source Code"); st.font.size = Pt(10)
    except KeyError: pass
    for ten in ["Verbatim Char"]:
        try: kieu(d, ten).font.size = Pt(10)
        except KeyError: pass
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.top_margin, s.bottom_margin, s.left_margin, s.right_margin = Cm(2), Cm(2.5), Cm(3), Cm(2)
    p = s.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    for loai, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if loai:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), loai)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = text
        r._r.append(e)
    r.font.name = FONT; r.font.size = Pt(13)
    d.save(duong_dan)

def ghep_markdown(thu_muc):
    phan = []
    for i, f in enumerate(CHUONG):
        s = open(os.path.join(thu_muc, f), encoding="utf-8-sig").read().replace("\r\n", "\n")
        s = re.split(r"\n## Tài liệu tham khảo dùng trong chương này", s)[0]
        s = re.sub(r"!\[[^\]]*\]\(", "![](", s)          # bỏ chú thích tự sinh; giữ dòng *Hình x.y* có sẵn
        s = re.sub(r"^# (Chương \d+\. )(.*)$", lambda m: "# " + m.group(1) + m.group(2).upper(), s, count=1, flags=re.M)
        if f.startswith("tai-lieu"):
            s = re.sub(r"^# .*$", "# Tài liệu tham khảo", s, count=1, flags=re.M)
            s = re.sub(r"\n(?!\n)(?!\[)", " ", s)        # mỗi nguồn một đoạn
        s = re.sub(r"\n(?=# )", lambda m: NGAT_TRANG, s.strip())  # mỗi phụ lục bắt đầu trang mới
        phan.append(s + "\n")
    return NGAT_TRANG.join(phan)

def hau_xu_ly(duong_dan):
    d = Document(duong_dan)
    for p in d.paragraphs:
        t = p.text.strip()
        if re.match(r"^(Hình|Bảng) [\dA-Z]+\.\d+\.", t) and all(r.italic for r in p.runs if r.text.strip()):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = t.startswith("Bảng")
        if not t and p._p.xpath(".//w:drawing"):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True
            p.paragraph_format.line_spacing = 1.0
    toi_da_rong, toi_da_cao = Cm(16), Cm(19)            # vùng chữ rộng 16 cm; ảnh cao quá thì thu lại
    for sh in d.inline_shapes:
        k = min(1.0, toi_da_rong / sh.width, toi_da_cao / sh.height)
        if k < 1.0:
            sh.width, sh.height = int(sh.width * k), int(sh.height * k)
    RONG = Cm(16)                                       # bảng trải hết vùng chữ, cột rộng theo lượng chữ
    for tb in d.tables:
        so_cot = len(tb.columns)
        do_dai, tu_dai = [0] * so_cot, [0] * so_cot       # chữ dài nhất trong ô, từ dài nhất (không được ngắt)
        for row in tb.rows:
            for k, c in enumerate(row.cells[:so_cot]):
                do_dai[k] = max(do_dai[k], min(len(c.text), 80))
                tu_dai[k] = max([tu_dai[k]] + [len(w) for w in c.text.split()])
        co_ban = [t * 0.25 + 0.45 for t in tu_dai]           # cm, chữ 12 pt, cộng lề ô
        if sum(co_ban) >= 16:
            rong_cm = [x * 16 / sum(co_ban) for x in co_ban]
        else:
            them = [max(dd - t, 0) for dd, t in zip(do_dai, tu_dai)]
            du = 16 - sum(co_ban)
            rong_cm = [cb + (du * t / sum(them) if sum(them) else du / so_cot) for cb, t in zip(co_ban, them)]
        rong = [Cm(x) for x in rong_cm]
        grid = tb._tbl.tblGrid
        for k, gc in enumerate(grid.findall(qn("w:gridCol"))):
            gc.set(qn("w:w"), str(int(rong[k] / 635)))      # EMU -> twip
        for row in tb.rows:
            for k, c in enumerate(row.cells[:so_cot]):
                c.width = rong[k]
                for p in c.paragraphs:
                    p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(2)
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    for r in p.runs: r.font.size = Pt(12)
        sau = tb._tbl.getnext()                         # cách đoạn văn ngay sau bảng một chút
        if sau is not None and sau.tag == qn("w:p"):
            ppr = sau.get_or_add_pPr(); sp = OxmlElement("w:spacing"); sp.set(qn("w:before"), "160"); ppr.append(sp)
        pr0 = tb._tbl.tblPr
        for e in pr0.findall(qn("w:tblW")): pr0.remove(e)
        tw = OxmlElement("w:tblW"); tw.set(qn("w:w"), "5000"); tw.set(qn("w:type"), "pct"); pr0.append(tw)
        tbl = tb._tbl; pr = tbl.tblPr
        b = OxmlElement("w:tblBorders")
        for k in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{k}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "000000")
            b.append(e)
        pr.append(b)
    d.save(duong_dan)

if __name__ == "__main__":
    thu_muc, ra = sys.argv[1], sys.argv[2]
    with tempfile.TemporaryDirectory() as tmp:
        mau = os.path.join(tmp, "mau.docx"); md = os.path.join(tmp, "bao-cao.md")
        tao_mau(mau); open(md, "w", encoding="utf-8").write(ghep_markdown(thu_muc))
        subprocess.run(["pandoc", md, "-f", "markdown+raw_attribute", "-o", ra, "--reference-doc", mau,
                        "--resource-path", thu_muc], check=True)
    hau_xu_ly(ra)
    print("Đã ghi", ra)

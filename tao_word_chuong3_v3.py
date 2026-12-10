from pathlib import Path
import re
import markdown
from bs4 import BeautifulSoup, NavigableString, Tag
from docx import Document
from docx.shared import Inches, Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "docs" / "bao-cao" / "chuong-3-giao-dien-dung.md"
OUTPUT = ROOT / "docs" / "bao-cao" / "Chuong_3_Giao_Dien_Dung_v3.docx"

EXPECTED = {
    "Hinh_Chuong3_03.jpg",
    "Hinh_Chuong3_06.jpg",
    "Hinh_Chuong3_07.jpg",
    "Hinh_Chuong3_08.jpg",
    "Hinh_Chuong3_09.jpg",
}

def set_font(run, size=11.5, bold=None, italic=None):
    run.font.name = "Times New Roman"
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic

def add_text(paragraph, node):
    if isinstance(node, NavigableString):
        if str(node):
            run = paragraph.add_run(str(node))
            set_font(run)
        return

    if not isinstance(node, Tag):
        return

    if node.name == "code":
        run = paragraph.add_run(node.get_text())
        set_font(run, 10)
    elif node.name in ("strong", "b"):
        run = paragraph.add_run(node.get_text())
        set_font(run, bold=True)
    elif node.name in ("em", "i"):
        run = paragraph.add_run(node.get_text())
        set_font(run, italic=True)
    else:
        for child in node.children:
            add_text(paragraph, child)

def add_image(doc, image_tag):
    src = image_tag.get("src", "")
    path = (SOURCE.parent / src).resolve()

    if not path.is_file():
        raise FileNotFoundError(f"Khong tim thay anh: {path}")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Inches(5.35))

def add_caption(doc, tag):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.keep_with_next = False
    for child in tag.children:
        add_text(p, child)
    for run in p.runs:
        run.italic = True
        run.font.size = Pt(10.5)

def main():
    if not SOURCE.is_file():
        raise FileNotFoundError(f"Khong tim thay Markdown: {SOURCE}")

    if OUTPUT.exists():
        raise FileExistsError(
            f"{OUTPUT.name} da ton tai. Dung lai de tranh ghi de."
        )

    source_text = SOURCE.read_text(encoding="utf-8")
    refs = re.findall(r'!\[[^\]]*\]\(([^)]+)\)', source_text)
    names = {Path(ref).name for ref in refs}

    if names != EXPECTED or len(refs) != 5:
        raise ValueError(f"Danh sach anh khong dung: {refs}")

    for ref in refs:
        if not (SOURCE.parent / ref).is_file():
            raise FileNotFoundError(f"Thieu anh: {ref}")

    html = markdown.markdown(
        source_text,
        extensions=["tables", "fenced_code", "sane_lists"]
    )
    soup = BeautifulSoup(html, "html.parser")

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(1.7)
    section.bottom_margin = Cm(1.7)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(11.5)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(4)

    for name, size in [
        ("Heading 1", 15),
        ("Heading 2", 13),
        ("Heading 3", 12),
    ]:
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.font.size = Pt(size)
        style.font.bold = True
        style.paragraph_format.space_before = Pt(7)
        style.paragraph_format.space_after = Pt(3)
        style.paragraph_format.keep_with_next = True

    blocks = list(soup.children)
    i = 0

    while i < len(blocks):
        tag = blocks[i]

        if not isinstance(tag, Tag):
            i += 1
            continue

        if tag.name in ("h1", "h2", "h3", "h4"):
            level = min(int(tag.name[1]), 3)
            p = doc.add_heading(level=level)
            for child in tag.children:
                add_text(p, child)

        elif tag.name == "p" and tag.find("img"):
            image_tag = tag.find("img")
            add_image(doc, image_tag)

            if i + 1 < len(blocks):
                next_tag = blocks[i + 1]
                if isinstance(next_tag, Tag) and next_tag.name == "p":
                    if next_tag.find(["em", "i"]):
                        add_caption(doc, next_tag)
                        i += 1

        elif tag.name == "p":
            p = doc.add_paragraph()
            for child in tag.children:
                add_text(p, child)

        elif tag.name in ("ul", "ol"):
            for li in tag.find_all("li", recursive=False):
                p = doc.add_paragraph(style="List Bullet" if tag.name == "ul" else "List Number")
                p.paragraph_format.space_after = Pt(1)
                for child in li.children:
                    add_text(p, child)

        i += 1

    doc.save(OUTPUT)

    check = Document(OUTPUT)
    image_count = sum(
        1 for rel in check.part.rels.values()
        if "image" in rel.reltype
    )
    captions = [
        p.text for p in check.paragraphs
        if p.text.startswith("Hình 3.")
    ]

    print("DA TAO:", OUTPUT)
    print("SO ANH:", image_count)
    print("SO CHU THICH:", len(captions))
    for caption in captions:
        print("-", caption)
    print("DUNG LUONG:", OUTPUT.stat().st_size, "bytes")

if __name__ == "__main__":
    main()

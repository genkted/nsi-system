"""Генерация текста выступления: rech_zashity.md и rech_zashity.docx из speech_data.py."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from docx import Document  # noqa: E402
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm, Pt, RGBColor  # noqa: E402

import speech_data as D  # noqa: E402

NAVY = "3D2B1F"
BLUE = "B45309"
DARK = "262626"
GRAY = "595959"
SOFT = "F2F2F2"
WHITE = "FFFFFF"


# --------------------------------------------------------------------------- #
# Markdown
# --------------------------------------------------------------------------- #
def build_md():
    L = [f"# {D.TITLE}", "", f"**{D.SUBTITLE}**", ""]
    for item in D.INTRO:
        L.append(f"- {item}")
    L += ["", "## Роли и тайминг", ""]
    for who, rng, theme in D.ROLES:
        L.append(f"- **{who}** — {rng}. {theme}")
    L += ["", "| № | Слайд | Докладчик | Время |", "|---:|---|---|---|"]
    for b in D.BLOCKS:
        L.append(f"| {b['n']} | {b['title']} | Докладчик {b['speaker']} | {b['time']} |")
    for s in (1, 2):
        who, rng, theme = D.ROLES[s - 1]
        L += ["", f"## Часть {s}. {who} ({rng})", ""]
        for b in [x for x in D.BLOCKS if x["speaker"] == s]:
            L += [f"### Слайд {b['n']}. {b['title']} · {b['time']}", ""]
            for para in b["paras"]:
                L += [para, ""]
            if b.get("bullets"):
                L += [f"*{b['subhead']}*", ""] + [f"- {x}" for x in b["bullets"]] + [""]
    L += ["## Подготовка к защите", ""] + [f"- {t}" for t in D.TIPS]
    L += ["", "## Вопросы, к которым стоит подготовиться", ""]
    for q, a in D.QA:
        L += [f"**{q}**", "", a, ""]
    out = HERE / "rech_zashity.md"
    out.write_text("\n".join(L).rstrip() + "\n", encoding="utf-8")
    return out


# --------------------------------------------------------------------------- #
# DOCX
# --------------------------------------------------------------------------- #
def _font(run, size=11, bold=False, italic=False, color=DARK, name="Calibri"):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), name)


def _par(container, runs, size=11.5, space_after=6, space_before=0, line=1.15, align=None,
         keep_next=False, left_indent=None, first_indent=None):
    p = container.add_paragraph() if hasattr(container, "add_paragraph") else container
    pf = p.paragraph_format
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(space_before)
    pf.line_spacing = line
    if keep_next:
        pf.keep_with_next = True
    if align is not None:
        p.alignment = align
    if left_indent is not None:
        pf.left_indent = Cm(left_indent)
    if first_indent is not None:
        pf.first_line_indent = Cm(first_indent)
    if isinstance(runs, str):
        runs = [(runs, {})]
    for text, st in runs:
        r = p.add_run(text)
        _font(r, size=st.get("size", size), bold=st.get("bold", False), italic=st.get("italic", False),
              color=st.get("color", DARK))
    return p


def _bottom_border(p, color=BLUE, sz=12):
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pPr.append(pBdr)


def _shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def _make_table(doc, headers, rows, widths_cm, font=9.5):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    for i, h in enumerate(headers):
        c = t.cell(0, i)
        c.width = Cm(widths_cm[i])
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        _shade(c, NAVY)
        p = c.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        _font(p.add_run(h), size=font, bold=True, color=WHITE)
    for ri, row in enumerate(rows, start=1):
        for ci, val in enumerate(row):
            c = t.cell(ri, ci)
            c.width = Cm(widths_cm[ci])
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if ri % 2 == 0:
                _shade(c, SOFT)
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(1.5)
            if isinstance(val, tuple):
                text, bold, color = val
            else:
                text, bold, color = val, False, DARK
            _font(p.add_run(text), size=font, bold=bold, color=color)
    return t


def build_docx():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin, sec.right_margin = Cm(2.2), Cm(2.0)
    sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.8)
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)

    # колонтитул со страницей
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _font(fp.add_run("Текст выступления к защите · стр. "), size=8.5, color="808080")
    r = fp.add_run()
    _font(r, size=8.5, color="808080")
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r._r.append(fld_begin)
    r._r.append(instr)
    r._r.append(fld_end)

    # шапка документа
    _par(doc, [(D.TITLE, {"size": 21, "bold": True, "color": NAVY})], space_after=3, line=1.0)
    p = _par(doc, [(D.SUBTITLE, {"size": 13.5, "bold": True, "color": BLUE})], space_after=10, line=1.05)
    _bottom_border(p, BLUE, 14)

    for item in D.INTRO:
        _par(doc, [("• ", {"bold": True, "color": BLUE, "size": 10.5}), (item, {"size": 10.5, "color": DARK})],
             space_after=3, line=1.08, left_indent=0.45)

    _par(doc, [("Роли и тайминг", {"size": 13.5, "bold": True, "color": NAVY})],
         space_before=10, space_after=5, keep_next=True)
    _make_table(
        doc,
        ["Докладчик", "Слайды и время", "Что раскрывает"],
        [[(who, True, NAVY), rng, theme] for who, rng, theme in D.ROLES],
        [2.6, 3.7, 10.2],
        font=9.5,
    )
    _par(doc, [("Тайминг по слайдам", {"size": 13.5, "bold": True, "color": NAVY})],
         space_before=12, space_after=5, keep_next=True)
    _make_table(
        doc,
        ["№", "Слайд", "Докладчик", "Время"],
        [[str(b["n"]), b["title"], f"Докладчик {b['speaker']}", b["time"]] for b in D.BLOCKS],
        [1.0, 9.0, 3.2, 3.0],
        font=9.5,
    )

    for s in (1, 2):
        who, rng, theme = D.ROLES[s - 1]
        doc.add_page_break()
        p = _par(doc, [(f"Часть {s}. {who}", {"size": 16, "bold": True, "color": NAVY}),
                       (f"   ·   {rng}", {"size": 11, "bold": True, "color": BLUE})],
                 space_after=2, line=1.0, keep_next=True)
        p2 = _par(doc, [(theme, {"size": 10, "italic": True, "color": GRAY})], space_after=10, line=1.05)
        _bottom_border(p2, BLUE, 10)

        for b in [x for x in D.BLOCKS if x["speaker"] == s]:
            _par(doc, [(f"Слайд {b['n']}. {b['title']}", {"size": 12.5, "bold": True, "color": NAVY}),
                       (f"    {b['time']}  ·  Докладчик {b['speaker']}", {"size": 9.5, "bold": False, "color": GRAY})],
                 space_before=10, space_after=3, line=1.05, keep_next=True)
            for para in b["paras"]:
                is_mark = para.startswith("[Включается видеозапись")
                _par(doc, [(para, {"size": 11.5 if not is_mark else 10.5,
                                   "italic": is_mark, "color": GRAY if is_mark else DARK})],
                     space_after=5, line=1.17, first_indent=None)
            if b.get("bullets"):
                _par(doc, [(b["subhead"], {"size": 10.5, "bold": True, "color": BLUE})],
                     space_before=3, space_after=3, line=1.05, keep_next=True)
                for x in b["bullets"]:
                    _par(doc, [("–  ", {"size": 10.5, "color": BLUE, "bold": True}),
                               (x, {"size": 10.5, "color": DARK})],
                         space_after=2, line=1.08, left_indent=0.55)

    doc.add_page_break()
    _par(doc, [("Подготовка к защите", {"size": 16, "bold": True, "color": NAVY})],
         space_after=8, line=1.0)
    for i, t in enumerate(D.TIPS, start=1):
        _par(doc, [(f"{i}.  ", {"size": 11, "bold": True, "color": BLUE}), (t, {"size": 11, "color": DARK})],
             space_after=6, line=1.15, left_indent=0.5, first_indent=-0.5)

    _par(doc, [("Вопросы, к которым стоит подготовиться", {"size": 15, "bold": True, "color": NAVY})],
         space_before=14, space_after=6, line=1.0, keep_next=True)
    for q, a in D.QA:
        _par(doc, [(q, {"size": 11, "bold": True, "color": NAVY})], space_before=4, space_after=2,
             line=1.08, keep_next=True)
        _par(doc, [(a, {"size": 10.5, "color": DARK})], space_after=5, line=1.12)

    out = HERE / "rech_zashity.docx"
    doc.save(out)
    return out


def main():
    md = build_md()
    docx = build_docx()
    print("saved", md)
    print("saved", docx)


if __name__ == "__main__":
    main()

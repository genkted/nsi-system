"""Оформление презентации v2 (python-pptx): простой «человеческий» стиль без карточек и чипов."""

from lxml import etree
from PIL import Image
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

SHOTS = None
SANS = "Calibri"
MONO = "Consolas"
TOTAL = 16
X0 = 0.6
XR = 12.733
CW = 12.133


def rgb(h):
    return RGBColor.from_string(h)


NAVY = rgb("3D2B1F")
BLUE = rgb("B45309")
PALE = rgb("F7EBDD")
DARK = rgb("262626")
GRAY = rgb("595959")
MID = rgb("808080")
LINE = rgb("BFBFBF")
SOFT = rgb("E7E6E6")
LIGHT = rgb("F2F2F2")
WHITE = rgb("FFFFFF")
GREEN = rgb("548235")
GREEN_L = rgb("E2EFDA")
GOLD = rgb("BF9000")
GOLD_L = rgb("FFF2CC")
RED = rgb("C00000")
RED_L = rgb("FCE4E4")
ARCH_L = rgb("EDEDED")


def style_run(run, size=16, bold=False, color=DARK, font=SANS, italic=False):
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    f.name = font
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", font)


def _set_bullet(p, color="B45309", indent=0.22, char="•"):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(indent))))
    pPr.set("indent", str(int(-Inches(indent))))
    buClr = etree.SubElement(pPr, qn("a:buClr"))
    etree.SubElement(buClr, qn("a:srgbClr")).set("val", color)
    etree.SubElement(pPr, qn("a:buFont")).set("typeface", "Arial")
    etree.SubElement(pPr, qn("a:buChar")).set("char", char)


def text_block(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, margins=(0, 0, 0, 0)):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = (Inches(m) for m in margins)
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        size = para.get("size", 16)
        color = para.get("color", DARK)
        bold = para.get("bold", False)
        font = para.get("font", SANS)
        p.alignment = para.get("align", PP_ALIGN.LEFT)
        p.space_after = Pt(para.get("space", 6))
        p.space_before = Pt(para.get("before", 0))
        p.line_spacing = para.get("line", 1.05)
        if para.get("bullet"):
            _set_bullet(p, para["bullet"] if isinstance(para["bullet"], str) else "B45309",
                        para.get("indent", 0.22), para.get("char", "•"))
        for text, st in (para.get("runs") or [(para.get("t", ""), {})]):
            r = p.add_run()
            r.text = text
            style_run(r, size=st.get("size", size), bold=st.get("bold", bold), color=st.get("color", color),
                      font=st.get("font", font), italic=st.get("italic", False))
    return box


def P(text, size=16, color=DARK, bold=False, font=SANS, bullet=None, space=6, line=1.05,
      align=PP_ALIGN.LEFT, before=0, indent=0.22, char="•"):
    d = {"t": text, "size": size, "color": color, "bold": bold, "font": font, "space": space,
         "line": line, "align": align, "before": before, "indent": indent, "char": char}
    if bullet:
        d["bullet"] = bullet
    return d


def RP(runs, size=16, color=DARK, bullet=None, space=6, line=1.05, align=PP_ALIGN.LEFT, before=0, indent=0.22):
    d = {"runs": runs, "size": size, "color": color, "space": space, "line": line, "align": align,
         "before": before, "indent": indent}
    if bullet:
        d["bullet"] = bullet
    return d


def rect(slide, x, y, w, h, fill=WHITE, line=None, lw=1.0, dash=None, shape=MSO_SHAPE.RECTANGLE):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.shadow.inherit = False
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(lw)
        if dash:
            ln = shp.line._get_or_add_ln()
            pd = etree.SubElement(ln, qn("a:prstDash"))
            pd.set("val", dash)
    return shp


def arrow(slide, x1, y1, x2, y2, color=NAVY, width=1.5):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn("a:tailEnd"))
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")
    return c


def new_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    return slide


def header(slide, title, size=27):
    text_block(slide, X0, 0.3, CW, 0.66, [P(title, size=size, color=NAVY, bold=True, space=0, line=1.0)])
    rect(slide, X0, 1.07, CW, 0.015, fill=LINE)
    rect(slide, X0, 1.055, 1.55, 0.04, fill=BLUE)


def footer(slide, n):
    rect(slide, X0, 7.02, CW, 0.012, fill=SOFT)
    text_block(slide, X0, 7.1, 9.5, 0.24, [P(
        "ИС управления НСИ металлургического предприятия · учебный проект · 2026",
        size=9, color=MID, space=0)])
    text_block(slide, XR - 0.8, 7.1, 0.8, 0.24, [P(str(n), size=9.5, color=NAVY, bold=True,
                                                      align=PP_ALIGN.RIGHT, space=0)])


def heading(slide, x, y, w, text, color=BLUE, size=15):
    text_block(slide, x, y, w, 0.3, [P(text, size=size, color=color, bold=True, space=0)])


def pic(slide, name, x, y, w=None, h=None, border=True):
    path = SHOTS / name
    iw, ih = Image.open(path).size
    aspect = iw / ih
    if w is None and h is None:
        raise ValueError("нужна ширина или высота")
    if w is None:
        w = h * aspect
    if h is None:
        h = w / aspect
    if w / h > aspect:
        w = h * aspect
    else:
        h = w / aspect
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    if border:
        rect(slide, x - 0.015, y - 0.015, w + 0.03, h + 0.03, fill=None, line=LINE, lw=0.75)
    return w, h


def caption(slide, x, y, w, text, size=10.5, color=GRAY, align=PP_ALIGN.LEFT, italic=False):
    text_block(slide, x, y, w, 0.4, [P(text, size=size, color=color, align=align, space=0, line=1.02,
                                         font=SANS)], )
    # курсив отдельным прогоном не нужен — оставляем обычный текст


def table(slide, x, y, col_widths, row_heights):
    rows, cols = len(row_heights), len(col_widths)
    gf = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(sum(col_widths)), Inches(sum(row_heights)))
    tbl = gf.table
    tblPr = tbl._tbl.tblPr
    for el in tblPr.findall(qn("a:tableStyleId")):
        tblPr.remove(el)
    st = etree.SubElement(tblPr, qn("a:tableStyleId"))
    st.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # No Style, No Grid
    for i, wd in enumerate(col_widths):
        tbl.columns[i].width = Inches(wd)
    for i, ht in enumerate(row_heights):
        tbl.rows[i].height = Inches(ht)
    return tbl


def _bottom_border(cell, color="BFBFBF"):
    tcPr = cell._tc.get_or_add_tcPr()
    lnB = etree.Element(qn("a:lnB"))
    lnB.set("w", "9525")
    sf = etree.SubElement(lnB, qn("a:solidFill"))
    etree.SubElement(sf, qn("a:srgbClr")).set("val", color)
    tcPr.insert(0, lnB)


def cell(cell, text, size=13, bold=False, color=DARK, fill=WHITE, align=PP_ALIGN.LEFT, font=SANS,
         border=True, runs=None, margins=(0.1, 0.04, 0.08, 0.04)):
    cell.margin_left = Inches(margins[0])
    cell.margin_top = Inches(margins[1])
    cell.margin_right = Inches(margins[2])
    cell.margin_bottom = Inches(margins[3])
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.fill.solid()
    cell.fill.fore_color.rgb = fill
    if border:
        _bottom_border(cell)
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    for r_text, st in (runs or [(text, {})]):
        r = p.add_run()
        r.text = r_text
        style_run(r, size=st.get("size", size), bold=st.get("bold", bold), color=st.get("color", color),
                  font=st.get("font", font), italic=st.get("italic", False))
    return cell

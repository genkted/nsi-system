"""Примитивы оформления презентации НСИ (python-pptx)."""

from lxml import etree
from PIL import Image
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

ROOT = None  # заполняет build_presentation.py
SHOTS = None

# палитра
NAVY = RGBColor.from_string("1F2D3D")
NAVY_2 = RGBColor.from_string("2A3F57")
BLUE = RGBColor.from_string("2B6CB0")
BLUE_D = RGBColor.from_string("1F4E82")
BLUE_L = RGBColor.from_string("E8F0FA")
BG = RGBColor.from_string("F4F6F9")
WHITE = RGBColor.from_string("FFFFFF")
TEXT = RGBColor.from_string("2D3748")
MUTED = RGBColor.from_string("718096")
BORDER = RGBColor.from_string("DCE2EA")
GREEN = RGBColor.from_string("2F855A")
GREEN_L = RGBColor.from_string("E6F4EC")
ORANGE = RGBColor.from_string("C05621")
ORANGE_L = RGBColor.from_string("FDF1E3")
RED = RGBColor.from_string("C53030")
RED_L = RGBColor.from_string("FDECEC")
TEAL = RGBColor.from_string("2C7A7B")
TEAL_L = RGBColor.from_string("E6F4F4")
PURPLE = RGBColor.from_string("5B4B8A")
PURPLE_L = RGBColor.from_string("EEEAF7")
GRAY_L = RGBColor.from_string("EDF0F4")
LIGHT_TEXT = RGBColor.from_string("CBD5E0")
ACCENT_L = RGBColor.from_string("63B3ED")

X0 = 0.6
CW = 12.133
TOTAL = 19
SANS = "Segoe UI"
MONO = "Consolas"


def style_run(run, size=12, bold=False, color=TEXT, font=SANS, italic=False):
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


def _line(color, width):
    def apply(shape):
        shape.line.color.rgb = color
        shape.line.width = Pt(width)
    return apply


def rect(slide, x, y, w, h, fill=WHITE, line=None, lw=0.75, radius=None, shape=MSO_SHAPE.RECTANGLE, transparency=None):
    if radius is not None:
        shape = MSO_SHAPE.ROUNDED_RECTANGLE
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.shadow.inherit = False
    if radius is not None:
        shp.adjustments[0] = radius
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
    if shp.has_text_frame:
        shp.text_frame.text = ""
    return shp


def card(slide, x, y, w, h, fill=WHITE, line=BORDER, radius=0.06, lw=0.75):
    return rect(slide, x, y, w, h, fill=fill, line=line, lw=lw, radius=radius)


def oval(slide, x, y, w, h, fill, line=None):
    return rect(slide, x, y, w, h, fill=fill, line=line, shape=MSO_SHAPE.OVAL)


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


def _set_bullet(p, color="2B6CB0", indent=0.2, char="•"):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(indent))))
    pPr.set("indent", str(int(-Inches(indent))))
    buClr = etree.SubElement(pPr, qn("a:buClr"))
    srgb = etree.SubElement(buClr, qn("a:srgbClr"))
    srgb.set("val", color)
    buFont = etree.SubElement(pPr, qn("a:buFont"))
    buFont.set("typeface", "Arial")
    buChar = etree.SubElement(pPr, qn("a:buChar"))
    buChar.set("char", char)


def text_block(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, margins=(0, 0, 0, 0)):
    """paras: список dict {t | runs, size, color, bold, font, bullet, char, indent, space, before, line, align}."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = (Inches(m) for m in margins)
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        size = para.get("size", 12)
        color = para.get("color", TEXT)
        bold = para.get("bold", False)
        font = para.get("font", SANS)
        p.alignment = para.get("align", PP_ALIGN.LEFT)
        p.space_after = Pt(para.get("space", 5))
        p.space_before = Pt(para.get("before", 0))
        p.line_spacing = para.get("line", 1.06)
        if para.get("bullet"):
            bcol = para["bullet"] if isinstance(para["bullet"], str) else "2B6CB0"
            _set_bullet(p, bcol, para.get("indent", 0.2), para.get("char", "•"))
        runs = para.get("runs") or [(para.get("t", ""), {})]
        for text, st in runs:
            r = p.add_run()
            r.text = text
            style_run(
                r,
                size=st.get("size", size),
                bold=st.get("bold", bold),
                color=st.get("color", color),
                font=st.get("font", font),
                italic=st.get("italic", False),
            )
    return box


def P(text, size=12, color=TEXT, bold=False, font=SANS, bullet=None, space=5, line=1.06,
      align=PP_ALIGN.LEFT, before=0, indent=0.2, char="•"):
    d = {"t": text, "size": size, "color": color, "bold": bold, "font": font, "space": space,
         "line": line, "align": align, "before": before, "indent": indent, "char": char}
    if bullet:
        d["bullet"] = bullet
    return d


def RP(runs, size=12, color=TEXT, bullet=None, space=5, line=1.06, align=PP_ALIGN.LEFT, before=0, indent=0.2, font=SANS):
    d = {"runs": runs, "size": size, "color": color, "space": space, "line": line, "align": align,
         "before": before, "indent": indent, "font": font}
    if bullet:
        d["bullet"] = bullet
    return d


def chip(slide, x, y, text, fill=BLUE_L, color=BLUE, size=10, bold=True, h=0.3, w=None,
         line=None, radius=0.5, font=SANS, pad=0.14, align=PP_ALIGN.CENTER):
    width = w if w is not None else len(text) * size * 0.0098 + pad * 2 + (0.05 if bold else 0)
    shp = rect(slide, x, y, width, h, fill=fill, line=line, radius=radius)
    tf = shp.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = Inches(0.03)
    tf.margin_top = tf.margin_bottom = Inches(0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    style_run(r, size=size, bold=bold, color=color, font=font)
    return shp


# --------------------------------------------------------------------------- #
# Каркас слайда
# --------------------------------------------------------------------------- #
def new_slide(prs, bg=BG):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = bg
    return slide


def header(slide, kicker, title):
    rect(slide, X0, 0.4, 0.085, 0.72, fill=BLUE, radius=None)
    text_block(slide, X0 + 0.22, 0.36, CW - 0.3, 0.26, [P(kicker, size=10, color=BLUE, bold=True, space=0)])
    text_block(slide, X0 + 0.21, 0.6, CW - 0.3, 0.56, [P(title, size=24, color=NAVY, bold=True, space=0, line=1.0)])


def footer(slide, n, dark=False):
    line = RGBColor.from_string("3A4B60") if dark else BORDER
    txt = RGBColor.from_string("8FA3B8") if dark else RGBColor.from_string("8A97A8")
    rect(slide, X0, 7.02, CW, 0.012, fill=line)
    text_block(slide, X0, 7.1, 8.0, 0.24, [P("ИС управления НСИ металлургического предприятия · 2026", size=8.5, color=txt, space=0)])
    text_block(slide, X0 + CW - 1.6, 7.1, 1.6, 0.24, [P(f"{n:02d} / {TOTAL}", size=8.5, color=txt, space=0, align=PP_ALIGN.RIGHT)])


def label(slide, x, y, w, text, color=BLUE, size=10.5):
    text_block(slide, x, y, w, 0.26, [P(text, size=size, color=color, bold=True, space=0)])


# --------------------------------------------------------------------------- #
# Изображения и таблицы
# --------------------------------------------------------------------------- #
def pic(slide, name, x, y, w, h=None, border=True, shadow=False):
    """Вписать PNG в рамку (x, y, w, h), сохранив пропорции; вернуть фактические (x, y, w, h)."""
    path = SHOTS / name
    iw, ih = Image.open(path).size
    aspect = iw / ih
    if h is None:
        h = w / aspect
    if w / h > aspect:
        w2 = h * aspect
        x2 = x + (w - w2) / 2
        y2 = y
    else:
        h2 = w / aspect
        x2 = x
        y2 = y + (h - h2) / 2
        w, h = w, h
    pw = min(w, h * aspect)
    ph = pw / aspect
    px = x + (w - pw) / 2
    py = y + (h - ph) / 2
    slide.shapes.add_picture(str(path), Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))
    if border:
        rect(slide, px - 0.02, py - 0.02, pw + 0.04, ph + 0.04, fill=None, line=BORDER, lw=1.0)
    return px, py, pw, ph


def caption(slide, x, y, w, text, align=PP_ALIGN.LEFT):
    text_block(slide, x, y, w, 0.26, [P(text, size=9.5, color=MUTED, space=0, align=align)])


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


def cell(cell, text, size=10, bold=False, color=TEXT, fill=WHITE, align=PP_ALIGN.LEFT, font=SANS, runs=None):
    cell.margin_left = Inches(0.08)
    cell.margin_right = Inches(0.06)
    cell.margin_top = Inches(0.02)
    cell.margin_bottom = Inches(0.02)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    if fill is None:
        cell.fill.background()
    else:
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    for r_text, st in (runs or [(text, {})]):
        r = p.add_run()
        r.text = r_text
        style_run(r, size=st.get("size", size), bold=st.get("bold", bold), color=st.get("color", color), font=st.get("font", font))
    return cell

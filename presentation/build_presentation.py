"""Сборка презентации проекта НСИ: python build_presentation.py → nsi_presentation.pptx."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ppt_helpers as H  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.util import Inches  # noqa: E402

import slides_a  # noqa: E402
import slides_b  # noqa: E402
import slides_c  # noqa: E402

H.SHOTS = HERE / "screenshots"

SLIDES = [
    slides_a.s01, slides_a.s02, slides_a.s03, slides_a.s04, slides_a.s05, slides_a.s06, slides_a.s07,
    slides_b.s08, slides_b.s09, slides_b.s10, slides_b.s11, slides_b.s12, slides_b.s13,
    slides_c.s14, slides_c.s15, slides_c.s16, slides_c.s17, slides_c.s18, slides_c.s19,
]


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    for build in SLIDES:
        build(prs)
    for number, slide in enumerate(prs.slides, start=1):
        if number > 1:
            H.footer(slide, number)
    props = prs.core_properties
    props.title = "ИС управления НСИ металлургического предприятия"
    props.subject = "Презентация учебного командного проекта по ТЗ TZ_2.docx"
    props.author = "genkted"
    props.keywords = "НСИ, Django, DRF, Vue 3, Celery, RabbitMQ, MySQL, Docker"
    out = HERE / "nsi_presentation.pptx"
    prs.save(out)
    print(f"saved {out} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()

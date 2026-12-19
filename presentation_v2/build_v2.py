"""Сборка второй версии презентации: python build_v2.py → nsi_presentation_v2.pptx."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import v2_helpers as H  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.util import Inches  # noqa: E402

import v2_part1  # noqa: E402
import v2_part2  # noqa: E402
import v2_part3  # noqa: E402

H.SHOTS = HERE.parent / "presentation" / "screenshots"

SLIDES = [
    v2_part1.s01, v2_part1.s02, v2_part1.s03, v2_part1.s04,
    v2_part2.s05, v2_part2.s06, v2_part2.s07, v2_part2.s08,
    v2_part3.s09, v2_part3.s10, v2_part3.s11, v2_part3.s12, v2_part3.s13,
    v2_part3.s14, v2_part3.s15, v2_part3.s16,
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
    props.title = "Управление НСИ металлургического предприятия — презентация для защиты (вторая версия)"
    props.subject = "Учебный командный проект по ТЗ TZ_2.docx"
    props.author = "[ФИО, группа]"
    props.keywords = "НСИ, Django, DRF, Vue 3, Celery, RabbitMQ, MySQL, Docker"
    out = HERE / "nsi_presentation_v2.pptx"
    prs.save(out)
    print(f"saved {out} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()

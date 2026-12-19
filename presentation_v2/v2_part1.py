"""Слайды 1–4 второй версии презентации."""

from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from v2_helpers import *  # noqa: F401,F403


# 1. Титульный слайд ---------------------------------------------------------- #
def s01(prs):
    s = new_slide(prs)
    rect(s, 0, 0, 0.3, 7.5, fill=NAVY)
    text_block(s, 0.95, 1.5, 11.0, 0.32, [P(
        "Учебный командный проект по техническому заданию TZ_2.docx",
        size=13.5, color=BLUE, bold=True, space=0)])
    text_block(s, 0.95, 2.0, 11.2, 1.9, [P(
        "Управление нормативно-справочной информацией металлургического предприятия",
        size=38, color=NAVY, bold=True, space=0, line=1.03)])
    rect(s, 0.95, 4.18, 1.5, 0.055, fill=BLUE)
    text_block(s, 0.95, 4.45, 10.7, 0.9, [P(
        "Информационная система для ведения справочников, контроля качества данных, "
        "согласования изменений и интеграции по REST API",
        size=18, color=GRAY, space=0, line=1.15)])
    text_block(s, 0.95, 5.85, 11.0, 0.34, [P(
        "Выполнили: [ФИО, группа]  ·  [ФИО, группа]",
        size=15.5, color=NAVY, bold=True, space=0)])
    text_block(s, 0.95, 6.3, 11.0, 0.3, [P("2026", size=12.5, color=MID, space=0)])


# 2. Проблема ----------------------------------------------------------------- #
def s02(prs):
    s = new_slide(prs)
    header(s, "Проблема: справочные данные разрознены")
    heading(s, X0, 1.36, 5.8, "Как обстоит дело сейчас")
    left = [
        "Справочники материалов, оборудования и продукции ведутся в Excel и в разных учётных системах.",
        "Одни и те же позиции заводятся повторно: коды и наименования расходятся.",
        "Изменения не фиксируются — не видно, кто, что и когда поменял.",
        "Данные переносят вручную в ERP/MES, ошибки обнаруживаются уже в производстве.",
    ]
    text_block(s, X0, 1.8, 5.8, 3.4, [P(t, size=16.5, bullet="2E75B6", space=12, line=1.07) for t in left])

    rx = 6.83
    rw = XR - rx
    heading(s, rx, 1.36, rw, "К чему это приводит")
    right = [
        "Дубли позиций и путаница в номенклатуре.",
        "Ошибки в закупках, рецептурах и отчётности.",
        "Долгое согласование и потерянные правки.",
        "Нет разграничения прав: редактировать может любой сотрудник.",
    ]
    text_block(s, rx, 1.8, rw, 3.4, [P(t, size=16.5, bullet="2E75B6", space=12, line=1.07) for t in right])

    rect(s, X0, 5.55, CW, 1.0, fill=PALE)
    rect(s, X0, 5.55, 0.09, 1.0, fill=BLUE)
    text_block(s, 0.95, 5.55, 11.55, 1.0, [P(
        "Нужна единая система, в которой справочник настраивается без программиста, "
        "изменения проходят проверку качества и согласование, а внешние системы получают данные по API.",
        size=16.5, color=NAVY, bold=True, space=0, line=1.1)], anchor=MSO_ANCHOR.MIDDLE)


# 3. Цель и задачи ------------------------------------------------------------ #
def s03(prs):
    s = new_slide(prs)
    header(s, "Цель и задачи проекта")
    lw = 4.55
    heading(s, X0, 1.36, lw, "Цель")
    text_block(s, X0, 1.78, lw, 1.9, [P(
        "Спроектировать и реализовать информационную систему управления НСИ металлургического "
        "предприятия: единое хранение справочников, контроль качества, согласование изменений "
        "и API для интеграции.",
        size=16.5, color=DARK, space=0, line=1.12)])
    heading(s, X0, 3.86, lw, "Рамки проекта")
    scope = [
        "Учебный проект по ТЗ TZ_2.docx, сроки ограничены.",
        "Модульный монолит и один веб-интерфейс.",
        "Реальная интеграция с ERP/MES не разворачивалась: API, webhooks и учёт использования проверены на демо-данных.",
    ]
    text_block(s, X0, 4.28, lw + 0.15, 2.4, [P(t, size=14.5, bullet="2E75B6", space=9, line=1.06) for t in scope])

    rx = 5.55
    rw = XR - rx
    heading(s, rx, 1.36, rw, "Задачи")
    tasks = [
        "Спроектировать гибридную модель данных: справочники, атрибуты, записи, версии.",
        "Реализовать справочники с иерархией и динамическими атрибутами.",
        "Настроить роли, права на уровне справочника и согласование «maker-checker».",
        "Добавить правила качества, поиск дубликатов, импорт и экспорт CSV/XLSX.",
        "Реализовать REST API, аудит действий и учёт использования записей.",
        "Покрыть ключевые сценарии тестами, собрать проект в Docker и настроить CI.",
    ]
    paras = []
    for i, t in enumerate(tasks, 1):
        paras.append(RP([(f"{i}.  ", {"bold": True, "color": BLUE}), (t, {})],
                        size=16, space=14, line=1.07, indent=0.3))
    text_block(s, rx, 1.8, rw, 4.9, paras)


# 4. Архитектура -------------------------------------------------------------- #
def _sbox(s, x, y, w, h, title, sub, fill=WHITE, line=NAVY, tsize=14.5, ssize=11.5):
    rect(s, x, y, w, h, fill=fill, line=line, lw=1.25)
    text_block(s, x + 0.08, y + 0.13, w - 0.16, 0.32,
               [P(title, size=tsize, color=NAVY, bold=True, align=PP_ALIGN.CENTER, space=0)])
    text_block(s, x + 0.08, y + 0.49, w - 0.16, h - 0.52,
               [P(sub, size=ssize, color=GRAY, align=PP_ALIGN.CENTER, space=0, line=1.0)])


def s04(prs):
    s = new_slide(prs)
    header(s, "Архитектура системы")
    # верхний ряд
    _sbox(s, 0.65, 1.4, 2.2, 1.0, "Vue 3 SPA", "8 экранов · Pinia", fill=PALE, line=BLUE)
    _sbox(s, 3.2, 1.4, 1.8, 1.0, "nginx", "статика и прокси /api", fill=WHITE, line=MID)
    _sbox(s, 5.35, 1.4, 3.0, 1.0, "Django 5 + DRF", "REST API · TokenAuth · Swagger", fill=PALE, line=NAVY)
    _sbox(s, 9.45, 1.4, 3.25, 1.0, "MySQL 8", "справочники, записи, JSON", fill=PALE, line=NAVY)
    arrow(s, 2.87, 1.9, 3.18, 1.9)
    arrow(s, 5.02, 1.9, 5.33, 1.9)
    arrow(s, 8.37, 1.9, 9.43, 1.9)

    # асинхронный контур
    _sbox(s, 6.75, 3.25, 2.05, 0.95, "RabbitMQ", "очередь задач", fill=WHITE, line=GOLD, tsize=14)
    _sbox(s, 9.45, 3.25, 3.25, 0.95, "Celery worker + beat", "импорт, проверки, дубликаты",
          fill=WHITE, line=GREEN, tsize=14)
    arrow(s, 7.35, 2.43, 7.65, 3.22, color=GOLD)
    text_block(s, 7.72, 2.64, 0.9, 0.24, [P("задачи", size=10.5, color=GRAY, space=0)])
    arrow(s, 8.82, 3.72, 9.42, 3.72, color=GOLD)
    arrow(s, 11.1, 3.22, 11.1, 2.45, color=GREEN)

    heading(s, X0, 4.52, 6.0, "7 Django-приложений", size=13.5)
    text_block(s, X0, 4.85, CW, 0.3, [P(
        "accounts  ·  directories  ·  quality  ·  imports  ·  integration  ·  audit  ·  common",
        size=14, color=NAVY, font=MONO, space=0)])

    notes = [
        "Модульный монолит: общий сервисный слой используют REST API, фоновые задачи и management-команды.",
        "Гибридная модель данных: типовые поля и JSON, поэтому новый справочник не требует миграции БД.",
        "Асинхронные операции: импорт и экспорт, проверки качества, поиск дубликатов, пересчёт критичности.",
    ]
    text_block(s, X0, 5.4, CW, 1.5, [P(t, size=15, bullet="2E75B6", space=9, line=1.06) for t in notes])

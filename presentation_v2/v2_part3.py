"""Слайды 9–16 второй версии презентации: скриншоты, видео, тесты, итоги."""

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from v2_helpers import *  # noqa: F401,F403


# 9. Карточка записи ----------------------------------------------------------- #
def s09(prs):
    s = new_slide(prs)
    header(s, "Карточка записи и история версий")
    w, h = pic(s, "05_record_detail.png", X0, 1.36, w=7.5)
    caption(s, X0, 6.14, w, "Карточка записи AL-AD0 «Алюминий АД0»: значения атрибутов, версия, путь и история.")
    rx = 8.55
    rw = XR - rx
    heading(s, rx, 1.4, rw, "Что видно в карточке")
    bullets = [
        "Динамические атрибуты по схеме справочника: марка, ГОСТ, плотность, содержание углерода.",
        "Служебные поля: кто создал, изменил и утвердил запись, иерархический путь.",
        "История версий: утверждённые снимки с автором и датой.",
        "При повторной правке утверждённая запись возвращается на проверку.",
        "Действия зависят от статуса: утвердить, изменить, перевести в архив.",
    ]
    text_block(s, rx, 1.84, rw, 4.6, [P(t, size=15, bullet="2E75B6", space=11, line=1.07) for t in bullets])


# 10. Качество данных ---------------------------------------------------------- #
def s10(prs):
    s = new_slide(prs)
    header(s, "Качество данных: правила, прогоны и замечания")
    sw = 5.95
    pic(s, "06_quality.png", X0, 1.33, w=sw)
    pic(s, "06b_quality_issues.png", 6.783, 1.33, w=sw)
    caption(s, X0, 5.14, sw, "Правила «Материалов»: плотность 6–9, формат ГОСТ, обязательность марки.")
    caption(s, 6.783, 5.14, sw, "Открытое замечание по записи AL-AD0: значение плотности меньше 6.")
    notes = [
        "Правила задаются на справочник и атрибут: обязательность, формат, диапазон, уникальность, ссылка, межполевое условие. Серьёзность — предупреждение, ошибка или критическая.",
        "У «Материалов» три правила, два прогона и два замечания (открыто одно). Открытое критическое замечание блокирует утверждение записи; поиск дубликатов сравнивает значения записей.",
    ]
    text_block(s, X0, 5.72, CW, 1.2, [P(t, size=13.5, bullet="2E75B6", space=6, line=1.04) for t in notes])


# 11. Импорт и экспорт --------------------------------------------------------- #
def s11(prs):
    s = new_slide(prs)
    header(s, "Импорт, экспорт и фоновые задачи")
    pic(s, "07_imports.png", 6.67, 1.33, w=6.06)
    caption(s, 6.67, 5.18, 6.06, "Экран «Импорт и экспорт»: загрузка файла, dry-run, задачи импорта и экспорта.")
    bullets = [
        "Импорт CSV и XLSX: колонки code, name и коды атрибутов справочника.",
        "Режим «Проверка без записи» (dry-run): показывает ошибки в строках, не меняя данные.",
        "Экспорт справочника в CSV/XLSX; профили соответствия колонок (MappingProfile).",
        "Фоновые задачи Celery: импорт, экспорт, проверки качества, поиск дубликатов, пересчёт критичности.",
        "У каждой задачи есть статус, число строк, число ошибок и отчёт для скачивания.",
    ]
    text_block(s, X0, 1.4, 5.75, 4.4, [P(t, size=15, bullet="2E75B6", space=10, line=1.07) for t in bullets])
    rect(s, X0, 6.02, CW, 0.72, fill=PALE)
    text_block(s, 0.85, 6.02, CW - 0.5, 0.72, [P(
        "Локально задачи выполняются синхронно (CELERY_TASK_ALWAYS_EAGER=1), "
        "в Docker — через RabbitMQ, worker и beat.",
        size=14, color=NAVY, space=0)], anchor=MSO_ANCHOR.MIDDLE)


# 12. REST API и интеграция ---------------------------------------------------- #
def s12(prs):
    s = new_slide(prs)
    header(s, "REST API и интеграция")
    pic(s, "09_api_docs.png", 6.67, 1.33, w=6.06)
    caption(s, 6.67, 5.18, 6.06, "Swagger UI: спецификация OpenAPI 3, адрес /api/docs/.")
    bullets = [
        "Django REST Framework: 44 пути и 86 операций; документация OpenAPI 3 в Swagger UI (/api/docs/).",
        "Токен-аутентификация для SPA и внешних клиентов, сессии — для Django Admin.",
        "Разделы API: /auth, /directories, /attributes, /records, /quality, /import-jobs, /export-jobs, /audit, /stats.",
        "API-клиенты, webhooks, ключи идемпотентности и учёт использования записей (RecordUsage).",
    ]
    text_block(s, X0, 1.4, 5.75, 3.6, [P(t, size=14.5, bullet="2E75B6", space=9, line=1.06) for t in bullets])
    rect(s, X0, 5.02, 5.75, 1.38, fill=LIGHT, line=SOFT, lw=0.75)
    code = [
        "GET /api/records/?directory=1",
        "Authorization: Token <token>",
        '→ 200 OK  {"count": 6, "results": [...]}',
    ]
    text_block(s, 0.82, 5.16, 5.35, 1.1,
               [P("Пример запроса", size=11, color=GRAY, bold=True, space=4),
                ] + [P(t, size=11.5, color=NAVY, font=MONO, space=3, line=1.0) for t in code])


# 13. Дашборд и аудит ---------------------------------------------------------- #
def s13(prs):
    s = new_slide(prs)
    header(s, "Дашборд и журнал аудита")
    sw = 5.95
    pic(s, "02_dashboard.png", X0, 1.33, w=sw)
    pic(s, "08_audit.png", 6.783, 1.33, w=sw)
    caption(s, X0, 5.14, sw, "Дашборд: ключевые показатели и быстрые действия.")
    caption(s, 6.783, 5.14, sw, "Журнал аудита: фильтры по действию и объекту, детали изменений.")
    notes = [
        "Дашборд показывает 3 справочника, 9 записей (8 утверждено), критические замечания, кандидатов в дубликаты, открытые замечания и события за 24 часа; с него можно перейти к проверке качества, импорту и журналу.",
        "Журнал аудита фиксирует значимые действия: пользователь, IP-адрес, request_id, время и изменения before/after в JSON. Записи журнала не редактируются.",
    ]
    text_block(s, X0, 5.72, CW, 1.2, [P(t, size=13.5, bullet="2E75B6", space=6, line=1.04) for t in notes])


# 14. Слайд под видеозапись ---------------------------------------------------- #
def s14(prs):
    s = new_slide(prs)
    header(s, "Демонстрация работы системы")
    vx, vy, vw, vh = 0.6, 1.4, 8.75, 4.92
    rect(s, vx, vy, vw, vh, fill=rgb("1F1F1F"), line=BLUE, lw=1.5, dash="dash")
    cx, cy = vx + vw / 2, vy + vh / 2
    tri = rect(s, cx - 0.4, cy - 1.35, 0.8, 0.9, fill=BLUE, line=None, shape=MSO_SHAPE.ISOSCELES_TRIANGLE)
    tri.rotation = 90
    text_block(s, vx, cy - 0.30, vw, 0.5, [P("Место для видеозаписи", size=23, color=WHITE, bold=True,
                                              align=PP_ALIGN.CENTER, space=0)])
    text_block(s, vx, cy + 0.17, vw, 0.3, [P("PowerPoint: Вставка → Видео → Видео с этого устройства",
                                              size=11.5, color=rgb("A6A6A6"), align=PP_ALIGN.CENTER, space=0)])
    text_block(s, vx, cy + 0.45, vw, 0.3, [P("Ориентировочная длительность: 1,5–2 минуты",
                                              size=11.5, color=rgb("A6A6A6"), align=PP_ALIGN.CENTER, space=0)])

    rx = 9.75
    rw = XR - rx
    heading(s, rx, 1.42, rw, "Что показать в записи", size=14.5)
    items = [
        "Вход в систему и дашборд.",
        "Справочник «Материалы» и список записей.",
        "Карточка AL-AD0, история версий.",
        "Проверка качества и замечание.",
        "Импорт CSV в режиме dry-run.",
        "Swagger UI: запрос к /api/records/.",
        "Журнал аудита.",
    ]
    paras = [RP([(f"{i}. ", {"bold": True, "color": BLUE}), (t, {})], size=13, space=9, line=1.05, indent=0.26)
             for i, t in enumerate(items, 1)]
    text_block(s, rx, 1.86, rw, 3.9, paras)
    text_block(s, rx, 5.85, rw, 0.7, [P(
        "После вставки ролика удалите подсказки внутри рамки и этот список, если он не нужен.",
        size=11, color=GRAY, space=0, line=1.04)])


# 15. Тестирование и развёртывание --------------------------------------------- #
def s15(prs):
    s = new_slide(prs)
    header(s, "Тестирование, CI и запуск в Docker")
    lw = 5.8
    heading(s, X0, 1.36, lw, "Тестирование и CI")
    bullets = [
        "9 автотестов pytest: проекция атрибутов и иерархия, снимок версии, maker-checker, критическое замечание, CSV-импорт, поиск дубликатов, API.",
        "Проверки backend: ruff check, manage.py check, makemigrations, pytest.",
        "Сборка frontend: npm run build (Vite).",
        "GitHub Actions: два задания — backend и frontend; последний запуск на ветке main завершился успешно.",
    ]
    text_block(s, X0, 1.8, lw, 3.9, [P(t, size=15, bullet="2E75B6", space=10, line=1.07) for t in bullets])

    rx = 6.8
    rw = XR - rx
    heading(s, rx, 1.36, rw, "Docker Compose: 6 сервисов")
    rows = [
        ("db", "MySQL 8"),
        ("rabbitmq", "брокер сообщений для Celery"),
        ("backend", "Django 5 + gunicorn, REST API"),
        ("worker", "Celery worker: фоновые задачи"),
        ("beat", "Celery beat: расписание задач"),
        ("frontend", "nginx: Vue 3 SPA и прокси /api"),
    ]
    widths = [1.42, rw - 1.42]
    tbl = table(s, rx, 1.8, widths, [0.4] + [0.4] * len(rows))
    cell(tbl.cell(0, 0), "Сервис", size=12.5, bold=True, color=WHITE, fill=NAVY, margins=(0.08, 0.03, 0.06, 0.03))
    cell(tbl.cell(0, 1), "Назначение", size=12.5, bold=True, color=WHITE, fill=NAVY, margins=(0.08, 0.03, 0.06, 0.03))
    for i, (name, desc) in enumerate(rows, start=1):
        cell(tbl.cell(i, 0), name, size=12.5, bold=True, color=NAVY, fill=LIGHT, font=MONO, margins=(0.08, 0.03, 0.06, 0.03))
        cell(tbl.cell(i, 1), desc, size=12.5, color=DARK, fill=WHITE, margins=(0.08, 0.03, 0.06, 0.03))
    text_block(s, rx, 4.72, rw, 1.1, [P(
        "В Docker используются MySQL 8 и RabbitMQ; для локального запуска — SQLite и "
        "CELERY_TASK_ALWAYS_EAGER=1. Демо-данные создаются командой seed_demo.",
        size=13.5, color=GRAY, space=0, line=1.08)])

    rect(s, X0, 6.02, CW, 0.72, fill=PALE)
    text_block(s, 0.85, 6.02, CW - 0.5, 0.72, [P(
        "Репозиторий: github.com/genkted/nsi-system (ветка main)  ·  документация: README.md, docs/architecture.md, docs/er-model.md",
        size=13, color=NAVY, space=0)], anchor=MSO_ANCHOR.MIDDLE)


# 16. Итоги и планы ------------------------------------------------------------ #
def s16(prs):
    s = new_slide(prs)
    header(s, "Итоги и планы развития")
    lw = 5.85
    heading(s, X0, 1.36, lw, "Что сделано")
    done = [
        [("7 приложений, 21 модель. ", {"bold": True, "color": NAVY}),
         ("Гибридное хранение, проекция атрибутов, версии, аудит.", {})],
        [("3 справочника, 9 записей ", {"bold": True, "color": NAVY}),
         ("в демо-данных: динамические атрибуты, иерархия, статусы.", {})],
        [("Доступ и согласование. ", {"bold": True, "color": NAVY}),
         ("Роли admin, steward, analyst, integrator; maker-checker; критические замечания.", {})],
        [("Качество и обмен данными. ", {"bold": True, "color": NAVY}),
         ("Правила, прогоны, замечания, дубликаты, импорт и экспорт CSV/XLSX, задачи Celery.", {})],
        [("Интеграция. ", {"bold": True, "color": NAVY}),
         ("44 пути и 86 операций REST API, Swagger UI, аудит, учёт использования записей.", {})],
        [("Интерфейс и надёжность. ", {"bold": True, "color": NAVY}),
         ("8 экранов Vue 3, 9 тестов pytest, CI GitHub Actions, Docker Compose.", {})],
    ]
    text_block(s, X0, 1.8, lw, 4.0, [RP(runs, size=14, space=10, line=1.07) for runs in done])

    rx = 6.83
    rw = XR - rx
    heading(s, rx, 1.36, rw, "Планы развития")
    plans = [
        "Импорт классификаторов ОКПД2 и ОКВЭД.",
        "Интерфейс для API-клиентов, webhooks и отчётов об использовании.",
        "Очередь исходящих webhooks (outbox) с повторными доставками.",
        "E2E-сценарии Playwright и нагрузочные тесты импорта.",
        "Управление схемами атрибутов и профилями маппинга из интерфейса.",
    ]
    text_block(s, rx, 1.8, rw, 3.9, [P(t, size=14.5, bullet="2E75B6", space=10, line=1.07) for t in plans])

    rect(s, X0, 5.98, CW, 0.82, fill=NAVY)
    text_block(s, 0.9, 5.98, 8.4, 0.82, [P(
        "github.com/genkted/nsi-system  ·  Swagger UI: /api/docs/  ·  демо: admin / admin123",
        size=12.5, color=WHITE, space=0)], anchor=MSO_ANCHOR.MIDDLE)
    text_block(s, 8.6, 5.98, 3.85, 0.82, [P(
        "Спасибо за внимание!", size=16, color=WHITE, bold=True, align=PP_ALIGN.RIGHT, space=0)],
        anchor=MSO_ANCHOR.MIDDLE)

"""Слайды 8–13: скриншоты интерфейса и функциональные блоки."""

from ppt_helpers import *  # noqa: F401,F403


# 8. Справочники и записи ---------------------------------------------------- #
def s08(prs):
    s = new_slide(prs)
    header(s, "ИНТЕРФЕЙС · СПРАВОЧНИКИ", "Справочники и записи с динамическими атрибутами")
    bullets = [
        "Каталог справочников: код, наименование, иерархия (дерево / список), владелец, критичность, число записей",
        "Записи с поиском, фильтром по статусу и пагинацией; вложенность задаётся через parent",
        "Атрибуты из схемы справочника: string, int, decimal, date, bool, enum и ссылка на другой справочник",
        "Валидация обязательности, уникальности, формата, диапазона, enum и ссылочной целостности",
    ]
    text_block(s, X0, 1.48, 4.3, 2.6, [P(b, size=12, color=TEXT, bullet="2B6CB0", space=8, indent=0.2, line=1.08) for b in bullets])
    caption(s, X0, 4.02, 4.3, "Справочники: «Оборудование», «Материалы», «Продукция»")
    pic(s, "03_directories.png", X0, 4.3, 4.28, 2.62)
    pic(s, "04_records.png", 5.18, 1.5, 7.55, 4.72)
    caption(s, 5.18, 6.32, 7.55, "Список записей справочника «Материалы»: коды, статусы, версии и действия")


# 9. Карточка записи --------------------------------------------------------- #
def s09(prs):
    s = new_slide(prs)
    header(s, "ИНТЕРФЕЙС · ЗАПИСЬ", "Карточка записи: атрибуты, служебные поля, история версий")
    pic(s, "05_record_detail.png", X0, 1.5, 7.55, 4.72)
    caption(s, X0, 6.32, 7.55, "Карточка записи AL-AD0 «Алюминий АД0»: значения атрибутов, версия, путь и история")
    rx = 8.36
    rw = X0 + CW - rx
    bullets = [
        "Динамические атрибуты по схеме справочника: марка, ГОСТ, плотность, углерод и другие",
        "Служебные поля: кто создал, изменил и утвердил, дата утверждения, иерархический путь",
        "История версий: каждый утверждённый снимок с автором и временем",
        "Действия по статусу: «В архив» для утверждённой записи, редактирование возвращает её на проверку",
    ]
    text_block(s, rx, 1.5, rw, 3.0, [P(b, size=12, color=TEXT, bullet="2B6CB0", space=9, indent=0.2, line=1.08) for b in bullets])
    card(s, rx, 4.55, rw, 1.78, fill=WHITE, line=BORDER)
    text_block(s, rx + 0.2, 4.66, rw - 0.4, 0.26, [P("ВЕРСИЯ КАК СНИМОК", size=10, color=BLUE, bold=True, space=0)])
    text_block(s, rx + 0.2, 4.94, rw - 0.4, 1.3, [
        P("Версия 2 у записи ST-45: в списке видно, что запись менялась после первичного утверждения.", size=10.5, color=TEXT, bullet="2B6CB0", space=4, indent=0.18),
        P("Снимок RecordVersion хранит состояние атрибутов на момент утверждения — его можно сравнить с текущим.", size=10.5, color=TEXT, bullet="2B6CB0", space=4, indent=0.18),
    ])


# 10. Качество данных --------------------------------------------------------- #
def s10(prs):
    s = new_slide(prs)
    header(s, "ИНТЕРФЕЙС · КАЧЕСТВО", "Качество данных: правила, прогоны, замечания и дубликаты")
    pic(s, "06_quality.png", X0, 1.46, 6.0, 3.75)
    pic(s, "06b_quality_issues.png", 6.73, 1.46, 6.0, 3.75)
    caption(s, X0, 5.27, 6.0, "Правила справочника «Материалы»: required / format / range и уровни серьёзности")
    caption(s, 6.73, 5.27, 6.0, "Замечание прогона: density < 6 → предупреждение со статусом «Открыто»")
    cards = [
        ("6 типов правил", "required · format · range · unique · reference · cross_field. Настраиваются на справочник и атрибут.", BLUE),
        ("Прогоны и замечания", "ValidationRun (вручную или Celery) → ValidationIssue: open → resolved / ignored. Критические блокируют утверждение.", ORANGE),
        ("Дубликаты и критичность", "Кандидаты пар записей со степенью сходства → «Объединить» или «Отклонить». Критичность справочника пересчитывается по ссылкам и использованию.", GREEN),
    ]
    gw = (CW - 2 * 0.2) / 3
    for i, (t, d, col) in enumerate(cards):
        x = X0 + i * (gw + 0.2)
        card(s, x, 5.66, gw, 1.2, fill=WHITE, line=BORDER)
        rect(s, x, 5.66, gw, 0.06, fill=col, radius=None)
        text_block(s, x + 0.2, 5.78, gw - 0.4, 0.26, [P(t, size=11.5, color=NAVY, bold=True, space=0)])
        text_block(s, x + 0.2, 6.06, gw - 0.38, 0.76, [P(d, size=9.8, color=TEXT, space=0, line=1.03)])


# 11. Импорт и экспорт -------------------------------------------------------- #
def s11(prs):
    s = new_slide(prs)
    header(s, "ИНТЕРФЕЙС · ИМПОРТ / ЭКСПОРТ", "Импорт, экспорт и фоновые задачи Celery")
    bullets = [
        "Загрузка CSV и XLSX: колонки code, name и коды атрибутов справочника",
        "Режим «Проверка без записи» (dry-run): отчёт об ошибках без изменения данных",
        "Задачи импорта и экспорта: статус, число строк, успешные и ошибочные, отчёт",
        "Экспорт CSV/XLSX по справочнику; профили маппинга колонок (MappingProfile)",
    ]
    text_block(s, X0, 1.5, 4.35, 2.9, [P(b, size=12, color=TEXT, bullet="2B6CB0", space=8, indent=0.2, line=1.08) for b in bullets])
    card(s, X0, 4.62, 4.35, 1.78, fill=NAVY, line=None)
    text_block(s, X0 + 0.22, 4.74, 3.9, 0.26, [P("CELERY + RABBITMQ", size=10, color=ACCENT_L, bold=True, space=0)])
    tasks = ["imports.process_import_job", "imports.process_export_job", "quality.validate_directory", "quality.find_duplicates", "directories.recalculate_criticality"]
    text_block(s, X0 + 0.22, 5.03, 4.0, 1.3, [P(t, size=9.5, color=WHITE, font=MONO, space=3, line=1.0) for t in tasks])
    pic(s, "07_imports.png", 5.18, 1.5, 7.55, 4.72)
    caption(s, 5.18, 6.32, 7.55, "Экран «Импорт / экспорт»: dry-run, история задач и скачивание отчётов")


# 12. Интеграция и API -------------------------------------------------------- #
def s12(prs):
    s = new_slide(prs)
    header(s, "ИНТЕГРАЦИЯ", "REST API, Swagger и интеграционный контур")
    bullets = [
        "Django REST Framework: 44 пути, 86 операций, OpenAPI 3 и Swagger UI (/api/docs/)",
        "Токен-аутентификация для SPA и внешних клиентов; сессии — для Django Admin",
        "API-клиенты, webhooks и ключи идемпотентности (IdempotencyRecord)",
        "RecordUsage: учёт обращений внешних систем к записи — фактор критичности справочника",
        "Группы эндпоинтов: /auth, /directories, /attributes, /records, /quality, /import-jobs, /audit, /stats",
    ]
    text_block(s, X0, 1.5, 4.4, 3.2, [P(b, size=11.8, color=TEXT, bullet="2B6CB0", space=7, indent=0.2, line=1.06) for b in bullets])
    card(s, X0, 4.62, 4.4, 1.78, fill=NAVY, line=None)
    text_block(s, X0 + 0.2, 4.72, 4.0, 0.24, [P("ПРИМЕР ЗАПРОСА", size=9.5, color=ACCENT_L, bold=True, space=0)])
    lines = [
        [("GET ", {"color": RGBColor.from_string("68D391"), "bold": True}), ("/api/records/?directory=1", {"color": WHITE})],
        [("Authorization: ", {"color": LIGHT_TEXT}), ("Token <token>", {"color": WHITE})],
        [("→ 200 OK  ", {"color": RGBColor.from_string("68D391"), "bold": True}), ('{"count": 6, "results": […] }', {"color": WHITE})],
    ]
    text_block(s, X0 + 0.2, 5.0, 4.05, 1.3, [RP(r, size=9.5, font=MONO, space=5, line=1.0) for r in lines])
    pic(s, "09_api_docs.png", 5.24, 1.5, 7.5, 4.7)
    caption(s, 5.24, 6.3, 7.5, "Swagger UI: NSI Management API · OpenAPI 3.0 · /api/docs/")


# 13. Аудит и дашборд --------------------------------------------------------- #
def s13(prs):
    s = new_slide(prs)
    header(s, "МОНИТОРИНГ И ПРОЗРАЧНОСТЬ", "Дашборд качества НСИ и журнал аудита")
    pic(s, "02_dashboard.png", X0, 1.46, 6.0, 3.75)
    pic(s, "08_audit.png", 6.73, 1.46, 6.0, 3.75)
    caption(s, X0, 5.27, 6.0, "Дашборд: 8 KPI и быстрые действия")
    caption(s, 6.73, 5.27, 6.0, "Журнал аудита: фильтры по действию и сущности, детали изменений")
    cards = [
        ("Дашборд", "Справочники · всего записей · утверждено · на проверке · критические замечания · кандидаты в дубликаты · открытые замечания · события за 24 часа."),
        ("Аудит", "append-only audit_log: действие, сущность, пользователь, IP, request_id, before/after в JSON. Пишется сервисным слоем при создании, изменении, утверждении, импорте и удалении."),
    ]
    for i, (t, d) in enumerate(cards):
        x = X0 + i * 6.13
        card(s, x, 5.62, 6.0, 1.25, fill=WHITE, line=BORDER)
        text_block(s, x + 0.22, 5.74, 5.6, 0.26, [P(t, size=11.5, color=NAVY, bold=True, space=0)])
        text_block(s, x + 0.22, 6.02, 5.6, 0.8, [P(d, size=10.3, color=TEXT, space=0, line=1.04)])

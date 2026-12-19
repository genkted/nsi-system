"""Слайды 1–7: титул, ценность, требования, архитектура, ER, доступ, процесс."""

from ppt_helpers import *  # noqa: F401,F403


# 1. Титул ------------------------------------------------------------------ #
def s01(prs):
    s = new_slide(prs, bg=NAVY)
    oval(s, 9.1, -1.9, 6.2, 6.2, fill=RGBColor.from_string("25405A"))
    oval(s, 11.15, 3.15, 4.1, 4.1, fill=RGBColor.from_string("2B5B8A"))
    oval(s, 9.95, 1.75, 0.5, 0.5, fill=RGBColor.from_string("2B6CB0"))
    rect(s, 10.55, 1.15, 0.16, 0.16, fill=ACCENT_L)

    text_block(s, 0.82, 1.22, 8.6, 0.3, [P("УЧЕБНЫЙ КОМАНДНЫЙ ПРОЕКТ · ТЗ TZ_2.DOCX", size=11, color=ACCENT_L, bold=True, space=0)])
    text_block(s, 0.8, 1.62, 8.7, 2.0, [P("Управление нормативно-справочной информацией металлургического предприятия", size=37, color=WHITE, bold=True, space=0, line=1.03)])
    rect(s, 0.84, 3.86, 1.3, 0.07, fill=RGBColor.from_string("4299E1"))
    text_block(s, 0.82, 4.08, 8.5, 0.9, [P("НСИ · Металлургия — справочники, качество данных, версионность, аудит и REST API для интеграции с ERP/MES", size=16, color=LIGHT_TEXT, space=0, line=1.18)])

    chips = ["Python 3.12", "Django 5 · DRF", "MySQL 8", "Celery + RabbitMQ", "Vue 3 · Element Plus", "Docker Compose"]
    x = 0.82
    for text in chips:
        shp = chip(s, x, 5.28, text, fill=RGBColor.from_string("24384F"), color=RGBColor.from_string("E2E8F0"),
                   size=10.5, h=0.36, line=RGBColor.from_string("3E5873"))
        x += shp.width / 914400 + 0.12

    rect(s, 0.82, 6.55, 8.3, 0.012, fill=RGBColor.from_string("3A4B60"))
    text_block(s, 0.82, 6.7, 8.4, 0.3, [RP([("github.com/genkted/nsi-system", {"bold": True, "color": WHITE}),
                                              ("   ·   Swagger UI: /api/docs/", {"color": LIGHT_TEXT})], size=11.5, space=0)])
    text_block(s, 9.6, 6.7, 2.9, 0.3, [P("2026", size=11.5, color=LIGHT_TEXT, align=PP_ALIGN.RIGHT, space=0)])


# 2. Проблема → решение → ценность ----------------------------------------- #
def s02(prs):
    s = new_slide(prs)
    header(s, "ЦЕННОСТНОЕ ПРЕДЛОЖЕНИЕ", "Проблема, решение и ценность продукта")
    gap = 0.25
    cw = (CW - 2 * gap) / 3
    cards = [
        ("ПРОБЛЕМА", RED, RED_L, "Разрозненные справочники", [
            "Материалы, оборудование и продукция ведутся в Excel и разных учётных системах",
            "Дубли и расхождения кодов, ручной перенос данных в ERP и MES",
            "Нет истории изменений, обоснования правок и разграничения прав",
        ]),
        ("РЕШЕНИЕ", BLUE, BLUE_L, "Единый контур НСИ", [
            "Веб-каталог справочников с настраиваемыми атрибутами и иерархией записей",
            "Maker-checker: изменение готовит один пользователь, утверждает другой",
            "Контроль качества, импорт/экспорт CSV и XLSX, REST API и аудит",
        ]),
        ("ЦЕННОСТЬ", GREEN, GREEN_L, "Управляемые данные", [
            "Одна точка правды: новый справочник создаётся без миграции БД",
            "Риск ошибки ниже: критические замечания блокируют утверждение",
            "Прозрачность: каждая версия и действие зафиксированы в журнале",
        ]),
    ]
    for i, (pill, col, col_l, title, bullets) in enumerate(cards):
        x = X0 + i * (cw + gap)
        card(s, x, 1.5, cw, 4.25, fill=WHITE, line=BORDER)
        rect(s, x, 1.5, cw, 0.07, fill=col, radius=None)
        chip(s, x + 0.3, 1.8, pill, fill=col_l, color=col, size=10.5, h=0.32, pad=0.16)
        text_block(s, x + 0.3, 2.28, cw - 0.6, 0.4, [P(title, size=18, color=NAVY, bold=True, space=0)])
        text_block(s, x + 0.3, 2.9, cw - 0.58, 2.7,
                   [P(b, size=12.5, color=TEXT, bullet=col, space=10, line=1.12, indent=0.22) for b in bullets])

    card(s, X0, 5.95, CW, 0.92, fill=WHITE, line=BORDER)
    text_block(s, X0 + 0.28, 6.08, 1.6, 0.26, [P("АЛЬТЕРНАТИВЫ", size=10, color=MUTED, bold=True, space=0)])
    text_block(s, X0 + 0.28, 6.34, CW - 0.56, 0.45, [RP([
        ("Excel / Google Sheets", {"bold": True, "color": NAVY}), (" — нет прав, версий и API   ·   ", {}),
        ("справочники внутри ERP", {"bold": True, "color": NAVY}), (" — долгие изменения и закрытый контур   ·   ", {}),
        ("готовые MDM-платформы", {"bold": True, "color": NAVY}), (" — дорого   →   выбран лёгкий модульный монолит на стеке из ТЗ", {}),
    ], size=11.5, color=TEXT, space=0)])


# 3. Требования ТЗ ---------------------------------------------------------- #
def s03(prs):
    s = new_slide(prs)
    header(s, "ТРЕБОВАНИЯ", "Что должна делать система")
    label(s, X0, 1.42, 6.2, "ФУНКЦИОНАЛЬНЫЕ БЛОКИ")
    feats = [
        ("Справочники и атрибуты", "иерархия, типы полей, обязательность, ссылки"),
        ("Записи", "динамические атрибуты, дерево, статусы, версии"),
        ("Согласование", "maker-checker, критические замечания"),
        ("Качество данных", "правила, прогоны, замечания, дубликаты"),
        ("Импорт и экспорт", "CSV/XLSX, dry-run, отчёты, маппинг колонок"),
        ("Интеграция", "REST API, токены, webhooks, идемпотентность"),
        ("Аудит", "append-only журнал: before/after, IP, request_id"),
        ("Доступ", "роли admin, steward, analyst, integrator"),
    ]
    y = 1.76
    for i, (t, d) in enumerate(feats):
        oval(s, X0, y + 0.03, 0.34, 0.34, fill=BLUE_L)
        text_block(s, X0, y + 0.055, 0.34, 0.26, [P(f"{i + 1:02d}", size=9.5, color=BLUE, bold=True, align=PP_ALIGN.CENTER, space=0)])
        text_block(s, X0 + 0.46, y + 0.035, 6.0, 0.32, [RP([
            (t, {"bold": True, "color": NAVY, "size": 13}), ("  —  " + d, {"color": MUTED, "size": 11.5}),
        ], size=12.5, space=0)])
        y += 0.5

    rx = 7.05
    label(s, rx, 1.42, 5.6, "НЕФУНКЦИОНАЛЬНЫЕ ТРЕБОВАНИЯ")
    nfr = [
        ("Стек", "Python 3.12, Django 5, DRF"),
        ("База данных", "MySQL 8 (SQLite — локально)"),
        ("Асинхронность", "Celery + RabbitMQ"),
        ("Интерфейс", "Vue 3, Pinia, Element Plus"),
        ("Инфраструктура", "Docker Compose, nginx"),
        ("Качество кода", "pytest, ruff, GitHub Actions"),
    ]
    gw, gh, gg = 2.72, 0.92, 0.14
    for i, (t, d) in enumerate(nfr):
        x = rx + (i % 2) * (gw + gg)
        yy = 1.76 + (i // 2) * (gh + gg)
        card(s, x, yy, gw, gh, fill=WHITE, line=BORDER)
        rect(s, x, yy + 0.18, 0.06, gh - 0.36, fill=BLUE, radius=None)
        text_block(s, x + 0.2, yy + 0.13, gw - 0.3, 0.24, [P(t, size=10, color=MUTED, bold=True, space=0)])
        text_block(s, x + 0.2, yy + 0.39, gw - 0.3, 0.44, [P(d, size=12, color=NAVY, bold=True, space=0, line=1.0)])

    rr = X0
    card(s, rx, 5.0, CW - (rx - X0), 1.12, fill=BLUE_L, line=None)
    text_block(s, rx + 0.25, 5.12, 5.4, 0.26, [P("ОГРАНИЧЕНИЯ И КОНТЕКСТ", size=10, color=BLUE, bold=True, space=0)])
    text_block(s, rx + 0.25, 5.4, CW - (rx - X0) - 0.5, 0.65, [P(
        "Учебный проект по ТЗ TZ_2.docx: сроки ограничены, поэтому выбран модульный монолит и один фронтенд; "
        "интеграция с реальными ERP/MES не разворачивалась — проверена на уровне API, webhooks и демо-данных.",
        size=11, color=TEXT, space=0, line=1.08)])

    card(s, rr, 6.28, CW, 0.5, fill=NAVY, line=None, radius=0.12)
    text_block(s, rr + 0.25, 6.4, CW - 0.5, 0.26, [RP([
        ("РЕЗУЛЬТАТ В ЦИФРАХ   ", {"bold": True, "color": ACCENT_L, "size": 10.5}),
        ("7 Django-приложений  ·  21 модель данных  ·  44 пути / 86 операций REST API  ·  8 экранов SPA  ·  9 автотестов", {"color": WHITE, "size": 11.5}),
    ], space=0)])


# 4. Архитектура ------------------------------------------------------------ #
def _service_box(s, x, y, w, h, title, sub, accent=BLUE, fill=WHITE):
    card(s, x, y, w, h, fill=fill, line=BORDER)
    rect(s, x, y, w, 0.06, fill=accent, radius=None)
    text_block(s, x + 0.12, y + 0.14, w - 0.24, 0.3, [P(title, size=13.5, color=NAVY, bold=True, space=0, align=PP_ALIGN.CENTER)])
    text_block(s, x + 0.1, y + 0.46, w - 0.2, h - 0.5, [P(sub, size=10, color=MUTED, space=0, align=PP_ALIGN.CENTER, line=1.02)])


def s04(prs):
    s = new_slide(prs)
    header(s, "АРХИТЕКТУРА", "Модульный монолит с асинхронным контуром")
    # ряд 1
    _service_box(s, 0.6, 1.55, 2.75, 1.05, "Vue 3 SPA", "Vite · Pinia · Element Plus\n8 экранов", accent=RGBColor.from_string("4299E1"))
    _service_box(s, 3.8, 1.55, 2.2, 1.05, "nginx", "статика SPA\nпрокси /api → backend", accent=MUTED)
    _service_box(s, 6.45, 1.55, 3.1, 1.05, "Django 5 + DRF", "REST API · TokenAuth · Swagger\n7 приложений, 21 модель", accent=BLUE)
    _service_box(s, 9.95, 1.55, 2.78, 1.05, "MySQL 8", "utf8mb4 · InnoDB\nиндексы и FULLTEXT", accent=TEAL)
    arrow(s, 3.38, 2.07, 3.77, 2.07)
    arrow(s, 6.03, 2.07, 6.42, 2.07)
    arrow(s, 9.58, 2.07, 9.92, 2.07)

    # ряд 2: брокер и воркеры
    _service_box(s, 6.45, 3.02, 3.1, 0.92, "RabbitMQ", "очередь задач Celery", accent=ORANGE)
    _service_box(s, 9.95, 3.02, 2.78, 0.92, "Celery worker + beat", "импорт/экспорт · проверки · дубликаты · критичность", accent=GREEN)
    arrow(s, 8.0, 2.63, 8.0, 2.99, color=ORANGE)
    text_block(s, 8.08, 2.66, 1.3, 0.24, [P("задачи", size=8.5, color=MUTED, bold=True, space=0)])
    arrow(s, 9.58, 3.48, 9.92, 3.48, color=ORANGE)

    # приложения
    label(s, 0.6, 4.12, 10.0, "DJANGO-ПРИЛОЖЕНИЯ · ГРАНИЦЫ МОДУЛЬНОГО МОНОЛИТА")
    apps = ["accounts", "directories", "quality", "imports", "integration", "audit", "common"]
    aw = (CW - 6 * 0.1) / 7
    for i, a in enumerate(apps):
        x = X0 + i * (aw + 0.1)
        fill = BLUE_L if a != "common" else GRAY_L
        col = BLUE if a != "common" else MUTED
        chip(s, x, 4.42, a, fill=fill, color=col, size=11, h=0.42, w=aw, line=None, radius=0.18, font=MONO)

    # пояснения
    card(s, 0.6, 5.12, 5.96, 1.62, fill=WHITE, line=BORDER)
    text_block(s, 0.82, 5.22, 5.5, 0.26, [P("СЛОИ", size=10, color=BLUE, bold=True, space=0)])
    text_block(s, 0.82, 5.5, 5.55, 1.2, [
        RP([("views / serializers", {"bold": True, "color": NAVY}), (" — валидация входа, права, пагинация", {})], size=10.5, space=3),
        RP([("services", {"bold": True, "color": NAVY}), (" — доменные инварианты, версии, проверки, импорт", {})], size=10.5, space=3),
        RP([("models / tasks", {"bold": True, "color": NAVY}), (" — БД и фоновые задачи; ", {}), ("audit", {"bold": True, "color": NAVY}), (" — before/after JSON", {})], size=10.5, space=3),
    ])
    x2 = 6.77
    card(s, x2, 5.12, CW - (x2 - X0), 1.62, fill=WHITE, line=BORDER)
    text_block(s, x2 + 0.22, 5.22, 5.3, 0.26, [P("ПРИНЦИПЫ", size=10, color=BLUE, bold=True, space=0)])
    text_block(s, x2 + 0.22, 5.5, CW - (x2 - X0) - 0.42, 1.2, [
        P("Сервисный слой не зависит от DRF — общий для API, Celery и management-команд", size=10.5, bullet="2B6CB0", space=3, indent=0.18),
        P("Гибридная модель данных: новый справочник не требует миграции", size=10.5, bullet="2B6CB0", space=3, indent=0.18),
        P("Docker Compose: db · rabbitmq · backend · worker · beat · frontend (nginx)", size=10.5, bullet="2B6CB0", space=3, indent=0.18),
    ])


# 5. ER-модель -------------------------------------------------------------- #
def _entity(s, x, y, w, title, fields, color):
    hh = 0.34
    bh = 0.2 * len(fields) + 0.12
    card(s, x, y, w, hh + bh, fill=WHITE, line=color, radius=0.04, lw=1.0)
    rect(s, x, y, w, hh, fill=color, radius=None)
    text_block(s, x + 0.1, y + 0.055, w - 0.2, 0.24, [P(title, size=10.5, color=WHITE, bold=True, space=0, font=MONO)])
    for i, f in enumerate(fields):
        text_block(s, x + 0.1, y + hh + 0.05 + i * 0.2, w - 0.16, 0.2, [P(f, size=9, color=TEXT, space=0, font=MONO, line=0.95)])
    return y + hh + bh


def s05(prs):
    s = new_slide(prs)
    header(s, "ДАННЫЕ", "Гибридная ER-модель: метаданные + JSON + проекция")
    c1, c2, c3 = 0.6, 3.55, 6.75
    w1, w2, w3 = 2.5, 2.65, 2.15
    _entity(s, c1, 1.5, w1, "directory", ["code, name", "is_hierarchical", "owner_id", "criticality_level", "deleted_at"], BLUE)
    _entity(s, c1, 2.93, w1, "directory_attribute", ["code, name", "data_type", "is_required, is_unique", "regex, range_min/max", "enum_values", "ref_directory_id"], BLUE)
    _entity(s, c1, 4.95, w1, "record_link", ["link_type", "record_id → record_id"], TEAL)
    _entity(s, c2, 1.5, w2, "record", ["uid UUID (публичный)", "code, name", "parent_id → record", "status: draft/review/…", "version (optimistic lock)", "data JSON", "path, depth", "valid_from / valid_to", "deleted_at"], BLUE_D)
    _entity(s, c2, 4.85, w2, "record_version", ["version", "snapshot JSON", "approved_by, approved_at"], GREEN)
    _entity(s, c3, 1.5, w3, "record_attribute_value", ["attribute_id", "record_id", "value_string", "value_number, value_date"], ORANGE)
    _entity(s, c3, 3.05, w3, "audit_log", ["action, entity_type/id", "actor_id, ip, request_id", "before JSON, after JSON", "created_at (append-only)"], PURPLE)

    arrow(s, c1 + w1, 2.05, c2 - 0.03, 2.05, color=NAVY)
    text_block(s, c1 + w1 + 0.02, 1.78, 0.5, 0.22, [P("1:N", size=8, color=MUTED, bold=True, align=PP_ALIGN.CENTER, space=0)])
    arrow(s, c2 + w2, 2.05, c3 - 0.03, 2.05, color=NAVY)
    text_block(s, c2 + w2 - 0.05, 1.72, 1.05, 0.22, [P("проекция JSON", size=8, color=MUTED, bold=True, align=PP_ALIGN.CENTER, space=0)])
    arrow(s, c2 + w2 / 2, 4.62, c2 + w2 / 2, 4.82, color=GREEN)

    # принципы
    px = 9.25
    pw = X0 + CW - px
    card(s, px, 1.5, pw, 5.07, fill=WHITE, line=BORDER)
    text_block(s, px + 0.24, 1.62, pw - 0.4, 0.26, [P("ПРИНЦИПЫ МОДЕЛИ", size=10.5, color=BLUE, bold=True, space=0)])
    principles = [
        "Типовые поля (code, name, parent) + данные в JSON",
        "record_attribute_value — материализованная проекция JSON для индексов, правил и поиска",
        "Новый справочник не требует миграции БД: достаточно схемы атрибутов",
        "Мягкое удаление: deleted_at; active_code — генерируемая колонка, уникальность кода среди активных",
        "Оптимистичная блокировка по version: конфликт → 409",
        "Внутренний BIGINT PK + публичный uid UUID",
        "record_version — неизменяемый снимок при утверждении",
    ]
    text_block(s, px + 0.24, 1.98, pw - 0.45, 4.4,
               [P(t, size=10.5, color=TEXT, bullet="2B6CB0", space=8, indent=0.18, line=1.06) for t in principles])
    caption(s, X0, 6.66, CW, "Код активной записи уникален в пределах справочника: UNIQUE (directory_id, active_code), где active_code = IF(deleted_at IS NULL, code, NULL)")


# 6. Роли и доступ ---------------------------------------------------------- #
def s06(prs):
    s = new_slide(prs)
    header(s, "ДОСТУП", "Роли, уровни доступа и maker-checker")
    label(s, X0, 1.42, 4.6, "РОЛИ")
    roles = [
        ("admin", "Администратор", "полный доступ ко всем справочникам, пользователям и настройкам интеграции", BLUE),
        ("steward", "Владелец справочника", "ведёт данные и схему своих справочников, утверждает чужие записи", GREEN),
        ("analyst", "Аналитик", "просматривает доступные справочники и записи, работает с отчётами о качестве", TEAL),
        ("integrator", "Интегратор", "отвечает за интеграционный контур и учёт использования записей внешними системами", ORANGE),
    ]
    y = 1.76
    for code, name, desc, col in roles:
        card(s, X0, y, 4.65, 1.08, fill=WHITE, line=BORDER)
        rect(s, X0, y, 0.07, 1.08, fill=col, radius=None)
        chip(s, X0 + 0.22, y + 0.14, code, fill=col, color=WHITE, size=9.5, h=0.26, font=MONO, pad=0.1)
        text_block(s, X0 + 1.28, y + 0.12, 3.2, 0.28, [P(name, size=12.5, color=NAVY, bold=True, space=0)])
        text_block(s, X0 + 0.22, y + 0.47, 4.25, 0.55, [P(desc, size=10, color=TEXT, space=0, line=1.02)])
        y += 1.2

    tx = 5.5
    tw = CW - (tx - X0)
    label(s, tx, 1.42, tw, "МАТРИЦА ПРАВ: УРОВЕНЬ НА КОНКРЕТНЫЙ СПРАВОЧНИК")
    rows = [
        ("Просмотр справочников, записей, версий, истории", 0),
        ("Создание и правка записей, submit, импорт", 1),
        ("Прогон проверки качества, поиск дубликатов", 1),
        ("Утверждение записей и архивирование", 2),
        ("Удаление справочника, управление справочником", 3),
        ("API-клиенты и webhooks (только администратор)", 3),
    ]
    heads = ["Действие", "read", "edit", "approve", "admin"]
    widths = [3.43, 1.8, 1.8, 1.8, 1.8]
    tbl = table(s, tx, 1.76, widths, [0.46] + [0.5] * len(rows))
    for j, htxt in enumerate(heads):
        cell(tbl.cell(0, j), htxt, size=10.5, bold=True, color=WHITE, fill=NAVY, align=PP_ALIGN.CENTER if j else PP_ALIGN.LEFT, font=MONO if j else SANS)
    for i, (act, req) in enumerate(rows, start=1):
        bg = WHITE if i % 2 else BG
        cell(tbl.cell(i, 0), act, size=10.5, color=TEXT, fill=bg)
        for j in range(4):
            ok = j >= req
            cell(tbl.cell(i, j + 1), "✓" if ok else "—", size=12 if ok else 11, bold=ok,
                 color=GREEN if ok else RGBColor.from_string("B8C2D0"), fill=bg, align=PP_ALIGN.CENTER)

    card(s, tx, 5.35, tw, 1.42, fill=WHITE, line=BORDER)
    text_block(s, tx + 0.22, 5.46, tw - 0.44, 0.26, [P("КАК ЭТО РАБОТАЕТ", size=10, color=BLUE, bold=True, space=0)])
    text_block(s, tx + 0.22, 5.74, tw - 0.44, 1.0, [
        P("Право выдаётся роли на конкретный справочник: directory_access(directory, role, level). Владелец справочника получает approve, администратор — admin.",
          size=10.5, color=TEXT, bullet="2B6CB0", space=3, indent=0.18),
        P("Maker-checker: автор записи не может её утвердить; исключение — администратор. Уровни складываются: read < edit < approve < admin.",
          size=10.5, color=TEXT, bullet="2B6CB0", space=3, indent=0.18),
    ])


# 7. Жизненный цикл записи ---------------------------------------------------- #
def s07(prs):
    s = new_slide(prs)
    header(s, "ПРОЦЕСС", "Жизненный цикл записи и контроль изменений")
    states = [
        ("draft", "Черновик", "можно править", RGBColor.from_string("E8F0FA"), BLUE_D, BLUE_L),
        ("review", "На проверке", "ждёт утверждения", ORANGE_L, ORANGE, ORANGE_L),
        ("approved", "Утверждён", "версия зафиксирована", GREEN_L, GREEN, GREEN_L),
        ("archived", "Архив", "мягкое удаление", GRAY_L, MUTED, GRAY_L),
    ]
    sw, gap = 2.3, 0.78
    y = 1.72
    for i, (code, title, sub, fill, col, _) in enumerate(states):
        x = 0.85 + i * (sw + gap)
        card(s, x, y, sw, 0.95, fill=fill, line=col, radius=0.1, lw=1.25)
        text_block(s, x + 0.16, y + 0.12, sw - 0.3, 0.3, [P(title, size=14.5, color=NAVY, bold=True, space=0)])
        text_block(s, x + 0.16, y + 0.45, sw - 0.3, 0.24, [RP([(code, {"font": MONO, "size": 9.5, "color": col, "bold": True}), ("  ·  " + sub, {"size": 9.5, "color": MUTED})], space=0)])
    labels = [("submit", "edit"), ("approve · maker-checker", "редакция"), ("archive", "")]
    for i, (lab, _) in enumerate(labels):
        x1 = 0.85 + i * (sw + gap) + sw
        arrow(s, x1 + 0.05, y + 0.47, x1 + gap - 0.08, y + 0.47, color=NAVY, width=1.75)
        text_block(s, x1 - 0.1, y - 0.25, gap + 0.2, 0.22, [P(lab, size=8.5, color=NAVY if i != 1 else GREEN, bold=True, align=PP_ALIGN.CENTER, space=0)])
    text_block(s, 0.85, 2.78, CW - 0.5, 0.3, [RP([
        ("Обратные переходы:  ", {"bold": True, "color": NAVY}),
        ("review → draft", {"font": MONO, "color": BLUE_D}), (" — правка до утверждения   ·   ", {}),
        ("approved → review", {"font": MONO, "color": BLUE_D}), (" — правка утверждённой записи   ·   ", {}),
        ("archived", {"font": MONO, "color": MUTED}), (" — только чтение и история", {}),
    ], size=10, color=TEXT, space=0)])

    label(s, X0, 3.2, 8.0, "ГАРАНТИИ И ИНВАРИАНТЫ")
    guards = [
        ("Неизменяемые версии", "Утверждение создаёт снимок RecordVersion и увеличивает version; история доступна в карточке записи.", BLUE),
        ("Maker-checker", "Автор записи не может её утвердить. Исключение — администратор (роль admin / superuser).", GREEN),
        ("Критические замечания", "Открытое замечание серьёзности critical блокирует утверждение до его устранения.", RED),
        ("Оптимистичная блокировка", "Изменение устаревшей версии отклоняется с 409 Conflict — параллельные правки не перетирают друг друга.", ORANGE),
        ("Мягкое удаление", "deleted_at скрывает запись, а генерируемая колонка active_code освобождает код для повторного использования.", TEAL),
        ("Полная прослеживаемость", "created_by / updated_by / approved_by, дата утверждения и запись каждого действия в audit_log.", PURPLE),
    ]
    gw = (CW - 2 * 0.24) / 3
    gh = 1.42
    for i, (t, d, col) in enumerate(guards):
        x = X0 + (i % 3) * (gw + 0.24)
        yy = 3.52 + (i // 3) * (gh + 0.2)
        card(s, x, yy, gw, gh, fill=WHITE, line=BORDER)
        rect(s, x, yy, 0.07, gh, fill=col, radius=None)
        text_block(s, x + 0.22, yy + 0.14, gw - 0.36, 0.28, [P(t, size=12.5, color=NAVY, bold=True, space=0)])
        text_block(s, x + 0.22, yy + 0.48, gw - 0.38, gh - 0.55, [P(d, size=10.5, color=TEXT, space=0, line=1.06)])

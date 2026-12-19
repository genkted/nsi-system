"""Слайды 14–19: надёжность, DevOps, дорожная карта, бэклог, процесс, итоги."""

from ppt_helpers import *  # noqa: F401,F403


# 14. Безопасность и целостность ------------------------------------------------ #
def s14(prs):
    s = new_slide(prs)
    header(s, "НАДЁЖНОСТЬ", "Как защищены данные и доменные инварианты")
    items = [
        ("01", "Аутентификация и роли", "Токен для SPA и API, сессии — для Django Admin. Четыре роли, права на уровне справочника: read < edit < approve < admin.", BLUE),
        ("02", "Maker-checker", "Автор записи не утверждает свою запись (кроме администратора). Открытые критические замечания блокируют approve.", GREEN),
        ("03", "Версионность и конкурентность", "RecordVersion — снимок на момент утверждения. Правка устаревшей версии отклоняется с 409 Conflict.", ORANGE),
        ("04", "Мягкое удаление", "deleted_at скрывает запись; active_code — генерируемая колонка, поэтому код уникален только среди активных записей.", TEAL),
        ("05", "Аудит", "Append-only журнал: действие, сущность, пользователь, IP, request_id и before/after в JSON.", PURPLE),
        ("06", "Валидация на границе", "DRF-сериализаторы проверяют вход, сервисный слой — доменные инварианты. CORS allowlist и ключи идемпотентности.", RED),
    ]
    gw = (CW - 2 * 0.235) / 3
    for i, (num, t, d, col) in enumerate(items):
        x = X0 + (i % 3) * (gw + 0.235)
        y = 1.5 + (i // 3) * 2.45
        card(s, x, y, gw, 2.25, fill=WHITE, line=BORDER)
        rect(s, x, y, gw, 0.06, fill=col, radius=None)
        text_block(s, x + 0.24, y + 0.2, 0.6, 0.34, [P(num, size=17, color=col, bold=True, space=0)])
        text_block(s, x + 0.24, y + 0.62, gw - 0.46, 0.3, [P(t, size=13, color=NAVY, bold=True, space=0)])
        text_block(s, x + 0.24, y + 1.0, gw - 0.48, 1.15, [P(d, size=11, color=TEXT, space=0, line=1.1)])
    card(s, X0, 6.42, CW, 0.5, fill=BLUE_L, line=None)
    text_block(s, X0 + 0.25, 6.53, CW - 0.5, 0.3, [RP([
        ("Сквозной принцип:  ", {"bold": True, "color": BLUE_D}),
        ("проверка на границе (сериализаторы) + доменные инварианты в сервисах — одни и те же для API, Celery-задач и management-команд.", {"color": NAVY}),
    ], size=11, space=0)])


# 15. Тесты, CI/CD, Docker ----------------------------------------------------- #
def s15(prs):
    s = new_slide(prs)
    header(s, "DEVOPS", "Тесты, CI/CD и запуск в Docker Compose")
    label(s, X0, 1.4, 5.9, "DOCKER COMPOSE · 6 СЕРВИСОВ")
    svcs = [
        ("db", "MySQL 8 · :3306", TEAL), ("rabbitmq", "брокер · :15672", ORANGE), ("backend", "gunicorn · :8000", BLUE),
        ("worker", "celery worker", GREEN), ("beat", "celery beat", GREEN), ("frontend", "nginx · :8080", RGBColor.from_string("4299E1")),
    ]
    sw, sh, sg = (5.9 - 2 * 0.12) / 3, 0.74, 0.12
    for i, (t, d, col) in enumerate(svcs):
        x = X0 + (i % 3) * (sw + sg)
        y = 1.72 + (i // 3) * (sh + sg)
        card(s, x, y, sw, sh, fill=WHITE, line=BORDER)
        rect(s, x, y, 0.06, sh, fill=col, radius=None)
        text_block(s, x + 0.18, y + 0.1, sw - 0.26, 0.26, [P(t, size=12, color=NAVY, bold=True, font=MONO, space=0)])
        text_block(s, x + 0.18, y + 0.39, sw - 0.26, 0.24, [P(d, size=9.5, color=MUTED, space=0)])

    card(s, X0, 3.43, 5.9, 1.18, fill=WHITE, line=BORDER)
    text_block(s, X0 + 0.22, 3.53, 5.4, 0.26, [P("ПРОВЕРКИ КАЧЕСТВА", size=10, color=BLUE, bold=True, space=0)])
    text_block(s, X0 + 0.22, 3.81, 5.5, 0.72, [
        P("ruff check (линтер) · manage.py check · makemigrations · pytest — 9 тестов", size=10.8, color=TEXT, bullet="2B6CB0", space=2, indent=0.18),
        P("npm run build: production-сборка Vue 3 SPA (Vite)", size=10.8, color=TEXT, bullet="2B6CB0", space=2, indent=0.18),
    ])

    card(s, X0, 4.75, 5.9, 1.18, fill=WHITE, line=BORDER)
    text_block(s, X0 + 0.22, 4.85, 5.4, 0.26, [P("СРЕДА ЗАПУСКА", size=10, color=BLUE, bold=True, space=0)])
    text_block(s, X0 + 0.22, 5.13, 5.5, 0.72, [
        P("Локально: SQLite + CELERY_TASK_ALWAYS_EAGER=1 — задачи Celery выполняются синхронно", size=10.5, color=TEXT, bullet="2B6CB0", space=2, indent=0.18),
        P("Docker: MySQL 8 + RabbitMQ + gunicorn + nginx; демо-данные создаются командой seed_demo при старте", size=10.5, color=TEXT, bullet="2B6CB0", space=2, indent=0.18),
    ])
    caption(s, X0, 6.06, 5.9, "Публичный репозиторий: github.com/genkted/nsi-system · ветка main")

    rx = 6.83
    rw = X0 + CW - rx
    label(s, rx, 1.4, rw, "GITHUB ACTIONS · CI/CD")
    card(s, rx, 1.72, rw, 2.15, fill=WHITE, line=BORDER)
    jobs = [
        ("backend", "pip install  →  ruff check  →  makemigrations  →  pytest", BLUE),
        ("frontend", "npm install  →  npm run build", RGBColor.from_string("4299E1")),
    ]
    jy = 1.86
    for name, flow, col in jobs:
        chip(s, rx + 0.22, jy, name, fill=col, color=WHITE, size=9.5, h=0.27, font=MONO, pad=0.1)
        text_block(s, rx + 0.22, jy + 0.33, rw - 0.44, 0.3, [P(flow, size=10.5, color=NAVY, bold=True, space=0)])
        jy += 0.7
    rect(s, rx + 0.22, 3.28, rw - 0.44, 0.012, fill=BORDER)
    text_block(s, rx + 0.22, 3.4, rw - 0.44, 0.3, [RP([
        ("✓ последний запуск CI — ", {"color": GREEN, "bold": True}), ("success", {"color": GREEN, "bold": True, "font": MONO}),
        ("   ·   push / pull_request в main", {"color": MUTED}),
    ], size=10.5, space=0)])

    label(s, rx, 4.05, rw, "ЧТО ПОКРЫВАЮТ 9 PYTEST-ТЕСТОВ")
    card(s, rx, 4.37, rw, 2.15, fill=WHITE, line=BORDER)
    covers = [
        "Проекция JSON → RecordAttributeValue и иерархический path",
        "Утверждение: снимок RecordVersion и version + 1",
        "Maker-checker: запрет самопроверки; дубль кода отклоняется",
        "Критическое замечание блокирует утверждение",
        "CSV-импорт, поиск дубликатов, API-сценарий, обязательный атрибут",
    ]
    text_block(s, rx + 0.22, 4.5, rw - 0.44, 1.95, [P(c, size=10.8, color=TEXT, bullet="2F855A", space=6, indent=0.18, line=1.05) for c in covers])


# 16. Дорожная карта ------------------------------------------------------------ #
def s16(prs):
    s = new_slide(prs)
    header(s, "ДОРОЖНАЯ КАРТА", "Шесть этапов — от требований до релиза")
    stages = [
        ("01", "Анализ и проектирование", ["ТЗ и роли", "Сценарии использования", "ER-модель и границы модулей"]),
        ("02", "Ядро НСИ", ["Справочники и атрибуты", "Записи и иерархия", "Версии и maker-checker"]),
        ("03", "Качество и импорт", ["Правила и прогоны", "Поиск дубликатов", "CSV/XLSX, dry-run, Celery"]),
        ("04", "API и аудит", ["86 операций REST API", "OpenAPI и Swagger", "Webhooks, идемпотентность, audit_log"]),
        ("05", "Интерфейс", ["8 экранов Vue 3 SPA", "Дашборд и качество", "Импорт и журнал аудита"]),
        ("06", "Стабилизация и релиз", ["9 тестов pytest, ruff", "CI на GitHub Actions", "Docker Compose, docs, GitHub"]),
    ]
    gap = 0.14
    cw = (CW - 5 * gap) / 6
    line_y = 1.72
    rect(s, X0 + cw / 2, line_y - 0.015, CW - cw, 0.03, fill=RGBColor.from_string("C9D5E3"))
    for i, (num, title, items) in enumerate(stages):
        x = X0 + i * (cw + gap)
        cx = x + cw / 2
        oval(s, cx - 0.19, line_y - 0.19, 0.38, 0.38, fill=BLUE)
        text_block(s, cx - 0.19, line_y - 0.125, 0.38, 0.25, [P(num, size=10.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER, space=0)])
        y = 2.06
        card(s, x, y, cw, 3.35, fill=WHITE, line=BORDER)
        chip(s, x + 0.16, y + 0.16, "готово", fill=GREEN_L, color=GREEN, size=8.5, h=0.24, pad=0.1)
        text_block(s, x + 0.16, y + 0.5, cw - 0.3, 0.62, [P(title, size=11.5, color=NAVY, bold=True, space=0, line=1.02)])
        text_block(s, x + 0.16, y + 1.2, cw - 0.3, 2.0, [P(it, size=9.8, color=TEXT, bullet="2B6CB0", space=6, indent=0.15, line=1.03) for it in items])
    card(s, X0, 5.66, CW, 1.12, fill=BLUE_L, line=None)
    text_block(s, X0 + 0.24, 5.78, CW - 0.48, 0.26, [P("СЛЕДУЮЩИЙ СПРИНТ", size=10, color=BLUE_D, bold=True, space=0)])
    text_block(s, X0 + 0.24, 6.06, CW - 0.48, 0.64, [P(
        "UI API-клиентов и webhooks  ·  импорт ОКПД2 / ОКВЭД и очередь исходящих событий  ·  E2E-сценарии Playwright и нагрузочные тесты импорта  ·  управление схемами атрибутов и профилями маппинга из интерфейса",
        size=11, color=NAVY, space=0, line=1.1)])


# 17. Бэклог: MoSCoW и RICE ------------------------------------------------------ #
def s17(prs):
    s = new_slide(prs)
    header(s, "БЭКЛОГ", "Приоритизация: MoSCoW и RICE")
    text_block(s, X0, 1.3, CW, 0.3, [P(
        "RICE = Reach × Impact × Confidence / Effort   ·   Impact 1–3, Confidence 0–1, Effort — условные баллы; оценки командные",
        size=10, color=MUTED, space=0)])
    rows = [
        (True, "Справочники, атрибуты, иерархия записей", "Must", 10, 3, "1,0", 8, "3,75"),
        (True, "Версионность и maker-checker", "Must", 9, 3, "1,0", 5, "5,40"),
        (True, "Качество данных и дубликаты", "Must", 8, 3, "0,9", 6, "3,60"),
        (True, "Импорт/экспорт CSV, XLSX, dry-run", "Must", 8, 2, "1,0", 5, "3,20"),
        (True, "REST API, аудит, роли", "Must", 10, 3, "1,0", 6, "5,00"),
        (False, "UI API-клиентов и webhooks", "Should", 6, 2, "0,8", 4, "2,40"),
        (False, "E2E Playwright и нагрузочные тесты", "Should", 6, 2, "0,9", 5, "2,16"),
        (False, "Импорт ОКПД2 / ОКВЭД", "Should", 7, 2, "0,8", 6, "1,87"),
        (False, "Управление схемами атрибутов из UI", "Could", 5, 2, "0,7", 4, "1,75"),
        (False, "Очередь исходящих webhooks (outbox)", "Could", 5, 2, "0,7", 5, "1,40"),
    ]
    widths = [0.34, 3.5, 0.95, 0.48, 0.48, 0.6, 0.48, 0.77]
    heights = [0.44] + [0.42] * len(rows)
    tbl = table(s, X0, 1.72, widths, heights)
    heads = ["", "Требование", "MoSCoW", "R", "I", "C", "E", "RICE"]
    for j, htxt in enumerate(heads):
        cell(tbl.cell(0, j), htxt, size=10, bold=True, color=WHITE, fill=NAVY, align=PP_ALIGN.LEFT if j == 1 else PP_ALIGN.CENTER)
    moscow_col = {"Must": BLUE, "Should": ORANGE, "Could": MUTED}
    for i, (done, name, m, r, imp, conf, eff, rice) in enumerate(rows, start=1):
        bg = WHITE if i % 2 else BG
        cell(tbl.cell(i, 0), "✓" if done else "○", size=11, bold=True, color=GREEN if done else BLUE, fill=bg, align=PP_ALIGN.CENTER)
        cell(tbl.cell(i, 1), name, size=10, color=NAVY if done else TEXT, bold=done, fill=bg)
        cell(tbl.cell(i, 2), m, size=10, bold=True, color=moscow_col[m], fill=bg, align=PP_ALIGN.CENTER)
        for j, val in enumerate([r, imp, conf, eff, rice], start=3):
            cell(tbl.cell(i, j), str(val), size=10, color=TEXT, fill=bg, align=PP_ALIGN.CENTER, bold=(j == 7))

    rx = 8.4
    rw = X0 + CW - rx
    card(s, rx, 1.72, rw, 2.3, fill=WHITE, line=BORDER)
    text_block(s, rx + 0.22, 1.84, rw - 0.44, 0.26, [P("ФОКУС СЛЕДУЮЩЕГО СПРИНТА", size=10, color=BLUE, bold=True, space=0)])
    focus = [("UI API-клиентов и webhooks", "2,40"), ("E2E Playwright и нагрузочные тесты", "2,16"), ("Импорт ОКПД2 / ОКВЭД", "1,87")]
    fy = 2.18
    for i, (name, score) in enumerate(focus):
        oval(s, rx + 0.22, fy + 0.02, 0.32, 0.32, fill=BLUE_L)
        text_block(s, rx + 0.22, fy + 0.055, 0.32, 0.24, [P(str(i + 1), size=10, color=BLUE, bold=True, align=PP_ALIGN.CENTER, space=0)])
        text_block(s, rx + 0.64, fy + 0.02, rw - 1.75, 0.5, [P(name, size=10.8, color=NAVY, bold=True, space=0, line=1.0)])
        chip(s, rx + rw - 0.98, fy + 0.03, score, fill=BLUE, color=WHITE, size=9.5, h=0.28, w=0.72, font=MONO)
        fy += 0.56

    card(s, rx, 4.18, rw, 2.26, fill=WHITE, line=BORDER)
    text_block(s, rx + 0.22, 4.3, rw - 0.44, 0.26, [P("M O S C O W", size=10, color=BLUE, bold=True, space=0)])
    legend = [
        ("Must", BLUE, "обязательно для релиза · 5 из 5 реализовано"),
        ("Should", ORANGE, "важно, следующий спринт · 3"),
        ("Could", MUTED, "можно позже · 2"),
        ("Won't", RED, "вне рамок: учётные функции ERP, мобильный клиент"),
    ]
    ly = 4.64
    for code, col, d in legend:
        chip(s, rx + 0.22, ly, code, fill=WHITE, color=col, size=9, h=0.26, w=0.72, line=col, radius=0.3, font=MONO)
        text_block(s, rx + 1.02, ly + 0.015, rw - 1.2, 0.36, [P(d, size=9.8, color=TEXT, space=0, line=1.0)])
        ly += 0.44


# 18. Процесс, DoD, KPI ---------------------------------------------------------- #
def s18(prs):
    s = new_slide(prs)
    header(s, "ПРОЦЕССНЫЙ ПОДХОД", "Как устроена работа: процесс, KPI и Definition of Done")

    def flow_box(x, w, title, col, fill, items):
        card(s, x, 1.46, w, 1.8, fill=fill, line=BORDER)
        rect(s, x, 1.46, w, 0.06, fill=col, radius=None)
        text_block(s, x + 0.18, 1.58, w - 0.3, 0.24, [P(title, size=9.5, color=col, bold=True, space=0)])
        text_block(s, x + 0.18, 1.86, w - 0.34, 1.35, [P(t, size=10, color=TEXT, bullet=col, space=3, indent=0.16, line=1.0) for t in items])

    flow_box(0.6, 2.9, "ВХОДЫ", BLUE, WHITE, ["Требования ТЗ и владельцев НСИ", "Файлы CSV / XLSX", "Обращения ERP / MES", "Результаты проверок качества"])
    flow_box(4.0, 4.95, "ДЕЙСТВИЯ", NAVY, WHITE, [
        "1  Анализ и декомпозиция задачи → 2  Модель данных",
        "3  Разработка и ревью → 4  Автотесты и CI",
        "5  Релиз, демо и мониторинг качества",
        "Роли: владелец процесса — steward, платформа — admin",
    ])
    flow_box(9.45, CW - (9.45 - X0), "ВЫХОДЫ", GREEN, GREEN_L, ["Справочники, версии и API", "Отчёты качества и аудита", "Релизы с зелёным CI", "Обновлённая документация"])
    arrow(s, 3.52, 2.36, 3.95, 2.36, color=NAVY, width=2)
    arrow(s, 8.97, 2.36, 9.4, 2.36, color=NAVY, width=2)

    cards = [
        ("Definition of Done", GREEN, "✓", [
            "Код в main, ревью пройдено",
            "ruff check и manage.py check — чисто",
            "pytest: 9 тестов зелёные",
            "Миграции консистентны (makemigrations)",
            "Frontend собирается: npm run build",
            "Документация обновлена: README, docs",
            "CI на GitHub Actions — success",
            "seed_demo и Swagger работают",
        ]),
        ("KPI процесса", BLUE, "•", [
            "Время согласования записи: submit → approve",
            "Доля утверждённых записей без критических замечаний",
            "Число дублей и открытых замечаний на справочник",
            "Время импорта и доля успешных строк",
            "Стабильность CI: доля зелёных сборок",
            "Доступность API и время ответа",
        ]),
        ("Владельцы и улучшение", ORANGE, "→", [
            "steward — владелец справочника: полнота и качество данных",
            "admin — платформа, роли, настройки интеграции",
            "integrator — подключение внешних систем и учёт использования",
            "Команда разработки — инструменты: тесты, CI, Docker",
            "Непрерывное улучшение: бэклог RICE, ретроспектива, обновление DoD",
        ]),
    ]
    gw = (CW - 2 * 0.24) / 3
    for i, (title, col, sym, items) in enumerate(cards):
        x = X0 + i * (gw + 0.24)
        card(s, x, 3.5, gw, 3.25, fill=WHITE, line=BORDER)
        rect(s, x, 3.5, gw, 0.06, fill=col, radius=None)
        text_block(s, x + 0.22, 3.66, gw - 0.4, 0.3, [P(title, size=13.5, color=NAVY, bold=True, space=0)])
        text_block(s, x + 0.22, 4.04, gw - 0.4, 2.6, [
            RP([(sym + "  ", {"color": col, "bold": True}), (it, {"color": TEXT})], size=10.6, space=6, line=1.05)
            for it in items
        ])


# 19. Итоги и развитие ------------------------------------------------------------ #
def s19(prs):
    s = new_slide(prs)
    header(s, "ИТОГИ", "Что сделано и куда развиваемся")
    label(s, X0, 1.4, 7.0, "РЕЗУЛЬТАТ")
    stats = [
        ("7", "Django-приложений в модульном монолите"),
        ("21", "модель данных: справочники, версии, качество, аудит"),
        ("86", "операций REST API на 44 путях, OpenAPI 3"),
        ("8", "экранов Vue 3 SPA с ролями и дашбордом"),
        ("9", "автотестов pytest: все зелёные"),
        ("6", "сервисов Docker Compose: db, mq, backend, worker, beat, frontend"),
    ]
    tw = (7.3 - 2 * 0.15) / 3
    for i, (val, lab) in enumerate(stats):
        x = X0 + (i % 3) * (tw + 0.15)
        y = 1.74 + (i // 3) * 1.5
        card(s, x, y, tw, 1.36, fill=WHITE, line=BORDER)
        text_block(s, x + 0.2, y + 0.1, tw - 0.3, 0.5, [P(val, size=28, color=BLUE, bold=True, space=0)])
        text_block(s, x + 0.2, y + 0.66, tw - 0.34, 0.66, [P(lab, size=9.5, color=TEXT, space=0, line=1.02)])

    card(s, X0, 4.82, 7.3, 1.62, fill=WHITE, line=BORDER)
    text_block(s, X0 + 0.22, 4.94, 6.8, 0.26, [P("РЕЛИЗ", size=10, color=GREEN, bold=True, space=0)])
    rel = [
        "CI на GitHub Actions — success, публичный репозиторий genkted/nsi-system",
        "Документация: README, docs/architecture.md, docs/er-model.md",
        "Демо-данные (seed_demo), Swagger UI и Django Admin",
        "Docker Compose для полного стека: MySQL 8 + RabbitMQ + nginx",
    ]
    text_block(s, X0 + 0.22, 5.22, 6.9, 1.15, [RP([("✓  ", {"color": GREEN, "bold": True}), (r, {"color": TEXT})], size=10.6, space=4, line=1.04) for r in rel])

    rx = 8.2
    rw = X0 + CW - rx
    label(s, rx, 1.4, rw, "ВЕКТОР РАЗВИТИЯ")
    nexts = [
        ("01", "Импорт ОКПД2 / ОКВЭД и очередь исходящих webhooks"),
        ("02", "UI для API-клиентов, webhooks и отчётов об использовании"),
        ("03", "E2E-сценарии Playwright и нагрузочные тесты импорта"),
        ("04", "Управление схемами атрибутов и профилями маппинга из UI"),
    ]
    for i, (num, text) in enumerate(nexts):
        y = 1.74 + i * 1.22
        card(s, rx, y, rw, 1.1, fill=WHITE, line=BORDER)
        oval(s, rx + 0.2, y + 0.34, 0.4, 0.4, fill=BLUE_L)
        text_block(s, rx + 0.2, y + 0.41, 0.4, 0.26, [P(num, size=10.5, color=BLUE, bold=True, align=PP_ALIGN.CENTER, space=0)])
        text_block(s, rx + 0.76, y + 0.18, rw - 0.94, 0.78, [P(text, size=11.3, color=NAVY, bold=True, space=0, line=1.06)], anchor=MSO_ANCHOR.MIDDLE)

    card(s, X0, 6.58, CW, 0.36, fill=NAVY, line=None, radius=0.25)
    text_block(s, X0 + 0.25, 6.63, 7.0, 0.26, [P("github.com/genkted/nsi-system  ·  Swagger: /api/docs/  ·  демо: admin / admin123", size=10.5, color=WHITE, bold=True, space=0)])
    text_block(s, X0 + CW - 3.6, 6.63, 3.35, 0.26, [P("Спасибо за внимание!", size=10.5, color=ACCENT_L, bold=True, space=0, align=PP_ALIGN.RIGHT)])

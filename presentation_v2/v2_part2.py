"""Слайды 5–8 второй версии презентации."""

from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from v2_helpers import *  # noqa: F401,F403


# 5. Модель данных ------------------------------------------------------------ #
def _entity(s, x, y, w, title, fields):
    hh = 0.36
    bh = 0.235 * len(fields) + 0.12
    rect(s, x, y, w, hh + bh, fill=WHITE, line=NAVY, lw=1.1)
    rect(s, x + 0.01, y + 0.01, w - 0.02, hh - 0.02, fill=PALE, line=None)
    rect(s, x + 0.01, y + hh, w - 0.02, 0.014, fill=NAVY)
    text_block(s, x + 0.12, y + 0.05, w - 0.24, 0.28,
               [P(title, size=12.5, color=NAVY, bold=True, space=0)])
    for i, f in enumerate(fields):
        text_block(s, x + 0.12, y + hh + 0.07 + i * 0.235, w - 0.2, 0.24,
                   [P(f, size=10.5, color=DARK, font=MONO, space=0, line=1.0)])


def s05(prs):
    s = new_slide(prs)
    header(s, "Модель данных: типовые поля, JSON и проекция атрибутов")
    c1, c2, c3 = 0.6, 4.92, 9.22
    w = 3.5
    _entity(s, c1, 1.4, w, "Directory", ["code, name", "is_hierarchical", "owner_id", "criticality_level", "deleted_at"])
    _entity(s, c1, 3.35, w, "DirectoryAttribute",
            ["code, name, data_type", "is_required, is_unique", "regex, range_min/max", "enum_values", "ref_directory_id"])
    _entity(s, c2, 1.4, w, "Record", ["uid, code, name", "parent_id → Record", "status, version", "data JSON, path, depth", "deleted_at"])
    _entity(s, c2, 3.35, w, "RecordVersion", ["version, snapshot JSON", "approved_by, approved_at"])
    _entity(s, c3, 1.4, w, "RecordAttributeValue", ["attribute_id, record_id", "value_string, value_number", "value_date, value_bool"])
    _entity(s, c3, 3.35, w, "AuditLog", ["action, entity_type/id", "actor_id, ip, request_id", "before JSON, after JSON", "created_at"])

    # связи
    text_block(s, c1 + w + 0.06, 1.82, 0.7, 0.24, [P("1:N", size=10, color=GRAY, bold=True, align=PP_ALIGN.CENTER, space=0)])
    arrow(s, c1 + w + 0.04, 2.15, c2 - 0.04, 2.15)
    text_block(s, c2 + w + 0.04, 1.82, 0.82, 0.24, [P("JSON", size=10, color=GRAY, bold=True, align=PP_ALIGN.CENTER, space=0)])
    arrow(s, c2 + w + 0.04, 2.15, c3 - 0.04, 2.15)
    arrow(s, c1 + 1.45, 3.06, c1 + 1.45, 3.33)
    text_block(s, c1 + 1.55, 3.04, 0.5, 0.22, [P("1:N", size=9.5, color=GRAY, bold=True, space=0)])
    arrow(s, c2 + 1.5, 3.06, c2 + 1.5, 3.33)
    text_block(s, c2 + 1.6, 3.04, 1.0, 0.22, [P("снимок", size=9.5, color=GRAY, bold=True, space=0)])

    # пояснения
    notes = [
        [("Хранение. ", {"bold": True, "color": NAVY}),
         ("Типовые поля и JSON data в Record; значения атрибутов продублированы в RecordAttributeValue "
          "для индексов, правил и поиска.", {})],
        [("Версии и удаление. ", {"bold": True, "color": NAVY}),
         ("При утверждении сохраняется снимок RecordVersion; deleted_at скрывает запись, "
          "active_code освобождает код для повторного использования.", {})],
        [("Служебные таблицы. ", {"bold": True, "color": NAVY}),
         ("RecordLink связывает записи, RecordUsage учитывает обращения внешних систем, "
          "AuditLog хранит изменения (before/after JSON).", {})],
    ]
    bw = (CW - 2 * 0.29) / 3
    for i, runs in enumerate(notes):
        x = X0 + i * (bw + 0.29)
        text_block(s, x, 5.32, bw, 1.25, [RP(runs, size=12.8, space=0, line=1.06)])

    caption(s, X0, 6.62, CW, "Уникальность активного кода: UNIQUE (directory_id, active_code), "
                              "где active_code = NULL для удалённых записей.", size=10.5)


# 6. Роли и доступ ------------------------------------------------------------ #
def s06(prs):
    s = new_slide(prs)
    header(s, "Роли и права доступа")
    lw = 6.35
    widths = [1.55, lw - 1.55]
    roles = [
        ("admin", "Полный доступ: все справочники, пользователи, настройки интеграции"),
        ("steward", "Ведёт справочник и данные, утверждает записи"),
        ("analyst", "Просматривает справочники и отчёты о качестве"),
        ("integrator", "Отвечает за подключение внешних систем и учёт использования записей"),
    ]
    tbl = table(s, X0, 1.42, widths, [0.42] + [0.62] * 4)
    cell(tbl.cell(0, 0), "Роль", size=13, bold=True, color=WHITE, fill=NAVY)
    cell(tbl.cell(0, 1), "Назначение", size=13, bold=True, color=WHITE, fill=NAVY)
    for i, (role, desc) in enumerate(roles, start=1):
        cell(tbl.cell(i, 0), role, size=13, bold=True, color=BLUE, fill=LIGHT, font=MONO)
        cell(tbl.cell(i, 1), desc, size=13, color=DARK, fill=WHITE)

    rx = 7.35
    rw = XR - rx
    heading(s, rx, 1.42, rw, "Уровни доступа к справочнику")
    levels = [
        ("read", "просмотр справочника, записей, истории и версий"),
        ("edit", "создание и правка записей, отправка на проверку, импорт"),
        ("approve", "утверждение и архивирование записей"),
        ("admin", "управление справочником и его удаление"),
    ]
    y = 1.9
    for code, desc in levels:
        text_block(s, rx, y, 1.05, 0.3, [P(code, size=14, color=BLUE, bold=True, font=MONO, space=0)])
        text_block(s, rx + 1.12, y + 0.01, rw - 1.12, 0.5, [P(desc, size=13.5, color=DARK, space=0, line=1.02)])
        y += 0.63
    text_block(s, rx, y + 0.03, rw, 0.3, [P("Права складываются: read → edit → approve → admin.",
                                             size=12, color=GRAY, space=0)])

    rect(s, X0, 4.78, CW, 1.72, fill=PALE)
    rect(s, X0, 4.78, 0.09, 1.72, fill=BLUE)
    heading(s, 0.95, 4.92, 8.0, "Как выдаются права", color=NAVY, size=14.5)
    body = [
        "Право задаётся роли на конкретный справочник (directory_access). Владелец справочника получает уровень approve, администратор — admin.",
        "Maker-checker: автор изменения не может утвердить свою запись; исключение — администратор. Открытые критические замечания также блокируют утверждение.",
    ]
    text_block(s, 0.95, 5.32, CW - 0.6, 1.1, [P(t, size=14.5, bullet="2E75B6", space=8, line=1.05) for t in body])


# 7. Жизненный цикл записи ---------------------------------------------------- #
def s07(prs):
    s = new_slide(prs)
    header(s, "Жизненный цикл записи")
    bw, gap = (CW - 3 * 0.98) / 4, 0.98
    states = [
        ("Черновик", "draft · можно править", PALE, BLUE),
        ("На проверке", "review · ждёт утверждения", GOLD_L, GOLD),
        ("Утверждена", "approved · версия сохранена", GREEN_L, GREEN),
        ("Архив", "archived · только чтение", ARCH_L, MID),
    ]
    y = 1.5
    labels = ["submit", "approve", "archive"]
    for i, (title, sub, fill, line) in enumerate(states):
        x = X0 + i * (bw + gap)
        rect(s, x, y, bw, 1.05, fill=fill, line=line, lw=1.5)
        text_block(s, x + 0.1, y + 0.15, bw - 0.2, 0.32,
                   [P(title, size=15.5, color=NAVY, bold=True, align=PP_ALIGN.CENTER, space=0)])
        text_block(s, x + 0.08, y + 0.57, bw - 0.16, 0.28,
                   [P(sub, size=11, color=GRAY, align=PP_ALIGN.CENTER, space=0)])
        if i < 3:
            ax1 = x + bw + 0.08
            arrow(s, ax1, y + 0.52, ax1 + gap - 0.16, y + 0.52, color=NAVY, width=1.75)
            text_block(s, x + bw, y + 0.66, gap, 0.24,
                       [P(labels[i], size=10.5, color=BLUE, bold=True, font=MONO, align=PP_ALIGN.CENTER, space=0)])

    heading(s, X0, 3.1, 5.8, "Переходы")
    left = [
        "Новая запись создаётся в статусе «Черновик»; автор может её править и отправить на проверку.",
        "Утверждённую запись можно исправить — она снова попадёт на проверку, а прежняя версия останется в истории.",
        "Архивная запись доступна только для чтения.",
    ]
    text_block(s, X0, 3.52, 5.8, 2.9, [P(t, size=14.5, bullet="2E75B6", space=10, line=1.07) for t in left])

    rx = 6.83
    rw = XR - rx
    heading(s, rx, 3.1, rw, "Гарантии при утверждении")
    right = [
        "Утверждение сохраняет снимок версии (RecordVersion) и увеличивает номер version.",
        "Автор записи не может её утвердить — нужен другой пользователь с правом approve (maker-checker).",
        "Открытое критическое замечание блокирует утверждение.",
        "Сохранение по устаревшей версии отклоняется с ошибкой 409 Conflict.",
    ]
    text_block(s, rx, 3.52, rw, 2.9, [P(t, size=14.5, bullet="2E75B6", space=10, line=1.07) for t in right])


# 8. Справочники и список записей --------------------------------------------- #
def s08(prs):
    s = new_slide(prs)
    header(s, "Интерфейс: справочники и список записей")
    sw = 5.95
    pic(s, "03_directories.png", X0, 1.33, w=sw)
    pic(s, "04_records.png", 6.783, 1.33, w=sw)
    caption(s, X0, 5.16, sw, "Каталог справочников: код, иерархия, владелец, критичность, число записей.")
    caption(s, 6.783, 5.16, sw, "Список записей справочника «Материалы»: поиск, фильтр по статусу, версии и действия.")
    notes = [
        "В демо-базе три справочника («Материалы», «Продукция», «Оборудование») и девять записей: восемь утверждённых и одна в статусе «Черновик».",
        "Состав атрибутов задаётся схемой справочника: строки, целые и дробные числа, даты, логические значения, перечисления и ссылки на другие справочники.",
    ]
    text_block(s, X0, 5.68, CW, 1.25, [P(t, size=14, bullet="2E75B6", space=7, line=1.06) for t in notes])

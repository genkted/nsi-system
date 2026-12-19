# Архитектура

## Общая схема

```
Vue 3 SPA (Element Plus)
        │  REST /api/, token auth
        ▼
Django 5 + DRF ──────────► MySQL 8
  apps: accounts, directories, quality, imports, integration, audit
        │
        ▼
Celery worker + beat ◄──── RabbitMQ
  импорт/экспорт, массовая валидация, поиск дубликатов, пересчёт критичности
```

Выбран **модульный монолит**: доменные границы проходят по Django-приложениям,
сервисный слой (`services.py`) не зависит от DRF и может быть переиспользован
в Celery-задачах и management-командах.

## Слои

| Слой | Где | Ответственность |
|---|---|---|
| API | `views.py`, `serializers.py` | валидация входа, права, пагинация |
| Домен | `services.py`, `models.py` | инварианты, версионность, проверки |
| Инфраструктура | `tasks.py`, `integration/`, `imports/` | брокер, файлы, внешние системы |
| Аудит | `audit/services.py` | запись действий, before/after |

Правило: `views` не пишут в БД напрямую, а вызывают сервисы. Сервисы не
импортируют DRF-исключения, кроме `ValidationError` для удобства API.

## Модель доступа

- Роли глобальные: `admin`, `steward`, `analyst`, `integrator`.
- Доступ к конкретному справочнику — `directory_access(directory, role, level)`.
- Уровни: `read < edit < approve < admin`.
- `admin`/superuser имеет полный доступ ко всему.
- Maker-checker: автор записи не может её утвердить (кроме администратора).

## Жизненный цикл записи

```
draft ──submit──► review ──approve──► approved ──archive──► archived
  ▲                  │                    │
  └───edit───────────┘◄──────edit─────────┘
```

- `Record` хранит актуальное состояние и `version`.
- `RecordVersion` — неизменяемый снимок каждого утверждения.
- Утверждение блокируется при наличии открытых `critical`-замечаний.
- Изменение утверждённой записи возвращает её в `review`.

## Фоновые задачи

| Задача | Триггер |
|---|---|
| `imports.process_import_job` | создание ImportJob |
| `imports.process_export_job` | создание ExportJob |
| `quality.validate_directory` | расписание |
| `quality.find_duplicates` | после импорта или вручную |
| `directories.tasks.recalculate_criticality` | еженедельно |

В локальной разработке `CELERY_TASK_ALWAYS_EAGER=1` выполняет задачи синхронно.

## Аудит

`audit_log` — append-only. Запись выполняется сервисным слоем при создании,
изменении, утверждении, импорте и удалении. Хранятся `before`/`after` в JSON,
пользователь, IP, `request_id`.

## Расширение

- Новый справочник не требует миграции: создаются `directory` и
  `directory_attribute`, значения попадают в `record.data` и проецируются в
  `record_attribute_value`.
- Вынос интеграционного слоя в отдельный сервис возможен без изменения домена:
  `integration` уже изолирован.

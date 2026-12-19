# ER-модель и схема БД

## Принципы

1. Справочник — метаданные, запись — данные. Новый справочник не требует таблицы.
2. Гибрид: типовые поля (`code`, `name`, `parent`) + `data JSON`.
3. `record_attribute_value` — проекция JSON для индексов, правил и поиска.
4. `record_version` — снимки утверждённых версий, `audit_log` — все действия.
5. Мягкое удаление (`deleted_at`), уникальность только среди активных записей.
6. Оптимистичная блокировка по `version` (409 Conflict).
7. Внутренний `BIGINT` PK + публичный `uid UUID`.

## Сущности

### Справочники

- `directory` — код, название, иерархичность, владелец, критичность.
- `directory_attribute` — метаданные атрибута: тип, обязательность,
  уникальность, regex, диапазон, enum, ссылка на другой справочник.
- `record` — запись: `code`, `name`, `parent`, `status`, `version`, `data`,
  `path`, `depth`, периоды действия, soft delete.
- `record_version` — снимок утверждённой версии.
- `record_link` — связи (`composition`, `analog`, `equipment_material`).
- `record_attribute_value` — материализованные значения для индексов.

Активность кода обеспечивается генерируемой колонкой:

```sql
active_code VARCHAR(64)
  GENERATED ALWAYS AS (IF(deleted_at IS NULL, code, NULL)) STORED,
UNIQUE KEY (directory_id, active_code)
```

### Качество

- `quality_rule` — тип (`required`, `format`, `range`, `unique`, `reference`,
  `cross_field`), конфиг JSON, серьёзность.
- `validation_run` — прогон проверки.
- `validation_issue` — замечание, статус `open/resolved/ignored`.
- `duplicate_candidate` — пара записей, score, решение.

### Импорт и интеграция

- `mapping_profile` — маппинг колонок Excel/CSV на атрибуты.
- `import_job`, `export_job` — задачи и отчёты.
- `api_client`, `webhook`, `idempotency_record` — интеграция.
- `record_usage` — использование записи во внешних системах (критичность).

### Аудит и доступ

- `audit_log` — append-only журнал.
- `role`, `user.roles`, `directory_access`.

## Индексы

| Таблица | Индексы |
|---|---|
| `record` | `(directory_id, active_code)` unique, `(directory_id, status)`, `parent_id`, `path(255)`, `(directory_id, name_normalized)`, FULLTEXT(`name`,`code`) |
| `record_version` | `(record_id, version)` unique |
| `record_attribute_value` | `(record_id, attribute_id)` unique, `(attribute_id, value_string)`, `(attribute_id, value_num)` |
| `audit_log` | `(entity_type, entity_id, created_at)`, `(actor_id, created_at)` |
| `validation_issue` | `(run_id, severity)`, `(record_id, status)` |
| `duplicate_candidate` | `(record_a_id, record_b_id)` unique, `(directory_id, status, score)` |

## Оценка критичности

`score = w1·ln(1 + Σ ref_count) + w2·regulatory + w3·downstream_systems`

Порог переводится в уровень `low/medium/high/critical`; результат хранится в
`directory.criticality_level` и пересчитывается Celery.

## Миграции

Порядок: `accounts` → `directories` → `quality` → `imports` → `integration` →
`audit`. Data-миграции создают роли, системные справочники (`units`, `countries`,
`okpd2`, `okved2`, `gost`) и базовые атрибуты.

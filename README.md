# ИС управления НСИ металлургического предприятия

Учебный командный проект по ТЗ `TZ_2.docx`: централизованное управление
нормативно-справочной информацией (НСИ), контроль качества данных, версионность,
аудит и REST API для интеграции с ERP/MES.

## Стек

| Слой | Технологии |
|---|---|
| Backend | Python 3.12, Django 5, Django REST Framework |
| БД | MySQL 8 (SQLite для локального запуска) |
| Асинхронность | Celery + RabbitMQ |
| Frontend | Vue 3, Vite, Pinia, Element Plus |
| Инфраструктура | Docker Compose, nginx, GitHub Actions |

## Быстрый старт (Docker)

```bash
cp .env.example .env
docker compose up --build
```

- UI: http://localhost:8080
- API: http://localhost:8000/api/
- Swagger: http://localhost:8000/api/docs/
- Admin: http://localhost:8000/admin/
- RabbitMQ: http://localhost:15672 (guest/guest)

Демо-пользователи создаются командой `seed_demo` при старте:

| Логин | Пароль | Роль |
|---|---|---|
| `admin` | `admin123` | администратор |
| `steward` | `steward123` | владелец справочников |
| `analyst` | `analyst123` | аналитик (чтение) |

## Локальный запуск без Docker

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt

set DB_ENGINE=sqlite            # PowerShell: $env:DB_ENGINE="sqlite"
set CELERY_TASK_ALWAYS_EAGER=1
python manage.py makemigrations
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Фронтенд:

```bash
cd frontend
npm install
npm run dev      # http://localhost:5173, прокси /api -> :8000
```

## Структура репозитория

```
backend/
  config/                 настройки, urls, celery
  apps/
    accounts/             пользователи, роли
    directories/          справочники, атрибуты, записи, версии, связи
    quality/              правила качества, проверки, дубликаты
    imports/              импорт/экспорт, профили маппинга, Celery-задачи
    integration/          API-клиенты, webhooks, идемпотентность, usage
    audit/                неизменяемый журнал действий
    common/               базовые модели, пагинация, permissions
  tests/                  pytest
frontend/
  src/views/              экраны (справочники, записи, качество, аудит)
docs/
  architecture.md         архитектура и границы модулей
  er-model.md             ER-модель и схема БД
```

## Экраны

| Маршрут | Назначение |
|---|---|
| `/login` | вход по токену |
| `/dashboard` | сводка качества НСИ |
| `/directories` | список справочников, создание и удаление |
| `/directories/:id/records` | записи справочника, фильтры, динамические атрибуты, submit/approve |
| `/records/:id` | карточка записи, атрибуты, служебные поля, история версий |
| `/quality` | правила, прогон проверки, замечания, дубликаты |
| `/imports` | загрузка CSV/XLSX, dry-run, задачи импорта и экспорта |
| `/audit` | журнал аудита с фильтрами и деталями изменений |

## API (кратко)

| Метод | Путь | Назначение |
|---|---|---|
| POST | `/api/auth/login/` | токен + профиль |
| GET | `/api/auth/me/` | текущий пользователь |
| GET/POST | `/api/directories/` | справочники |
| GET/POST | `/api/attributes/` | атрибуты справочника |
| GET/POST | `/api/records/` | записи (`?directory=`) |
| POST | `/api/records/{id}/approve/` | утверждение версии |
| GET | `/api/records/{id}/history/` | история версий |
| GET/POST | `/api/quality/rules/` | правила качества |
| POST | `/api/quality/runs/` | запуск проверки |
| GET | `/api/quality/issues/` | замечания |
| GET | `/api/quality/duplicates/` | кандидаты в дубликаты |
| GET/POST | `/api/import-jobs/` | импорт (Excel/CSV) |
| GET | `/api/audit/` | журнал аудита |
| GET | `/api/stats/` | сводка для дашборда |

## Документация

- `docs/architecture.md` — слои, модули, права, фоновые задачи.
- `docs/er-model.md` — таблицы, поля, индексы, ограничения.
- `docs/sample_import_materials.csv` — пример файла импорта.

## Проверка

```bash
cd backend
python manage.py check
ruff check .
pytest
```

```bash
cd frontend
npm run build
```

## Дальнейшие шаги

1. Импорт ОКПД2/ОКВЭД, интеграционные webhooks и очередь исходящих событий.
2. UI для API-клиентов, webhooks и отчётов об использовании записей.
3. E2E-сценарии (Playwright) и нагрузочные проверки импорта.
4. Управление схемами атрибутов и профилями маппинга из интерфейса.

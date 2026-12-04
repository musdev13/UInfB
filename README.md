# UInfB API

Учебный REST API на Django REST Framework для управления кафедрами, преподавателями, студентами, курсами и записями на курсы. PostgreSQL запускается через Docker Compose.

## Технологии

- Python 3.14
- Django 6.1
- Django REST Framework
- PostgreSQL 16
- OpenAPI / Swagger UI через `drf-spectacular`

## Настройка и запуск

Создай виртуальное окружение и установи зависимости:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Создай локальный файл окружения из шаблона:

```bash
cp example.env .env
```

Замени значения-заглушки в `.env`. Для `DJANGO_SECRET_KEY` сгенерируй новый ключ:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Вставь его в `.env` вместе с паролем PostgreSQL. Файл `.env` игнорируется Git — не добавляй его в коммиты.

Запусти PostgreSQL и примени миграции:

```bash
docker compose up -d db
python manage.py migrate
```

Создай учётную запись администратора и запусти сервер:

```bash
python manage.py createsuperuser
python manage.py runserver
```

Django запускается локально, поэтому `DB_HOST` в `.env` должен быть `localhost`. Compose публикует порт, заданный в `DB_PORT`.

## Административная панель и документация

- Django Admin: <http://127.0.0.1:8000/admin/>
- Swagger UI: <http://127.0.0.1:8000/api/docs/>
- OpenAPI schema: <http://127.0.0.1:8000/api/schema/>

## API

Корень API `/api/` возвращает ссылки на ресурсы и документацию. Все API-маршруты начинаются с `/api/`. Для списков используется пагинация по 10 объектов: ответ содержит `count`, `next`, `previous` и `results`. Следующую страницу можно запросить параметром `?page=2`.

| Ресурс | Список и создание | Объект |
| --- | --- | --- |
| Кафедры | `/api/departments/` | `/api/departments/{id}/` |
| Преподаватели | `/api/teachers/` | `/api/teachers/{id}/` |
| Студенты | `/api/students/` | `/api/students/{id}/` |
| Курсы | `/api/courses/` | `/api/courses/{id}/` |
| Записи на курсы | `/api/enrollments/` | `/api/enrollments/{id}/` |

Для кафедр, преподавателей, студентов и курсов доступны `GET`, `POST`, `PUT`, `PATCH` и `DELETE`. Для записей на курсы доступны `GET`, `POST`, `PATCH` и `DELETE`.

### Связанные объекты

- `GET /api/departments/{id}/teachers/` — преподаватели кафедры.
- `GET /api/teachers/{id}/courses/` — курсы преподавателя.
- `GET /api/students/{id}/courses/` — курсы студента с датой записи, оценкой и статусом.
- `GET /api/courses/{id}/students/` — студенты курса с данными записи.

Связи при создании передаются идентификаторами:

- преподаватель: `department_id`;
- курс: `teacher_id`, `department_id`;
- запись: `student_id`, `course_id`.

Курсы можно фильтровать по кафедре и искать по названию:

```text
GET /api/courses/?department=1
GET /api/courses/?search=Python
```

### Правила записей на курсы

- Повторная запись одного студента на тот же курс запрещена ограничением уникальности в БД.
- Допустимые статусы: `in_progress`, `completed`, `failed`.
- Оценка — число от `0` до `100` с точностью до двух знаков.
- Для статуса `in_progress` оценка должна быть пустой.
- Несуществующие идентификаторы связанных объектов и некорректные данные отклоняются API.
- Кафедру, преподавателя, студента или курс, на которые ссылаются другие записи, удалить нельзя; API возвращает `409 Conflict`.

Ошибки API возвращаются в едином формате:

```json
{
  "error": {
    "code": "validation_error",
    "details": {
      "email": ["Enter a valid email address."]
    }
  }
}
```

## Проверки

Запусти API-тесты и системную проверку Django:

```bash
python manage.py test university
python manage.py check
```

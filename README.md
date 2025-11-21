# Blog API

REST API для простого блога на Django + DRF + PostgreSQL

## Возможности
- Регистрация с подтверждением email
- JWT-аутентификация
- CRUD для постов и комментариев
- Категории (теги) для постов
- Поиск и фильтрация
- Кэширование популярных постов (Redis)
- Логирование действий пользователей
- Swagger/OpenAPI и ReDoc документация

## Как запустить

1. **Клонируйте репозиторий и перейдите в папку проекта:**
   ```sh
   git clone <repo_url>
   cd blog_api
   ```
2. **Создайте и активируйте виртуальное окружение:**
   ```sh
   python3 -m venv .venv
   source .venv/bin/activate
   ```
3. **Установите зависимости:**
   ```sh
   pip install -r requirements.txt
   ```
4. **Установите и запустите PostgreSQL и Redis:**
   - PostgreSQL: `brew install postgresql` и `brew services start postgresql`
   - Redis: `brew install redis` и `brew services start redis`
   - Создайте БД и пользователя (смотреть  настройки в settings.py)
5. **Примените миграции:**
   ```sh
   python manage.py makemigrations
   python manage.py migrate
   ```
6. **Создайте суперпользователя:**
   ```sh
   python manage.py createsuperuser
   ```
7. **Запустите сервер:**
   ```sh
   python manage.py runserver
   ```
8. **Документация:**
   - Swagger: http://127.0.0.1:8000/swagger/
   - ReDoc: http://127.0.0.1:8000/redoc/

## Примеры API
- Регистрация: `POST /api/v1/register/`
- Активация: `GET /api/v1/activate/<uid>/<token>/`
- Получение токена: `POST /api/v1/token/`
- CRUD постов: `GET/POST/PUT/DELETE /api/v1/posts/`
- Комментарии: `GET/POST /api/v1/posts/{id}/comments/`
- Категории: `GET/POST /api/v1/categories/`
- Популярные посты: `GET /api/v1/posts/popular/`

## Swagger/OpenAPI
Документация генерируется автоматически с помощью drf-yasg и доступна по /swagger/ и /redoc/.

**Для тестирования email используется консольный backend (письма выводятся в консоль).**

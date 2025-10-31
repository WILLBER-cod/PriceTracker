PriceTracker - Система мониторинга цен

Система для отслеживания цен на товары в интернет-магазинах с использованием Django, FastAPI, Celery и PostgreSQL.
🚀 Функциональность

    Отслеживание цен: Автоматический парсинг цен с интернет-магазинов

    История изменений: Хранение истории изменения цен

    Уведомления: Email-уведомления при снижении цены ниже заданного порога

    REST API: Полноценное API для управления товарами и историей цен

    Админ-панель: Удобное управление через Django Admin

🛠 Технологический стек

    Backend: Django + Django REST Framework

    API: FastAPI (микросервис парсинга)

    База данных: PostgreSQL

    Очереди задач: Redis + Celery

    Парсинг: BeautifulSoup4 + httpx

    Контейнеризация: Docker + Docker Compose

📁 Структура проекта

```text
pricetracker/
├── django_app/                 # Основное Django приложение
│   ├── tracker/               # Приложение для отслеживания цен
│   │   ├── models.py          # Модели данных
│   │   ├── tasks.py           # Celery задачи
│   │   ├── admin.py           # Админ-панель
│   │   └── ...
│   ├── settings.py            # Настройки Django
│   ├── celery.py              # Конфигурация Celery
│   └── manage.py
├── parsing_service/           # FastAPI микросервис
│   └── main.py               # API для парсинга цен
├── docker-compose.yml         # Конфигурация Docker
└── requirements.txt           # Зависимости Python
```

⚡ Быстрый старт
1. Клонирование и настройка
bash

# Клонируйте проект
```
git clone <repository-url>
cd pricetracker
```

# Создайте виртуальное окружение
```
python -m venv venv
source venv/bin/activate 
```

# Установите зависимости
```
pip install -r requirements.txt
```

2. Запуск инфраструктуры
```
# Запустите PostgreSQL и Redis
docker-compose up -d

# Проверьте что контейнеры запущены
docker ps
```

3. Настройка Django
```

# Перейдите в папку Django приложения
cd django_app

# Примените миграции
python manage.py migrate

# Создайте суперпользователя
python manage.py createsuperuser

# Запустите сервер разработки
python manage.py runserver
```

4. Запуск Celery workers
```
# В отдельном терминале - Celery Worker
celery -A django_app worker --loglevel=info

# В другом терминале - Celery Beat (периодические задачи)
celery -A django_app beat --loglevel=info
```

5. Запуск FastAPI сервиса
```
# В отдельном терминале
cd parsing_service
uvicorn main:app --reload --port 8001
```

🌐 Доступ к сервисам

    Django Admin: http://localhost:8000/admin

    Django API: http://localhost:8000/api/

    FastAPI Docs: http://localhost:8001/docs

    Redis: localhost:6379

    PostgreSQL: localhost:5432

📊 Модели данных
Product (Товар)

    url - URL товара

    name - Название товара

    target_price - Целевая цена для уведомления

    user - Владелец товара

    is_active - Активен ли мониторинг

PriceHistory (История цен)

    product - Ссылка на товар

    price - Цена на момент проверки

    created_at - Время проверки

PriceAlert (Уведомления)

    user - Пользователь

    product - Товар

    target_price - Целевая цена

    is_active - Активно ли уведомление

🔧 API Endpoints
Django REST API (/api/)

    GET /api/products/ - Список товаров

    POST /api/products/ - Добавить товар

    GET /api/price-history/ - История цен

FastAPI Service (/parse)

    POST /parse - Парсинг цены по URL

    GET /health - Проверка здоровья сервиса

🎯 Использование
1. Добавление товара для отслеживания
```

# Через Django Admin или API
{
    "url": "https://example.com/product/123",
    "target_price": 1000.00,
    "user": 1
}
```

2. Парсинг цен вручную
```
# Запуск задачи парсинга
python manage.py shell
>>> from tracker.tasks import parse_all_active_products
>>> parse_all_active_products.delay()
```

3. Настройка периодических задач
```
В django_app/celery.py настроена ежедневная проверка в 10:00:
python

app.conf.beat_schedule = {
    'parse-all-products-daily': {
        'task': 'tracker.tasks.parse_all_active_products',
        'schedule': crontab(hour=10, minute=0),
    },
}
```

⚙️ Конфигурация
Настройки Django (django_app/settings.py)
```

# База данных
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'pricetracker',
        'USER': 'user',
        'PASSWORD': 'password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}

# Celery
CELERY_BROKER_URL = 'redis://localhost:6379/0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'

Docker Compose (docker-compose.yml)
yaml

services:
  db:
    image: postgres:13
    environment:
      POSTGRES_DB: pricetracker
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
```
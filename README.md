# Python_OnlineStore_Hominok

Проект: Сайт интернет-магазина

Хоминок Максим — Хоминок Максим

логин на GitHub — kylerhm

e-mail — maxim@hominok.ru

## Описание

Backend-часть интернет-магазина, разработанная на Django. Проект реализует полный цикл работы интернет-магазина: каталог товаров, корзина, оформление заказов и личный кабинет пользователя.

## Функционал

- Каталог товаров с категориями
- Карточки товаров с детальной информацией
- Корзина покупок с проверкой остатков на складе
- Оформление заказов с валидацией данных
- Личный кабинет с историей заказов и статусами
- Админ-панель для управления товарами, заказами и пользователями
- Команды для импорта/экспорта данных товаров

## Установка

1. Клонируйте репозиторий
2. Создайте виртуальное окружение: `python -m venv venv`
3. Активируйте: `source venv/bin/activate` (macOS/Linux) или `venv\Scripts\activate` (Windows)
4. Установите зависимости: `pip install -r requirements.txt`
5. Создайте файл `.env` на основе `.env.example`
6. Настройте PostgreSQL базу данных
7. Примените миграции: `python manage.py migrate`
8. Создайте суперпользователя: `python manage.py createsuperuser`
9. Запустите сервер: `python manage.py runserver`

## Технологии

- Django
- PostgreSQL
- psycopg2
- Bootstrap 5

## Структура проекта

```
OnlineStore/
├── onlinestore/          # Настройки проекта
├── users/                # Пользователи и аутентификация
├── store/                # Магазин: товары, корзина, заказы
├── templates/            # HTML шаблоны
├── static/               # Статические файлы
├── media/                # Загруженные файлы
└── manage.py
```

## Запуск через Docker

```bash
# 1. Запустите контейнеры (пароль задаётся через переменную)
export POSTGRES_PASSWORD=your_secure_password
docker compose up --build
```

Сервер будет доступен по адресу http://localhost:8000

### Создание суперпользователя

```bash
docker compose exec web python manage.py createsuperuser
```

### Загрузка демо-данных

```bash
docker compose exec web python manage.py load_demo_data
```

## Локальный запуск

```bash
# 1. Создайте .env на основе .env.example
cp .env.example .env

# 2. Настройте переменные в .env (DB_PASSWORD, SECRET_KEY и т.д.)

# 3. Примените миграции
python manage.py migrate

# 4. Создайте суперпользователя
python manage.py createsuperuser

# 5. Запустите сервер
python manage.py runserver
```

## Команды

### Импорт товаров
```bash
python manage.py load_goods data.json
```

### Экспорт остатков
```bash
python manage.py export_product_residue > data.json
```

## Лицензия

Проект выполнен в учебных целях.

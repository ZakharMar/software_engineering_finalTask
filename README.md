# FastAPI Microservices

Учебный проект по разработке двух независимых микросервисов на FastAPI с использованием SQLite и Docker.

## О проекте

Проект состоит из двух независимых микросервисов:

1. **ToDo Service** — REST API для управления списком задач (CRUD).
2. **Short URL Service** — REST API для создания коротких ссылок, перенаправления на исходные адреса и получения информации о ссылках.

Каждый микросервис имеет собственную базу данных SQLite и запускается в отдельном Docker-контейнере.

Для сохранения данных между перезапусками контейнеров используются именованные Docker Volumes.

## Используемые технологии

- Python 3.12
- FastAPI
- Uvicorn
- SQLite
- Pydantic
- Docker
- Docker Compose

## Структура проекта

```text
fastapi-microservices/
│
├── todo_app/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── shorturl_app/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── docs/
│   └── screenshots/
│
├── docker-compose.yml
├── .gitignore
└── README.md
```

## 1. ToDo Service

Микросервис предназначен для создания, просмотра, изменения и удаления задач.

### API Endpoints

| Метод | Endpoint | Описание |
|---|---|---|
| POST | `/items` | Создание задачи |
| GET | `/items` | Получение всех задач |
| GET | `/items/{item_id}` | Получение задачи по ID |
| PUT | `/items/{item_id}` | Обновление задачи |
| DELETE | `/items/{item_id}` | Удаление задачи |

### Модель задачи

Пример JSON-запроса:

```json
{
  "title": "Изучить FastAPI",
  "description": "Создать первый микросервис",
  "completed": false
}
```

Каждая задача содержит:

- `id` — уникальный идентификатор;
- `title` — название задачи;
- `description` — описание задачи;
- `completed` — статус выполнения.

### Локальный запуск

Создание виртуального окружения:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Установка зависимостей:

```bash
pip install -r todo_app/requirements.txt
```

Запуск сервиса:

```bash
cd todo_app
uvicorn main:app --reload --port 8002
```

Swagger UI:

http://127.0.0.1:8002/docs

### Результаты тестирования ToDo Service

Основные CRUD-операции проверены через Swagger UI.

**1. Создание задачи**

![Создание задачи](fastapi-microservices/docs/screenshots/01-todo-create.jpg)
![Создание задачи](fastapi-microservices/docs/screenshots/1>1.jpg)

**2. Получение задачи по ID**

![Получение списка](fastapi-microservices/docs/screenshots/02-todo-list.jpg)

**3. Обновление задачи**

![Обновление задачи](fastapi-microservices/docs/screenshots/04-todo-update.jpg)
![Создание задачи](fastapi-microservices/docs/screenshots/3>3.jpg)

**4. Удаление задачи**

![Удаление задачи](fastapi-microservices/docs/screenshots/05-todo-delete.jpg)

**5. Проверка пустого списка после удаления**

![Пустой список](fastapi-microservices/docs/screenshots/06-todo-empty.jpg)

## 2. Short URL Service

Микросервис предназначен для сокращения длинных URL-адресов.

Пользователь отправляет исходную ссылку, сервис генерирует уникальный короткий идентификатор и сохраняет соответствие между коротким и исходным адресами в SQLite.

### API Endpoints

| Метод | Endpoint | Описание |
|---|---|---|
| POST | `/shorten` | Создание короткой ссылки |
| GET | `/{short_id}` | Перенаправление на исходный URL |
| GET | `/stats/{short_id}` | Получение информации о ссылке |

### Пример запроса

```json
{
  "url": "https://www.google.com"
}
```

Пример ответа:

```json
{
  "short_id": "AbC123",
  "short_url": "http://localhost:8001/AbC123",
  "full_url": "https://www.google.com/"
}
```

Идентификатор в примере условный.

### Локальный запуск

Установка зависимостей:

```bash
pip install -r shorturl_app/requirements.txt
```

Запуск сервиса:

```bash
cd shorturl_app
uvicorn main:app --reload --port 8001
```

Swagger UI:

http://127.0.0.1:8001/docs

### Результаты тестирования Short URL Service

Основные операции проверены через Swagger UI.

**1. Создание короткой ссылки**

![Создание короткой ссылки](fastapi-microservices/docs/screenshots/07-shorturl-create.jpg)
![Создание задачи](fastapi-microservices/docs/screenshots/7>7.jpg)

**2. Получение информации о ссылке**

![Статистика ссылки](fastapi-microservices/docs/screenshots/08-shorturl-stats.jpg)

**3. Проверка перенаправления**

![Перенаправление](fastapi-microservices/docs/screenshots/09-shorturl-redirect.jpg)

## 3. Контейнеризация с помощью Docker

Для каждого микросервиса создан отдельный Dockerfile.

Оба приложения используют базовый образ `python:3.12-slim`.

В процессе сборки Docker-образов выполняются следующие действия:

- установка зависимостей из `requirements.txt`;
- копирование исходного кода приложения;
- создание директории `/app/data`;
- запуск FastAPI через Uvicorn на порту 80.

Для управления двумя микросервисами используется Docker Compose.

### Сборка Docker-образов

Из корневой директории проекта:

```bash
docker compose build todo
docker compose build shorturl
```

Также оба образа можно собрать одной командой:

```bash
docker compose build
```

### Запуск контейнеров

```bash
docker compose up -d
```

Проверка запущенных контейнеров:

```bash
docker ps
```

### Доступ к сервисам

После запуска контейнеров API доступны по следующим адресам:

| Микросервис | Swagger UI | Порт |
|---|---|---|
| ToDo Service | http://localhost:8000/docs | 8000 |
| Short URL Service | http://localhost:8001/docs | 8001 |

### Остановка контейнеров

```bash
docker compose down
```

Для повторного запуска:

```bash
docker compose up -d
```

## 4. Постоянное хранение данных

Для сохранения данных между перезапусками контейнеров используются именованные Docker Volumes:

- `todo_data` — хранение базы данных ToDo Service;
- `shorturl_data` — хранение базы данных Short URL Service.

Файлы SQLite располагаются в директории `/app/data` внутри контейнеров.

Проверка существующих Docker Volumes:

```bash
docker volume ls
```

### Проверка сохранения данных

Была проведена проверка постоянного хранения данных:

1. Создана тестовая задача через ToDo Service.
2. Создана короткая ссылка через Short URL Service.
3. Выполнена остановка контейнеров командой `docker compose down`.
4. Контейнеры повторно запущены командой `docker compose up -d`.
5. Повторно получены данные через API.

После перезапуска созданная задача и информация о короткой ссылке остались доступными.

Это подтверждает работоспособность именованных Docker Volumes.

**Важно:** команда `docker compose down -v` удаляет именованные тома и содержащиеся в них данные. Для сохранения информации её использовать не следует.

## 5. Результаты выполненной работы

В рамках проекта:

- Разработан ToDo Service на FastAPI с CRUD-операциями.
- Разработан Short URL Service на FastAPI.
- Для хранения данных обоих сервисов используется SQLite.
- Реализовано автоматическое создание таблиц при запуске приложений.
- Для каждого микросервиса создан отдельный Dockerfile.
- Собраны два отдельных Docker-образа.
- Настроен запуск сервисов через Docker Compose.
- Организовано постоянное хранение данных с помощью именованных Docker Volumes.
- Проверена работа API через Swagger UI.
- Проверена работа контейнеров после перезапуска.
- Подтверждено сохранение задач и коротких ссылок после перезапуска контейнеров.

## 6. Публикация проекта

### GitHub

Публичный репозиторий с исходным кодом проекта:

**https://github.com/ZakharMar/software_engineering_finalTask:**.

### Docker Hub

Опубликованные Docker-образы:

- `https://hub.docker.com/r/flourvic/shorturl-service/tags`
- `https://hub.docker.com/r/flourvic/todo-service/tags`

Ссылки на образы будут добавлены после публикации.

## 7. Заключение

В результате работы разработаны два независимых микросервиса на FastAPI, реализовано хранение данных в SQLite и выполнена контейнеризация приложений с помощью Docker.

Для управления сервисами настроен Docker Compose, а для обеспечения сохранности данных между перезапусками контейнеров применены именованные Docker Volumes.

Работоспособность микросервисов и сохранение данных проверены локально.

Проект подготовлен к публикации исходного кода на GitHub и Docker-образов на Docker Hub.

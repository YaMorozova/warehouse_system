# Система управления запасами

Веб-приложение для управления товарами, анализа продаж и формирования рекомендаций по закупкам.

## Запуск через Docker

### Предварительные требования

- Docker установлен на вашем компьютере
- Docker Compose установлен

### Шаги для запуска

1. **Клонируйте репозиторий:**
```bash
git clone https://github.com/YaMorozova/warehouse_system
cd warehouse_system
```

2. **Запустите приложение:**

```bash
docker-compose up -d
```
3. **Откройте в браузере:**

Фронтенд: http://localhost

Альтернативный порт: http://localhost:5500

API документация: http://localhost:8080/docs

4. **Остановить приложение:**

```bash
docker-compose down
```

## Локальный запуск (без Docker)

### Требования

* Python 3.11+
* Установленные зависимости из requirements.txt

### Backend:

```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8080
```

### Frontend:
```bash
cd frontend
python -m http.server 5500
```

### Использование

1. Загрузите файлы товаров и продаж (Excel)
2. Запустите аналитику
3. Сформируйте рекомендации
4. Просматривайте и сортируйте данные в таблицах

### Особенности
* Пагинация для больших таблиц
* Фильтрация и сортировка данных
* Умная пагинация с кнопками "Вперёд/Назад"

### Технологии
* Backend: FastAPI, SQLAlchemy, SQLite
* Frontend: HTML, CSS, JavaScript, Bootstrap
* Аналитика: Pandas, NumPy, SciPy

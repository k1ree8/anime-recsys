# 🎬 Anime RecSys

![Python](https://img.shields.io/badge/python-3.10-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688.svg)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)
![CatBoost](https://img.shields.io/badge/CatBoost-Ranker-yellow.svg)
![Implicit](https://img.shields.io/badge/Implicit-ALS-orange.svg)
![Telegram](https://img.shields.io/badge/Telegram-Bot-blue.svg)

Рекомендательная система, построенная на базе **13 миллионов оценок**. Проект реализует классическую двухуровневую архитектуру и оборачивает ML-модели в микросервис на FastAPI с интерфейсом в виде Telegram-бота.

---

## 🧠 Архитектура

### Этап 1: Генерация кандидатов
* **Алгоритм:** `als` из библиотеки `implicit`.
* **Задача:** Быстро отсеять 20 000 аниме и найти **Топ-50** самых релевантных кандидатов для пользователя.

### Этап 2: Ранжирование
* **Алгоритм:** `CatBoostRanker`.
* **Задача:** Взять Топ-50 от ALS, обогатить признаками и отсортировать в финальный **Топ-10**.

---

## 📊 Метрики

| Модель | HitRate@10 | Precision@10 | NDCG@10 | Комментарий |
| :--- | :---: | :---: | :---: | :--- |
| **Baseline** | `0.4984` | `0.0761` | `0.0862` | Топ-10 самых популярных тайтлов. |
| **ALS** | `0.8462` | `0.2823` | `0.3406` | Матричная факторизация. |
| **ALS + CB Ranker** | `0.8665` | `0.3300` | `0.4033` | Использование CatBoostRanker и майнинга сложных негативов. |

---

## 🛠 Стек

* **ML:** `pandas`, `scipy`, `implicit`, `catboost`.
* **Backend:** `fastapi`, `uvicorn`, `pydantic`.
* **Frontend:** `aiogram`, `aiohttp`.
* **DevOps:** `Docker`, `Docker Compose`.

---

## ⚙️ Структура

```text
anime-recsys/
├── app/
│   ├── Dockerfile.api
│   └── main.py
├── bot/
│   ├── Dockerfile.bot
│   └── main.py
├── data/
│   ├── processed/
│   │   ├── anime_features.csv
│   │   ├── anime_names.csv
│   │   └── user_features.csv
│   └── raw/
│       ├── anime.csv
│       └── ratings.csv
├── models/
│   ├── als_model.npz
│   ├── catboost_ranker.cbm
│   └── mappings.pkl
├── notebooks/
│   └── notebook.ipynb
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
├── download_assets.py
├── README.md
└── requirements.txt
```

---

## ▶️ Запуск

### Шаг 1: Клонирование репозитория
```bash
git clone https://github.com/k1ree8/anime-recsys.git
cd anime-recsys
```

### Шаг 2: Настройка переменных окружения
Скопируйте пример файла конфигурации и укажите ваш токен бота, полученный от `@BotFather`:
```bash
cp .env.example .env
```
Откройте файл `.env` и впишите ваш токен:
```env
TOKEN=telegram_bot_token
API_URL=http://api:8000/
```

### Шаг 3: Загрузка весов моделей и данных
```bash
python download_assets.py
```

### Шаг 4: Запуск всей системы через Docker Compose
```bash
docker-compose up --build
```
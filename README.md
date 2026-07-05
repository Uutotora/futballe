<div align="center">

# ⚽ Futballe

### AI-платформа предиктивной аналитики футбольных матчей

**Poisson · Dixon-Coles · ELO · Monte Carlo (100k) · Expected Goals · Stacking Ensemble**

Premium glassmorphism UI · FastAPI ML engine · Next.js 14

</div>

---

> **Дисклеймер.** Futballe — это *аналитический инструмент*, а не предсказатель гарантированных
> исходов. Все прогнозы представлены как **вероятности с доверительными интервалами** и сопровождаются
> объяснением, какие факторы (форма, отдых, домашнее поле, травмы, погода, мотивация) и насколько
> повлияли на результат. Футбол по своей природе стохастичен — мы моделируем распределение исходов,
> а не «единственно верный» счёт.

## Что это

Futballe оценивает силу команд из истории матчей и строит **распределение вероятностей** по всем
исходам одного матча:

- 🎯 Наиболее вероятный счёт и его вероятность
- 🏆 Вероятности победы дома / ничьи / победы в гостях (1X2)
- 📊 Тоталы (Over/Under 1.5 / 2.5 / 3.5) и «обе забьют» (BTTS)
- 🔮 Ожидаемые голы (xG) обеих команд
- 🗺️ Матрица вероятностей точных счетов
- 🎲 Валидация через Monte Carlo симуляцию 100 000 матчей + доверительные интервалы Уилсона
- 🧠 Разбор факторов: вклад формы, усталости, домашнего поля, отсутствующих игроков, погоды
- ⚡ Наиболее опасные игроки, форма команд, H2H

## Архитектура

```
futballe/
├── backend/            # Python · FastAPI · чистый ML-движок (numpy)
│   └── app/
│       ├── domain/     # DDD-сущности (Team, Match, Player, Stats)
│       ├── ml/         # ELO · Poisson/Dixon-Coles · Monte Carlo · Ensemble · Explain
│       ├── data/       # детерминированный генератор реалистичных данных + connectors
│       ├── schemas/    # Pydantic-контракты API
│       └── api/        # REST-эндпоинты
└── frontend/           # Next.js 14 · TypeScript · Tailwind · Framer Motion · Recharts
    ├── app/            # App Router: главная, матчи, страница матча
    ├── components/     # премиум-компоненты (glass cards, charts, hero)
    └── lib/            # типизированный API-клиент + fallback-датасет
```

### ML-движок (`backend/app/ml`)

| Модель | Роль |
| --- | --- |
| **ELO Rating** | базовая сила команды из хронологии матчей, учёт домашнего поля и разницы мячей |
| **Attack/Defense Strength** | нормированные к лиге коэффициенты атаки/обороны (дом/гости) |
| **Poisson + Dixon-Coles** | матрица точных счетов с коррекцией зависимости низких счетов (τ, ρ) |
| **Feature Engineering** | форма, отдых/усталость, травмы, погода, мотивация, важность матча → множители λ |
| **Monte Carlo** | 100 000 симуляций → эмпирические частоты и доверительные интервалы |
| **Stacking Ensemble** | взвешенный блендинг Poisson-1X2 и ELO-1X2, сравнение моделей |
| **Explainability** | вклад каждого фактора в вероятность исхода (toggle-анализ) |

Подключение реальных данных (API-Football, StatsBomb, Understat) реализуется как адаптер, реализующий
интерфейс `MatchDataSource` — генератор является одной из его реализаций.

## Быстрый старт

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e .
uvicorn app.main:app --reload --port 8000
# http://localhost:8000/docs  — OpenAPI
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# http://localhost:3000
```

Фронтенд читает `NEXT_PUBLIC_API_URL` (по умолчанию `http://localhost:8000`). Если бэкенд недоступен,
UI использует встроенный демонстрационный датасет той же схемы, поэтому интерфейс всегда рендерится.

### Docker

```bash
docker compose up --build
```

## Стек

**Backend:** Python 3.11 · FastAPI · Pydantic v2 · NumPy · (опц. XGBoost/LightGBM/CatBoost для расширенного ансамбля)
**Frontend:** Next.js 14 (App Router) · React 18 · TypeScript · TailwindCSS · Framer Motion · Recharts
**Инфраструктура:** Docker · Docker Compose · (готово к PostgreSQL · Redis · Celery)

## Тесты

```bash
cd backend && pytest -q
```

---

<div align="center">
<sub>Built as a demonstration of a production-grade football analytics architecture. Not affiliated with any betting operator.</sub>
</div>

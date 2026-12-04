# Qytrex Analytics

Plateforme web d'analyse multi-actifs (Forex, métaux, crypto) fondée sur la Candle Range Theory,
la construction narrative et le Draw on Liquidity. Voir le cahier des charges v2.0.

**État : LOT 1 — fondations techniques.** Aucune donnée de marché, aucune analyse, aucun signal.

## Architecture

Monolithe modulaire ([ADR 0001](docs/adr/0001-monolithe-modulaire.md)).

```
backend/            FastAPI · SQLAlchemy 2 · Alembic · PostgreSQL
  app/api/          routes HTTP (/api/v1)
  app/models/       entités SQLAlchemy
  app/modules/
    data_engine/        contrat MarketDataProvider (LOT 1) → adaptateurs (LOT 2)
    analysis_engine/    structure, liquidité, CRT (LOT 4, LOT 6)
    narrative_engine/   Bias / Narrative / DOL (LOT 5)
    signal_engine/      signaux (LOT 7)
    backtesting_engine/ backtests (LOT 8)
  alembic/          migrations
  tests/            Pytest, sur une vraie base PostgreSQL
frontend/           Next.js 16 · TypeScript · Tailwind 4 · Vitest
docs/               ADR, étude fournisseurs, conventions à valider
```

## Démarrage avec Docker

```bash
cp .env.example .env
# Remplir les 3 mots de passe, chacun généré avec :  openssl rand -hex 24
docker compose up --build
```

- Frontend : http://localhost:3000
- API : http://localhost:8000/api/v1/health, documentation interactive : http://localhost:8000/docs

Les migrations sont appliquées automatiquement au démarrage du backend.

## Développement sans Docker

Prérequis : Python 3.12+, Node 22+, PostgreSQL 16.

```bash
# Backend
cd backend
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
export APP_ENV=development
export DATABASE_URL="postgresql+psycopg://qytrex_app:<mot de passe>@localhost:5432/qytrex"
export MIGRATION_DATABASE_URL="postgresql+psycopg://qytrex_migrator:<mot de passe>@localhost:5432/qytrex"
alembic upgrade head
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

## Tests

```bash
# Backend : nécessite une base de test vide (elle est migrée puis vidée par les tests)
cd backend
TEST_DATABASE_URL=postgresql+psycopg://qytrex:qytrex@localhost:5432/qytrex_test pytest
ruff check . && ruff format --check .

# Frontend
cd frontend
npm test && npm run typecheck && npm run lint
```

## API (LOT 1)

| Méthode | Route | Description |
|---|---|---|
| GET | `/api/v1/health` | État de l'API et de la base (503 si base injoignable) |
| GET | `/api/v1/asset-classes` | Classes d'actifs |
| GET | `/api/v1/instruments?asset_class=` | Instruments suivis (référentiel, sans prix) |
| GET | `/api/v1/instruments/{symbol}` | Détail d'un instrument |
| GET | `/api/v1/data-providers` | Fournisseurs candidats (aucun actif) |

## Principes

- Aucune donnée fictive présentée comme réelle, aucun signal fabriqué, aucune probabilité inventée.
- Horodatages en UTC (`TIMESTAMP WITH TIME ZONE`).
- Aucun secret dans le frontend ni dans le dépôt (`.env` est ignoré par Git).
- Base de données : voir [ADR 0003](docs/adr/0003-securite-base-de-donnees.md) (comptes séparés,
  mots de passe forts obligatoires, port non exposé au réseau).
- Les règles CRT/ICT ne sont codées qu'après validation : voir
  [docs/conventions-a-valider.md](docs/conventions-a-valider.md).

# ADR 0002 — Choix techniques du LOT 1

- **Statut** : accepté
- **Date** : 2026-12-04

| Sujet | Choix | Raison |
|---|---|---|
| ORM | SQLAlchemy 2 (typé) | Standard Python, compatible Alembic, requêtes explicites |
| Pilote PostgreSQL | psycopg 3 | Pilote maintenu, binaire précompilé |
| Migrations | Alembic, migrations écrites à la main | Contrôle total ; la migration initiale contient le référentiel |
| Configuration | pydantic-settings, variables d'environnement | Aucun secret dans le code ; `.env.example` documente tout |
| Horodatages | `TIMESTAMP WITH TIME ZONE`, UTC | Exigence §12 |
| Tests backend | Pytest sur une vraie base PostgreSQL de test | Le schéma est construit par les migrations : elles sont testées aussi |
| Lint Python | Ruff | Lint + format en un outil |
| Frontend | Next.js 16 (App Router), Tailwind 4 | Imposé par §11.1 ; version stable courante au moment du LOT 1 |
| Polices | Polices système | Aucune dépendance réseau au build, rendu immédiat |
| Tests frontend | Vitest + Testing Library + jsdom | Imposé par §11.1 |
| Graphiques | TradingView Lightweight Charts | Prévu pour le LOT 3, pas installé au LOT 1 |

## Contrat `MarketDataProvider`

Défini dans `backend/app/modules/data_engine/providers/base.py` :

- `Candle` : bougie normalisée qui conserve sa source, son instrument, son timeframe, son
  horodatage UTC, son type de cotation (`bid`/`ask`/`mid`/`trade`) et son statut de validation (§10.1).
- `Candle.validate()` : contrôles de cohérence (UTC explicite, low ≤ open/close ≤ high, prix > 0).
- `Timeframe.can_define_bias` : encode la règle « jamais de biais sous H4 » (§3.2).
- `fetch_candles` ne doit renvoyer que des bougies clôturées (anti-biais d'anticipation, §13).

## Écarts connus

- Le compose Docker n'a pas pu être exécuté de bout en bout dans l'environnement de
  développement (Docker Hub inaccessible). Sa syntaxe a été validée (`docker compose config`) ;
  backend et frontend ont été testés directement, sur PostgreSQL 16.

# ADR 0001 — Monolithe modulaire, FastAPI + Next.js

- **Statut** : accepté
- **Date** : 2026-12-04

## Contexte

Le cahier des charges (§11) demande un monolithe modulaire avec un backend Python (FastAPI,
NumPy/Pandas) et un frontend Next.js. Le moteur d'analyse est prioritaire ; les fonctions
commerciales viendront plus tard.

## Décision

- Un seul service backend, découpé en modules internes (`data_engine`, `analysis_engine`,
  `narrative_engine`, `signal_engine`, `backtesting_engine`) qui ne communiquent que par des
  interfaces Python explicites. Aucun microservice.
- Le frontend est une application Next.js séparée qui ne parle qu'à l'API HTTP versionnée
  (`/api/v1`). Aucune logique métier dans le frontend.
- PostgreSQL est la seule base. Le schéma évolue uniquement par migrations Alembic.
- Les entités d'analyse (bougies, DOL, narratives, signaux) ne sont créées que dans le lot qui
  les utilise, pour ne pas figer un schéma avant validation des règles.

## Conséquences

- Déploiement simple (trois conteneurs : db, backend, frontend).
- Si un module devient coûteux en calcul (backtesting), il pourra être extrait plus tard
  derrière la même interface.

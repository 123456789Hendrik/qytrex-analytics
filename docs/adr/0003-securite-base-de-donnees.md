# ADR 0003 — Sécurité de la base PostgreSQL

- **Statut** : accepté
- **Date** : 2026-12-05

## Décision

Trois comptes PostgreSQL, chacun avec son propre mot de passe :

| Compte | Utilisé par | Droits |
|---|---|---|
| `postgres` (POSTGRES_USER) | Administration manuelle uniquement | Super-utilisateur |
| `qytrex_migrator` | Migrations Alembic, au démarrage du backend | Propriétaire du schéma `public` |
| `qytrex_app` | API (toutes les requêtes) | SELECT / INSERT / UPDATE / DELETE ; aucun CREATE, ALTER ou DROP |

Les comptes sont créés par `db/init/01-roles.sh` à la création du volume. Les droits par défaut
(`ALTER DEFAULT PRIVILEGES`) donnent automatiquement à `qytrex_app` l'accès aux tables créées par
les migrations futures.

## Mots de passe

- Obligatoires : Docker Compose refuse de démarrer si l'un des trois est vide.
- Forts : au moins 16 caractères, sans fragment prévisible (`change-me`, `password`, `qytrex`,
  `postgres`). Vérifié deux fois : par le script d'initialisation de la base, et par l'API au
  démarrage (`app/core/config.py`). Seul `APP_ENV=test` est exempté, pour les bases jetables.
- Aucun identifiant par défaut dans le code applicatif : `DATABASE_URL` est obligatoire.

## Réseau

Le port 5432 n'est publié que sur `127.0.0.1` : inaccessible depuis le réseau. L'API joint la base
par le réseau interne de Docker.

## Vérifications automatiques (CI)

- Tests unitaires du contrôle des mots de passe.
- Démarrage de la base avec `POSTGRES_PASSWORD=change-me` : doit échouer.
- `qytrex_app` peut lire et écrire, mais `CREATE TABLE` et `DROP TABLE` doivent être refusés.

## Reste à faire (LOT 9, mise en ligne)

- Sauvegardes automatiques et test de restauration.
- TLS entre l'API et la base si elles sont sur des machines différentes.
- Stockage des secrets hors fichier `.env` (gestionnaire de secrets de l'hébergeur).
- Rotation des mots de passe.

## Note

Si l'initialisation échoue (mot de passe refusé), le volume est déjà créé : il faut le supprimer
avec `docker compose down -v` avant de relancer.

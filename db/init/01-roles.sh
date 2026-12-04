#!/bin/sh
# Exécuté une seule fois par l'image officielle PostgreSQL, à la création du volume de données.
#
# Crée deux comptes à droits limités, en plus du super-utilisateur (POSTGRES_USER) :
#   - qytrex_migrator : propriétaire du schéma, utilisé uniquement par les migrations Alembic ;
#   - qytrex_app      : compte de l'API, lecture/écriture des données, aucune modification du schéma.
#
# Si ce script échoue (mot de passe faible), supprimez le volume avant de relancer :
#   docker compose down -v
set -eu

MIN_LENGTH=16

check_password() {
    name="$1"
    value="$2"
    if [ "${#value}" -lt "$MIN_LENGTH" ]; then
        echo "ERREUR : $name doit contenir au moins $MIN_LENGTH caractères (openssl rand -hex 24)." >&2
        exit 1
    fi
    lowered=$(printf '%s' "$value" | tr '[:upper:]' '[:lower:]')
    for fragment in change-me changeme password qytrex postgres; do
        case "$lowered" in
            *"$fragment"*)
                echo "ERREUR : $name est trop prévisible (contient « $fragment »)." >&2
                exit 1
                ;;
        esac
    done
}

check_password POSTGRES_PASSWORD "$POSTGRES_PASSWORD"
check_password MIGRATOR_DB_PASSWORD "$MIGRATOR_DB_PASSWORD"
check_password APP_DB_PASSWORD "$APP_DB_PASSWORD"

psql -v ON_ERROR_STOP=1 \
    --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
    -v db_name="$POSTGRES_DB" \
    -v migrator_pw="$MIGRATOR_DB_PASSWORD" \
    -v app_pw="$APP_DB_PASSWORD" <<'SQL'
CREATE ROLE qytrex_migrator LOGIN PASSWORD :'migrator_pw';
CREATE ROLE qytrex_app LOGIN PASSWORD :'app_pw';

-- Personne d'autre que ces comptes ne peut se connecter à la base ni y créer d'objets.
REVOKE ALL ON DATABASE :"db_name" FROM PUBLIC;
GRANT CONNECT ON DATABASE :"db_name" TO qytrex_migrator, qytrex_app;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;

-- Le schéma appartient au compte de migration.
ALTER SCHEMA public OWNER TO qytrex_migrator;

-- Le compte applicatif lit et écrit les données, sans pouvoir créer, modifier ou supprimer de table.
GRANT USAGE ON SCHEMA public TO qytrex_app;
ALTER DEFAULT PRIVILEGES FOR ROLE qytrex_migrator IN SCHEMA public
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO qytrex_app;
ALTER DEFAULT PRIVILEGES FOR ROLE qytrex_migrator IN SCHEMA public
    GRANT USAGE, SELECT ON SEQUENCES TO qytrex_app;
SQL

echo "Rôles qytrex_migrator et qytrex_app créés."

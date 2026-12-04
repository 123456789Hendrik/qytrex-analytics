"""Tables de référence : classes d'actifs, instruments, fournisseurs de données.

Données insérées : uniquement du référentiel (noms d'instruments et fournisseurs candidats).
Aucun prix, aucune bougie, aucun signal.

Revision ID: 0001
Revises:
Create Date: 2026-12-04
"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def _timestamps() -> list[sa.Column]:
    return [
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    ]


ASSET_CLASSES = [
    ("FOREX", "Forex", False, "Paires de devises, cotation 24h/5j."),
    ("METAL", "Métaux", False, "Métaux précieux cotés contre dollar."),
    ("CRYPTO", "Cryptomonnaies", True, "Cotation continue 24h/7j ; sessions = repères temporels."),
]

# (symbole, nom, classe, base, cotation) — §2.1 à §2.3 du cahier des charges.
INSTRUMENTS = [
    ("EURUSD", "Euro / Dollar américain", "FOREX", "EUR", "USD"),
    ("GBPUSD", "Livre sterling / Dollar américain", "FOREX", "GBP", "USD"),
    ("USDJPY", "Dollar américain / Yen japonais", "FOREX", "USD", "JPY"),
    ("USDCHF", "Dollar américain / Franc suisse", "FOREX", "USD", "CHF"),
    ("USDCAD", "Dollar américain / Dollar canadien", "FOREX", "USD", "CAD"),
    ("AUDUSD", "Dollar australien / Dollar américain", "FOREX", "AUD", "USD"),
    ("NZDUSD", "Dollar néo-zélandais / Dollar américain", "FOREX", "NZD", "USD"),
    ("XAUUSD", "Or / Dollar américain", "METAL", "XAU", "USD"),
    ("BTCUSD", "Bitcoin / Dollar américain", "CRYPTO", "BTC", "USD"),
]

PROVIDERS = [
    ("twelve_data", "Twelve Data", "Candidat principal (voir docs/fournisseurs-donnees.md)."),
    ("dukascopy", "Dukascopy", "Candidat pour l'historique de backtest interne."),
    ("oanda", "OANDA v20", "Écarté pour un usage commercial : licence personnelle."),
    ("massive", "Massive (ex-Polygon.io)", "Alternative commerciale Forex + crypto."),
]


def upgrade() -> None:
    asset_classes = op.create_table(
        "asset_classes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(20), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("trades_continuously", sa.Boolean(), nullable=False),
        sa.Column("description", sa.Text()),
        *_timestamps(),
        sa.UniqueConstraint("code", name="uq_asset_classes_code"),
    )
    op.create_table(
        "instruments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("symbol", sa.String(20), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column(
            "asset_class_id",
            sa.Integer(),
            sa.ForeignKey("asset_classes.id", name="fk_instruments_asset_class_id_asset_classes"),
            nullable=False,
        ),
        sa.Column("base_asset", sa.String(10), nullable=False),
        sa.Column("quote_asset", sa.String(10), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        *_timestamps(),
        sa.UniqueConstraint("symbol", name="uq_instruments_symbol"),
    )
    status_enum = sa.Enum("candidate", "active", "disabled", name="data_provider_status")
    providers = op.create_table(
        "data_providers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(40), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("status", status_enum, nullable=False),
        sa.Column("notes", sa.Text()),
        *_timestamps(),
        sa.UniqueConstraint("code", name="uq_data_providers_code"),
    )

    op.bulk_insert(
        asset_classes,
        [
            {"id": i, "code": c, "name": n, "trades_continuously": t, "description": d}
            for i, (c, n, t, d) in enumerate(ASSET_CLASSES, start=1)
        ],
    )
    class_ids = {c: i for i, (c, *_rest) in enumerate(ASSET_CLASSES, start=1)}
    conn = op.get_bind()
    for symbol, name, cls, base, quote in INSTRUMENTS:
        conn.execute(
            sa.text(
                "INSERT INTO instruments (symbol, name, asset_class_id, base_asset, quote_asset,"
                " is_active) VALUES (:s, :n, :c, :b, :q, true)"
            ),
            {"s": symbol, "n": name, "c": class_ids[cls], "b": base, "q": quote},
        )
    op.bulk_insert(
        providers,
        [
            {"code": c, "name": n, "status": "candidate", "notes": notes}
            for c, n, notes in PROVIDERS
        ],
    )
    # bulk_insert avec id explicites : réaligner la séquence.
    op.execute("SELECT setval('asset_classes_id_seq', (SELECT MAX(id) FROM asset_classes))")


def downgrade() -> None:
    op.drop_table("data_providers")
    op.drop_table("instruments")
    op.drop_table("asset_classes")
    sa.Enum(name="data_provider_status").drop(op.get_bind(), checkfirst=True)

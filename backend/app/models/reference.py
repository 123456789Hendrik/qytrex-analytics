import enum

from sqlalchemy import Boolean, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


class AssetClass(TimestampMixin, Base):
    """Classe d'actifs (Forex, métaux, crypto). §2 du cahier des charges."""

    __tablename__ = "asset_classes"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    # Vrai pour les marchés cotés en continu (crypto) : les sessions y sont des repères
    # temporels, pas des heures d'ouverture/fermeture (§4.2, pilier 3).
    trades_continuously: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    description: Mapped[str | None] = mapped_column(Text)

    instruments: Mapped[list["Instrument"]] = relationship(back_populates="asset_class")


class Instrument(TimestampMixin, Base):
    """Instrument suivi. Le symbole est le symbole interne Qytrex ; la correspondance avec
    les symboles de chaque fournisseur sera gérée au LOT 2."""

    __tablename__ = "instruments"

    id: Mapped[int] = mapped_column(primary_key=True)
    symbol: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    asset_class_id: Mapped[int] = mapped_column(ForeignKey("asset_classes.id"), nullable=False)
    base_asset: Mapped[str] = mapped_column(String(10), nullable=False)
    quote_asset: Mapped[str] = mapped_column(String(10), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    asset_class: Mapped[AssetClass] = relationship(back_populates="instruments")


class DataProviderStatus(enum.StrEnum):
    CANDIDATE = "candidate"  # à l'étude, aucune connexion
    ACTIVE = "active"
    DISABLED = "disabled"


class DataProvider(TimestampMixin, Base):
    """Fournisseur de données de marché (§10). Aucun n'est actif au LOT 1."""

    __tablename__ = "data_providers"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[DataProviderStatus] = mapped_column(
        Enum(
            DataProviderStatus,
            name="data_provider_status",
            values_callable=lambda e: [m.value for m in e],
        ),
        nullable=False,
        default=DataProviderStatus.CANDIDATE,
    )
    notes: Mapped[str | None] = mapped_column(Text)

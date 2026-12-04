"""Contrat abstrait `MarketDataProvider` (§10.1 du cahier des charges).

Les moteurs d'analyse ne dépendent que de ce contrat, jamais d'un fournisseur précis.
Chaque fournisseur (Twelve Data, Dukascopy, ...) sera un adaptateur distinct au LOT 2.

Aucun adaptateur concret n'existe au LOT 1 : il n'y a donc aucune donnée de marché,
réelle ou simulée, dans l'application.
"""

from __future__ import annotations

import enum
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal


class Timeframe(enum.StrEnum):
    """Unités temporelles du moteur. Ordre croissant de durée."""

    M1 = "M1"
    M5 = "M5"
    M15 = "M15"
    H1 = "H1"
    H4 = "H4"
    D1 = "D1"
    W1 = "W1"
    MN = "MN"

    @property
    def can_define_bias(self) -> bool:
        """Règle non négociable §3.2 : jamais de biais directionnel en dessous de H4."""
        return self in {Timeframe.H4, Timeframe.D1, Timeframe.W1, Timeframe.MN}


class PriceType(enum.StrEnum):
    """Type de cotation, conservé avec chaque bougie (§10.1)."""

    BID = "bid"
    ASK = "ask"
    MID = "mid"
    TRADE = "trade"  # dernier prix échangé (marchés crypto)


class ValidationStatus(enum.StrEnum):
    UNVALIDATED = "unvalidated"
    VALID = "valid"
    REJECTED = "rejected"


class CandleValidationError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class Candle:
    """Bougie OHLC normalisée. `open_time` est toujours en UTC, avec fuseau explicite."""

    source: str
    symbol: str
    timeframe: Timeframe
    open_time: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    price_type: PriceType
    volume: Decimal | None = None
    validation_status: ValidationStatus = ValidationStatus.UNVALIDATED

    def validate(self) -> Candle:
        """Contrôles de cohérence élémentaires. Retourne une copie marquée VALID."""
        if self.open_time.tzinfo is None or self.open_time.utcoffset() != timedelta(0):
            raise CandleValidationError("open_time doit être un datetime UTC avec fuseau explicite")
        if self.low > self.high:
            raise CandleValidationError("low > high")
        if not (self.low <= self.open <= self.high and self.low <= self.close <= self.high):
            raise CandleValidationError("open/close hors de l'intervalle [low, high]")
        if self.low <= 0:
            raise CandleValidationError("prix non positif")
        if self.volume is not None and self.volume < 0:
            raise CandleValidationError("volume négatif")
        return Candle(
            source=self.source,
            symbol=self.symbol,
            timeframe=self.timeframe,
            open_time=self.open_time,
            open=self.open,
            high=self.high,
            low=self.low,
            close=self.close,
            price_type=self.price_type,
            volume=self.volume,
            validation_status=ValidationStatus.VALID,
        )


@dataclass(frozen=True, slots=True)
class ProviderInstrument:
    """Instrument tel que le fournisseur le nomme, relié au symbole interne Qytrex."""

    internal_symbol: str
    provider_symbol: str
    price_type: PriceType


class MarketDataProvider(ABC):
    """Interface que chaque adaptateur de fournisseur doit implémenter."""

    #: Identifiant stable, identique au champ `code` de la table data_providers.
    code: str

    @abstractmethod
    def supported_timeframes(self) -> frozenset[Timeframe]:
        """Unités temporelles fournies nativement (les autres seront agrégées)."""

    @abstractmethod
    def list_instruments(self) -> list[ProviderInstrument]:
        """Instruments couverts et leur symbole côté fournisseur."""

    @abstractmethod
    def fetch_candles(
        self,
        symbol: str,
        timeframe: Timeframe,
        start: datetime,
        end: datetime,
    ) -> list[Candle]:
        """Bougies clôturées dans [start, end), en UTC, triées par open_time croissant.

        Ne doit jamais renvoyer de bougie en cours de formation sans le signaler,
        pour éviter tout biais d'anticipation (§13).
        """

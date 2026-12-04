from datetime import UTC, datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.modules.data_engine.providers.base import (
    Candle,
    CandleValidationError,
    MarketDataProvider,
    PriceType,
    Timeframe,
    ValidationStatus,
)


def _candle(**overrides) -> Candle:
    # Valeurs arbitraires de test, utilisées uniquement pour vérifier les règles de validation.
    base = dict(
        source="test",
        symbol="TEST",
        timeframe=Timeframe.H1,
        open_time=datetime(2026, 1, 5, 8, tzinfo=UTC),
        open=Decimal("10"),
        high=Decimal("12"),
        low=Decimal("9"),
        close=Decimal("11"),
        price_type=PriceType.MID,
    )
    base.update(overrides)
    return Candle(**base)


def test_valid_candle_is_marked_valid():
    assert _candle().validate().validation_status is ValidationStatus.VALID


@pytest.mark.parametrize(
    "overrides",
    [
        {"open_time": datetime(2026, 1, 5, 8)},  # pas de fuseau
        {"open_time": datetime(2026, 1, 5, 8, tzinfo=timezone(timedelta(hours=1)))},  # pas UTC
        {"low": Decimal("13")},  # low > high
        {"close": Decimal("20")},  # close hors range
        {"open": Decimal("1")},  # open hors range
        {"low": Decimal("0"), "open": Decimal("1"), "close": Decimal("1")},  # prix nul
        {"volume": Decimal("-1")},
    ],
)
def test_invalid_candles_are_rejected(overrides):
    with pytest.raises(CandleValidationError):
        _candle(**overrides).validate()


def test_bias_never_below_h4():
    """Règle non négociable §3.2 / §19."""
    assert {tf for tf in Timeframe if tf.can_define_bias} == {
        Timeframe.H4,
        Timeframe.D1,
        Timeframe.W1,
        Timeframe.MN,
    }


def test_provider_contract_cannot_be_instantiated_without_implementation():
    with pytest.raises(TypeError):
        MarketDataProvider()  # type: ignore[abstract]

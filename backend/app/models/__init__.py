"""Entités de référence du LOT 1.

Les entités d'analyse (MarketCandles, LiquidityLevels, DOLTargets, NarrativeResults, ...)
seront ajoutées dans les lots qui les utilisent, pour ne pas figer un schéma avant que
les règles soient validées.
"""

from app.models.reference import AssetClass, DataProvider, DataProviderStatus, Instrument

__all__ = ["AssetClass", "DataProvider", "DataProviderStatus", "Instrument"]

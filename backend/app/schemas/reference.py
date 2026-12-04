from pydantic import BaseModel, ConfigDict


class AssetClassOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    name: str
    trades_continuously: bool
    description: str | None


class InstrumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    symbol: str
    name: str
    asset_class: str
    base_asset: str
    quote_asset: str
    is_active: bool


class DataProviderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    name: str
    status: str
    notes: str | None


class HealthOut(BaseModel):
    status: str
    version: str
    environment: str
    database: str

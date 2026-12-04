from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.db.session import get_db
from app.models import AssetClass, DataProvider, Instrument
from app.schemas.reference import AssetClassOut, DataProviderOut, InstrumentOut

router = APIRouter(tags=["référentiel"])


def _to_out(i: Instrument) -> InstrumentOut:
    return InstrumentOut(
        symbol=i.symbol,
        name=i.name,
        asset_class=i.asset_class.code,
        base_asset=i.base_asset,
        quote_asset=i.quote_asset,
        is_active=i.is_active,
    )


@router.get("/asset-classes", response_model=list[AssetClassOut])
def list_asset_classes(db: Session = Depends(get_db)) -> list[AssetClass]:
    return list(db.scalars(select(AssetClass).order_by(AssetClass.id)))


@router.get("/instruments", response_model=list[InstrumentOut])
def list_instruments(
    asset_class: str | None = Query(default=None, description="FOREX, METAL ou CRYPTO"),
    db: Session = Depends(get_db),
) -> list[InstrumentOut]:
    stmt = select(Instrument).options(joinedload(Instrument.asset_class)).order_by(Instrument.id)
    if asset_class:
        stmt = stmt.join(Instrument.asset_class).where(AssetClass.code == asset_class.upper())
    return [_to_out(i) for i in db.scalars(stmt)]


@router.get("/instruments/{symbol}", response_model=InstrumentOut)
def get_instrument(symbol: str, db: Session = Depends(get_db)) -> InstrumentOut:
    stmt = (
        select(Instrument)
        .options(joinedload(Instrument.asset_class))
        .where(Instrument.symbol == symbol.upper())
    )
    instrument = db.scalars(stmt).first()
    if instrument is None:
        raise HTTPException(status_code=404, detail=f"Instrument inconnu : {symbol}")
    return _to_out(instrument)


@router.get("/data-providers", response_model=list[DataProviderOut])
def list_data_providers(db: Session = Depends(get_db)) -> list[DataProviderOut]:
    return [
        DataProviderOut(code=p.code, name=p.name, status=p.status.value, notes=p.notes)
        for p in db.scalars(select(DataProvider).order_by(DataProvider.id))
    ]

"""Aggregation and analytics routes."""
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, case
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.orm import PriceObservation, Property, Neighborhood
from app.schemas import PriceAggregation

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/avg-price-by-neighborhood", response_model=list[PriceAggregation])
async def avg_price_by_neighborhood(
    property_type: Optional[str] = Query(None, description="Filter by property type"),
    currency: str = Query("COP", description="Currency for price"),
    date_from: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    date_to: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    db: AsyncSession = Depends(get_db),
):
    """Average price per m² grouped by neighborhood and property type, with optional date range."""
    q = (
        select(
            Neighborhood.name.label("neighborhood"),
            Neighborhood.commune.label("commune"),
            PriceObservation.property_type.label("property_type"),
            func.round(func.avg(PriceObservation.price_per_m2), 2).label("avg_price_per_m2"),
            func.round(func.min(PriceObservation.price_per_m2), 2).label("min_price_per_m2"),
            func.round(func.max(PriceObservation.price_per_m2), 2).label("max_price_per_m2"),
            func.count(PriceObservation.id).label("observation_count"),
        )
        .join(Property, Property.id == PriceObservation.property_id)
        .join(Neighborhood, Neighborhood.id == Property.neighborhood_id)
        .where(PriceObservation.currency == currency)
    )

    if property_type:
        q = q.where(PriceObservation.property_type == property_type)
    if date_from:
        q = q.where(PriceObservation.observed_date >= date_from)
    if date_to:
        q = q.where(PriceObservation.observed_date <= date_to)

    q = q.group_by(
        Neighborhood.name, Neighborhood.commune, PriceObservation.property_type
    ).order_by(Neighborhood.name, PriceObservation.property_type)

    result = await db.execute(q)
    rows = result.all()
    return [
        PriceAggregation(
            neighborhood=r.neighborhood,
            commune=r.commune,
            property_type=r.property_type,
            avg_price_per_m2=float(r.avg_price_per_m2),
            min_price_per_m2=float(r.min_price_per_m2) if r.min_price_per_m2 else None,
            max_price_per_m2=float(r.max_price_per_m2) if r.max_price_per_m2 else None,
            observation_count=r.observation_count,
        )
        for r in rows
    ]


@router.get("/market-summary")
async def market_summary(db: AsyncSession = Depends(get_db)):
    """High-level market statistics."""
    total_properties = await db.execute(select(func.count(Property.id)))
    total_observations = await db.execute(select(func.count(PriceObservation.id)))
    avg_price = await db.execute(
        select(func.round(func.avg(PriceObservation.price_per_m2), 0))
    )

    return {
        "total_properties": total_properties.scalar() or 0,
        "total_price_observations": total_observations.scalar() or 0,
        "overall_avg_price_per_m2": float(avg_price.scalar() or 0),
    }

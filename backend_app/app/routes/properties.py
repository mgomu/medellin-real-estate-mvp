"""CRUD and geospatial routes for properties."""
from uuid import UUID
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import AsyncSession
from geoalchemy2.shape import from_shape, to_shape
from shapely.geometry import box, Point

from app.database import get_db
from app.models.orm import Property, PriceObservation
from app.schemas import (
    PropertyCreate, PropertyUpdate, PropertyRead, PropertyFilter,
    PriceObservationCreate, PriceObservationRead,
)

router = APIRouter(prefix="/properties", tags=["Properties"])


def _to_read(prop: Property) -> dict:
    """Convert a Property model instance to a dict with lat/lng."""
    d = {
        "id": prop.id,
        "name": prop.name,
        "property_type": prop.property_type,
        "status": prop.status,
        "developer": prop.developer,
        "address_full": prop.address_full,
        "address_street": prop.address_street,
        "address_number": prop.address_number,
        "neighborhood_id": prop.neighborhood_id,
        "area_m2": prop.area_m2,
        "rooms": prop.rooms,
        "bathrooms": prop.bathrooms,
        "parking": prop.parking,
        "year_built": prop.year_built,
        "description": prop.description,
        "created_by": prop.created_by,
        "created_at": prop.created_at,
        "updated_at": prop.updated_at,
        "latitude": None,
        "longitude": None,
    }
    if prop.geom is not None:
        shape = to_shape(prop.geom)
        if shape.geom_type == "Point":
            d["latitude"] = shape.y
            d["longitude"] = shape.x
    return d


@router.get("/", response_model=list[PropertyRead])
async def list_properties(
    property_type: Optional[str] = None,
    status: Optional[str] = None,
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    neighborhood_id: Optional[UUID] = None,
    developer: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    q = select(Property)
    if property_type:
        q = q.where(Property.property_type == property_type)
    if status:
        q = q.where(Property.status == status)
    if neighborhood_id:
        q = q.where(Property.neighborhood_id == neighborhood_id)
    if developer:
        q = q.where(Property.developer.ilike(f"%{developer}%"))

    # Price range filter requires joining price_observations
    if min_price is not None or max_price is not None:
        price_sub = (
            select(PriceObservation.property_id, func.max(PriceObservation.price_per_m2).label("latest_price"))
            .group_by(PriceObservation.property_id)
            .subquery()
        )
        q = q.join(price_sub, Property.id == price_sub.c.property_id)
        if min_price is not None:
            q = q.where(price_sub.c.latest_price >= min_price)
        if max_price is not None:
            q = q.where(price_sub.c.latest_price <= max_price)

    result = await db.execute(q.offset(skip).limit(limit))
    return [_to_read(p) for p in result.scalars().all()]


@router.get("/bbox", response_model=list[PropertyRead])
async def properties_in_bbox(
    south: float = Query(..., ge=-90, le=90),
    north: float = Query(..., ge=-90, le=90),
    west: float = Query(..., ge=-180, le=180),
    east: float = Query(..., ge=-180, le=180),
    property_type: Optional[str] = None,
    status: Optional[str] = None,
    include_missing: bool = Query(False, description="If true, also include properties with no coordinates when filters match."),
    db: AsyncSession = Depends(get_db),
):
    """Find properties within a bounding box, optionally filtered by type/status."""
    bbox_geom = from_shape(box(west, south, east, north), srid=4326)

    in_bbox = select(Property).where(
        Property.geom.isnot(None),
        func.ST_Within(Property.geom, bbox_geom),
    )

    if property_type:
        in_bbox = in_bbox.where(Property.property_type == property_type)
    if status:
        in_bbox = in_bbox.where(Property.status == status)

    if include_missing:
        missing_filter = [Property.geom.is_(None)]
        if property_type:
            missing_filter.append(Property.property_type == property_type)
        if status:
            missing_filter.append(Property.status == status)
        missing = select(Property).where(*missing_filter)
        q = in_bbox.union_all(missing).order_by(Property.name)
        result = await db.execute(q)
        return [_to_read(p) for p in result.scalars().all()]

    result = await db.execute(in_bbox)
    return [_to_read(p) for p in result.scalars().all()]


@router.get("/nearby", response_model=list[PropertyRead])
async def properties_nearby(
    lat: float = Query(..., ge=-90, le=90),
    lng: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(1.0, gt=0, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Find properties within a radius (km) of a point."""
    point = from_shape(Point(lng, lat), srid=4326)
    q = select(Property).where(
        func.ST_DWithin(
            func.cast(Property.geom, func.geography),
            func.cast(point, func.geography),
            radius_km * 1000,
        )
    )
    result = await db.execute(q)
    return [_to_read(p) for p in result.scalars().all()]


@router.get("/{property_id}", response_model=PropertyRead)
async def get_property(property_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Property).where(Property.id == property_id))
    prop = result.scalar_one_or_none()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    return _to_read(prop)


@router.post("/", response_model=PropertyRead, status_code=201)
async def create_property(payload: PropertyCreate, db: AsyncSession = Depends(get_db)):
    data = payload.model_dump()
    lat = data.pop("latitude", None)
    lng = data.pop("longitude", None)
    if lat is not None and lng is not None:
        data["geom"] = from_shape(Point(lng, lat), srid=4326)
    prop = Property(**data)
    db.add(prop)
    await db.flush()
    await db.refresh(prop)
    return _to_read(prop)


@router.put("/{property_id}", response_model=PropertyRead)
async def update_property(
    property_id: UUID, payload: PropertyUpdate, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Property).where(Property.id == property_id))
    prop = result.scalar_one_or_none()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")

    update_data = payload.model_dump(exclude_unset=True)
    lat = update_data.pop("latitude", None)
    lng = update_data.pop("longitude", None)
    if lat is not None and lng is not None:
        update_data["geom"] = from_shape(Point(lng, lat), srid=4326)

    for field, value in update_data.items():
        setattr(prop, field, value)
    await db.flush()
    await db.refresh(prop)
    return _to_read(prop)


@router.delete("/{property_id}", status_code=204)
async def delete_property(property_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Property).where(Property.id == property_id))
    prop = result.scalar_one_or_none()
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    await db.delete(prop)


# ── Price Observations (nested under properties) ────────────────────
@router.get("/{property_id}/prices", response_model=list[PriceObservationRead])
async def list_property_prices(
    property_id: UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    q = (
        select(PriceObservation)
        .where(PriceObservation.property_id == property_id)
        .order_by(PriceObservation.observed_date.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(q)
    return result.scalars().all()


@router.post("/{property_id}/prices", response_model=PriceObservationRead, status_code=201)
async def create_price_observation(
    property_id: UUID, payload: PriceObservationCreate, db: AsyncSession = Depends(get_db)
):
    # Verify property exists
    prop_result = await db.execute(select(Property).where(Property.id == property_id))
    if not prop_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Property not found")

    data = payload.model_dump()
    data["property_id"] = property_id
    obs = PriceObservation(**data)
    db.add(obs)
    await db.flush()
    await db.refresh(obs)
    return obs

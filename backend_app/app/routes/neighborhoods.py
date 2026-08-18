"""CRUD routes for neighborhoods."""
from uuid import UUID
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from geoalchemy2.shape import from_shape
from shapely.geometry import Polygon

from app.database import get_db
from app.models.orm import Neighborhood
from app.schemas import NeighborhoodCreate, NeighborhoodRead

router = APIRouter(prefix="/neighborhoods", tags=["Neighborhoods"])


@router.get("/", response_model=list[NeighborhoodRead])
async def list_neighborhoods(
    city: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    q = select(Neighborhood)
    if city:
        q = q.where(Neighborhood.city == city)
    result = await db.execute(q.offset(skip).limit(limit))
    return result.scalars().all()


@router.get("/{neighborhood_id}", response_model=NeighborhoodRead)
async def get_neighborhood(neighborhood_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Neighborhood).where(Neighborhood.id == neighborhood_id))
    nb = result.scalar_one_or_none()
    if not nb:
        raise HTTPException(status_code=404, detail="Neighborhood not found")
    return nb


@router.post("/", response_model=NeighborhoodRead, status_code=201)
async def create_neighborhood(payload: NeighborhoodCreate, db: AsyncSession = Depends(get_db)):
    nb_data = payload.model_dump(exclude={"coordinates"})
    if payload.coordinates:
        poly = Polygon(payload.coordinates[0])  # exterior ring
        nb_data["geom"] = from_shape(poly, srid=4326)
    nb = Neighborhood(**nb_data)
    db.add(nb)
    await db.flush()
    await db.refresh(nb)
    return nb


@router.delete("/{neighborhood_id}", status_code=204)
async def delete_neighborhood(neighborhood_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Neighborhood).where(Neighborhood.id == neighborhood_id))
    nb = result.scalar_one_or_none()
    if not nb:
        raise HTTPException(status_code=404, detail="Neighborhood not found")
    await db.delete(nb)

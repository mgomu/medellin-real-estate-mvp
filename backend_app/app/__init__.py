"""Pydantic schemas for input validation and API responses."""
from __future__ import annotations

from datetime import date, datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


# ── Shared helpers ──────────────────────────────────────────────────
class GeoPoint(BaseModel):
    lat: float = Field(..., ge=-90, le=90, description="Latitude (WGS84)")
    lng: float = Field(..., ge=-180, le=180, description="Longitude (WGS84)")


# ── Users ───────────────────────────────────────────────────────────
class UserBase(BaseModel):
    username: str = Field(..., min_length=2, max_length=50)
    full_name: str = Field(..., min_length=1, max_length=150)
    email: Optional[str] = None
    role: str = Field("agent", pattern=r"^(admin|agent|analyst|readonly)$")

class UserCreate(UserBase):
    pass

class UserRead(UserBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime


# ── Neighborhoods ───────────────────────────────────────────────────
class NeighborhoodBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    city: str = Field("Medellín", max_length=80)
    commune: Optional[str] = None

class NeighborhoodCreate(NeighborhoodBase):
    coordinates: Optional[list[list[list[float]]]] = Field(
        None,
        description="Polygon coordinates as nested rings: [[[-75.519, 6.200], ...]]. WGS84/EPSG:4326",
    )

class NeighborhoodRead(NeighborhoodBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_at: datetime


# ── Properties ──────────────────────────────────────────────────────
class PropertyBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    property_type: str = Field(..., pattern=r"^(vivienda|comercial|lote|oficina|industrial)$")
    status: str = Field("en_venta", pattern=r"^(en_diseno|en_desarrollo|en_venta|vendido|apartado|inactivo)$")
    developer: Optional[str] = Field(None, max_length=200)
    address_full: Optional[str] = None
    address_street: Optional[str] = Field(None, max_length=200)
    address_number: Optional[str] = Field(None, max_length=20)
    neighborhood_id: Optional[UUID] = None
    area_m2: Optional[float] = Field(None, gt=0)
    rooms: Optional[int] = Field(None, ge=0)
    bathrooms: Optional[int] = Field(None, ge=0)
    parking: Optional[int] = Field(None, ge=0)
    year_built: Optional[int] = Field(None, ge=1900, le=2100)
    description: Optional[str] = None

class PropertyCreate(PropertyBase):
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)

class PropertyUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    property_type: Optional[str] = Field(None, pattern=r"^(vivienda|comercial|lote|oficina|industrial)$")
    status: Optional[str] = Field(None, pattern=r"^(en_diseno|en_desarrollo|en_venta|vendido|apartado|inactivo)$")
    developer: Optional[str] = Field(None, max_length=200)
    address_full: Optional[str] = None
    address_street: Optional[str] = Field(None, max_length=200)
    address_number: Optional[str] = Field(None, max_length=20)
    neighborhood_id: Optional[UUID] = None
    area_m2: Optional[float] = Field(None, gt=0)
    rooms: Optional[int] = Field(None, ge=0)
    bathrooms: Optional[int] = Field(None, ge=0)
    parking: Optional[int] = Field(None, ge=0)
    year_built: Optional[int] = Field(None, ge=1900, le=2100)
    description: Optional[str] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)

class PropertyRead(PropertyBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_by: Optional[UUID]
    created_at: datetime
    updated_at: datetime
    latitude: Optional[float] = None
    longitude: Optional[float] = None


# ── Price Observations ──────────────────────────────────────────────
class PriceObservationBase(BaseModel):
    property_id: UUID
    price_per_m2: float = Field(..., gt=0)
    currency: str = Field("COP", pattern=r"^(COP|USD)$")
    property_type: str = Field(..., pattern=r"^(vivienda|comercial|lote|oficina|industrial)$")
    source: str = Field("manual", pattern=r"^(manual|agent|web_scrape|official)$")
    source_url: Optional[str] = None
    notes: Optional[str] = None
    observed_date: date

class PriceObservationCreate(PriceObservationBase):
    created_by: Optional[UUID] = None

class PriceObservationRead(PriceObservationBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_by: Optional[UUID]
    created_at: datetime


# ── Transactions ────────────────────────────────────────────────────
class TransactionBase(BaseModel):
    property_id: UUID
    transaction_type: str = Field("venta", pattern=r"^(venta|arriendo|cesion)$")
    transaction_date: date
    price_total: float = Field(..., gt=0)
    price_per_m2: Optional[float] = Field(None, gt=0)
    currency: str = Field("COP", pattern=r"^(COP|USD)$")
    area_m2: float = Field(..., gt=0)
    buyer_name: Optional[str] = Field(None, max_length=200)
    buyer_id_doc: Optional[str] = Field(None, max_length=30)
    seller_name: Optional[str] = Field(None, max_length=200)
    seller_id_doc: Optional[str] = Field(None, max_length=30)
    broker_name: Optional[str] = Field(None, max_length=200)
    notes: Optional[str] = None

class TransactionCreate(TransactionBase):
    created_by: Optional[UUID] = None

class TransactionRead(TransactionBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_by: Optional[UUID]
    created_at: datetime


# ── Property Images ─────────────────────────────────────────────────
class PropertyImageBase(BaseModel):
    property_id: UUID
    url: str
    caption: Optional[str] = Field(None, max_length=300)
    is_primary: bool = False

class PropertyImageCreate(PropertyImageBase):
    uploaded_by: Optional[UUID] = None

class PropertyImageRead(PropertyImageBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    uploaded_by: Optional[UUID]
    created_at: datetime


# ── Geospatial query params ─────────────────────────────────────────
class BoundingBoxQuery(BaseModel):
    south: float = Field(..., ge=-90, le=90)
    north: float = Field(..., ge=-90, le=90)
    west: float = Field(..., ge=-180, le=180)
    east: float = Field(..., ge=-180, le=180)

class RadiusQuery(BaseModel):
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)
    radius_km: float = Field(1.0, gt=0, le=100)

class PropertyFilter(BaseModel):
    property_type: Optional[str] = None
    status: Optional[str] = None
    min_price: Optional[float] = Field(None, ge=0)
    max_price: Optional[float] = Field(None, ge=0)
    neighborhood_id: Optional[UUID] = None
    developer: Optional[str] = None

class PriceAggregation(BaseModel):
    neighborhood: str
    commune: Optional[str]
    property_type: str
    avg_price_per_m2: float
    min_price_per_m2: Optional[float]
    max_price_per_m2: Optional[float]
    observation_count: int


# ── Generic response wrapper ────────────────────────────────────────
class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int = 1
    page_size: int = 50

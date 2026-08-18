"""Pydantic request/response schemas for the API."""
from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, model_validator

class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    full_name: str = Field(min_length=1, max_length=150)
    email: str | None = None
    role: str = "agent"

class UserRead(APIModel):
    id: UUID; username: str; full_name: str; email: str | None = None; role: str
    is_active: bool; created_at: datetime; updated_at: datetime

class NeighborhoodCreate(BaseModel):
    name: str; city: str = "Medellín"; commune: str | None = None
    coordinates: list[list[list[float]]] | None = None

class NeighborhoodRead(APIModel):
    id: UUID; name: str; city: str; commune: str | None = None; created_at: datetime

class PropertyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    property_type: str; status: str = "en_venta"
    developer: str | None = None; address_full: str | None = None
    address_street: str | None = None; address_number: str | None = None
    neighborhood_id: UUID | None = None; area_m2: float | None = Field(None, gt=0)
    rooms: int | None = Field(None, ge=0); bathrooms: int | None = Field(None, ge=0)
    parking: int | None = Field(None, ge=0); year_built: int | None = None
    description: str | None = None; latitude: float | None = Field(None, ge=-90, le=90)
    longitude: float | None = Field(None, ge=-180, le=180)

class PropertyFilter(BaseModel):
    property_type: str | None = None
    status: str | None = None
    neighborhood_id: UUID | None = None
    min_price: float | None = None
    max_price: float | None = None

class PropertyUpdate(BaseModel):
    name: str | None = None; property_type: str | None = None; status: str | None = None
    developer: str | None = None; address_full: str | None = None
    neighborhood_id: UUID | None = None; area_m2: float | None = Field(None, gt=0)
    rooms: int | None = Field(None, ge=0); bathrooms: int | None = Field(None, ge=0)
    parking: int | None = Field(None, ge=0); description: str | None = None
    latitude: float | None = Field(None, ge=-90, le=90); longitude: float | None = Field(None, ge=-180, le=180)

class PropertyRead(APIModel):
    id: UUID; name: str; property_type: Any; status: Any
    developer: str | None = None; address_full: str | None = None
    address_street: str | None = None; address_number: str | None = None
    neighborhood_id: UUID | None = None; area_m2: Decimal | None = None
    rooms: int | None = None; bathrooms: int | None = None; parking: int | None = None
    year_built: int | None = None; description: str | None = None
    created_by: UUID | None = None; created_at: datetime; updated_at: datetime
    latitude: float | None = None; longitude: float | None = None

class PriceObservationCreate(BaseModel):
    price_per_m2: float = Field(gt=0); currency: str = "COP"; property_type: str
    source: str = "manual"; source_url: str | None = None; notes: str | None = None
    observed_date: date = Field(default_factory=date.today); created_by: UUID | None = None

class PriceObservationRead(APIModel):
    id: UUID; property_id: UUID; price_per_m2: Decimal; currency: Any; property_type: Any
    source: Any; source_url: str | None = None; notes: str | None = None
    observed_date: date; created_by: UUID | None = None; created_at: datetime

class TransactionCreate(BaseModel):
    property_id: UUID; transaction_type: str = "venta"; transaction_date: date
    price_total: float = Field(gt=0); price_per_m2: float | None = Field(None, gt=0)
    currency: str = "COP"; area_m2: float = Field(gt=0); buyer_name: str | None = None
    buyer_id_doc: str | None = None; seller_name: str | None = None; seller_id_doc: str | None = None
    broker_name: str | None = None; notes: str | None = None; created_by: UUID | None = None
    @model_validator(mode="after")
    def calculate_unit_price(self):
        if self.price_per_m2 is None: self.price_per_m2 = self.price_total / self.area_m2
        return self

class TransactionRead(APIModel):
    id: UUID; property_id: UUID; transaction_type: Any; transaction_date: date
    price_total: Decimal; price_per_m2: Decimal | None = None; currency: Any; area_m2: Decimal
    buyer_name: str | None = None; buyer_id_doc: str | None = None; seller_name: str | None = None
    seller_id_doc: str | None = None; broker_name: str | None = None; notes: str | None = None
    created_by: UUID | None = None; created_at: datetime

class PriceAggregation(BaseModel):
    neighborhood: str; commune: str | None = None; property_type: Any
    avg_price_per_m2: float; min_price_per_m2: float | None = None
    max_price_per_m2: float | None = None; observation_count: int

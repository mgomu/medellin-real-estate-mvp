"""SQLAlchemy ORM models for the Medellín real estate knowledge base."""
import uuid
from datetime import date, datetime

from sqlalchemy import (
    Column, String, Text, SmallInteger, Numeric, Boolean, Date, DateTime,
    ForeignKey, Index, Enum, func,
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from geoalchemy2 import Geometry

from app.database import Base


# ── Enums ───────────────────────────────────────────────────────────
import enum

class PropertyType(str, enum.Enum):
    vivienda = "vivienda"
    comercial = "comercial"
    lote = "lote"
    oficina = "oficina"
    industrial = "industrial"

class PropertyStatus(str, enum.Enum):
    en_diseno = "en_diseno"
    en_desarrollo = "en_desarrollo"
    en_venta = "en_venta"
    vendido = "vendido"
    apartado = "apartado"
    inactivo = "inactivo"

class PriceCurrency(str, enum.Enum):
    COP = "COP"
    USD = "USD"

class PriceSource(str, enum.Enum):
    manual = "manual"
    agent = "agent"
    web_scrape = "web_scrape"
    official = "official"

class TransactionType(str, enum.Enum):
    venta = "venta"
    arriendo = "arriendo"
    cesion = "cesion"


# ── Users ───────────────────────────────────────────────────────────
class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, nullable=False)
    full_name = Column(String(150), nullable=False)
    email = Column(String(255))
    role = Column(String(30), nullable=False, default="agent")
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())


# ── Neighborhoods ───────────────────────────────────────────────────
class Neighborhood(Base):
    __tablename__ = "neighborhoods"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(120), nullable=False)
    city = Column(String(80), nullable=False, default="Medellín")
    commune = Column(String(80))
    geom = Column(Geometry("POLYGON", srid=4326))
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


# ── Properties ──────────────────────────────────────────────────────
class Property(Base):
    __tablename__ = "properties"
    __table_args__ = (
        Index("idx_properties_geom", "geom", postgresql_using="gist"),
        Index("idx_properties_neighborhood", "neighborhood_id"),
        Index("idx_properties_type", "property_type"),
        Index("idx_properties_status", "status"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False)
    property_type = Column(Enum(PropertyType, name="property_type", create_type=False), nullable=False)
    status = Column(Enum(PropertyStatus, name="property_status", create_type=False), nullable=False, default=PropertyStatus.en_venta)
    developer = Column(String(200))
    address_full = Column(Text)
    address_street = Column(String(200))
    address_number = Column(String(20))
    neighborhood_id = Column(UUID(as_uuid=True), ForeignKey("neighborhoods.id"))
    area_m2 = Column(Numeric(12, 2))
    rooms = Column(SmallInteger)
    bathrooms = Column(SmallInteger)
    parking = Column(SmallInteger)
    year_built = Column(SmallInteger)
    description = Column(Text)
    geom = Column(Geometry(geometry_type="GEOMETRY", srid=4326))
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    neighborhood = relationship("Neighborhood", backref="properties")
    creator = relationship("User", backref="created_properties")
    price_observations = relationship("PriceObservation", back_populates="property", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="property", cascade="all, delete-orphan")
    images = relationship("PropertyImage", back_populates="property", cascade="all, delete-orphan")

# ── Price Observations ──────────────────────────────────────────────
class PriceObservation(Base):
    __tablename__ = "price_observations"
    __table_args__ = (
        Index("idx_price_obs_property", "property_id"),
        Index("idx_price_obs_date", "observed_date"),
        Index("idx_price_obs_type_currency", "property_type", "currency"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    property_id = Column(UUID(as_uuid=True), ForeignKey("properties.id", ondelete="CASCADE"), nullable=False)
    price_per_m2 = Column(Numeric(15, 2), nullable=False)
    currency = Column(Enum(PriceCurrency, name="price_currency", create_type=False), nullable=False, default=PriceCurrency.COP)
    property_type = Column(Enum(PropertyType, name="property_type", create_type=False), nullable=False)
    source = Column(Enum(PriceSource, name="price_source", create_type=False), nullable=False, default=PriceSource.manual)
    source_url = Column(Text)
    notes = Column(Text)
    observed_date = Column(Date, nullable=False, server_default=func.current_date())
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    property = relationship("Property", back_populates="price_observations")


# ── Transactions ────────────────────────────────────────────────────
class Transaction(Base):
    __tablename__ = "transactions"
    __table_args__ = (
        Index("idx_transactions_property", "property_id"),
        Index("idx_transactions_date", "transaction_date"),
        Index("idx_transactions_type", "transaction_type"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    property_id = Column(UUID(as_uuid=True), ForeignKey("properties.id", ondelete="CASCADE"), nullable=False)
    transaction_type = Column(Enum(TransactionType, name="transaction_type", create_type=False), nullable=False, default=TransactionType.venta)
    transaction_date = Column(Date, nullable=False)
    price_total = Column(Numeric(15, 2), nullable=False)
    price_per_m2 = Column(Numeric(15, 2))
    currency = Column(Enum(PriceCurrency, name="price_currency", create_type=False), nullable=False, default=PriceCurrency.COP)
    area_m2 = Column(Numeric(12, 2), nullable=False)
    buyer_name = Column(String(200))
    buyer_id_doc = Column(String(30))
    seller_name = Column(String(200))
    seller_id_doc = Column(String(30))
    broker_name = Column(String(200))
    notes = Column(Text)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    property = relationship("Property", back_populates="transactions")


# ── Property Images ─────────────────────────────────────────────────
class PropertyImage(Base):
    __tablename__ = "property_images"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    property_id = Column(UUID(as_uuid=True), ForeignKey("properties.id", ondelete="CASCADE"), nullable=False)
    url = Column(Text, nullable=False)
    caption = Column(String(300))
    is_primary = Column(Boolean, nullable=False, default=False)
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    property = relationship("Property", back_populates="images")

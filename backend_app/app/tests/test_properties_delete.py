"""Tests for DELETE /properties/{id} atomic hard-delete behaviour.

These tests use an in-memory SQLite database via aiosqlite. Because the app
uses PostGIS-specific types and functions, the test fixture monkey-patches the
engine/sessionmaker and overrides the ORM models so they map to plain SQLite
geometry columns (stored as WKB bytes/text). This is sufficient to exercise the
route layer transaction and cascade behaviour.
"""
import uuid
from datetime import date, datetime
from decimal import Decimal

import pytest
import pytest_asyncio
from httpx import AsyncClient
from httpx._transports.asgi import ASGITransport
from sqlalchemy import Column, ForeignKey, Integer, Numeric, String, Text, select, func, event, Index
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, relationship

from app import database as db_module
from app.main import app


class TestBase(DeclarativeBase):
    pass


class TestProperty(TestBase):
    __tablename__ = "properties"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False)
    property_type = Column(String(50), nullable=False)
    status = Column(String(50), nullable=False, default="en_venta")
    developer = Column(String(200))
    address_full = Column(Text)
    address_street = Column(String(200))
    address_number = Column(String(20))
    neighborhood_id = Column(PGUUID(as_uuid=True))
    area_m2 = Column(Numeric(12, 2))
    rooms = Column(Integer)
    bathrooms = Column(Integer)
    parking = Column(Integer)
    year_built = Column(Integer)
    description = Column(Text)
    geom = Column(Text)
    created_by = Column(PGUUID(as_uuid=True))
    created_at = Column(Text)
    updated_at = Column(Text)

    price_observations = relationship("TestPriceObservation", back_populates="property", cascade="all, delete-orphan")
    transactions = relationship("TestTransaction", back_populates="property", cascade="all, delete-orphan")
    images = relationship("TestPropertyImage", back_populates="property", cascade="all, delete-orphan")


class TestPriceObservation(TestBase):
    __tablename__ = "price_observations"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    property_id = Column(PGUUID(as_uuid=True), ForeignKey("properties.id", ondelete="CASCADE"), nullable=False)
    price_per_m2 = Column(Numeric(15, 2), nullable=False)
    currency = Column(String(3), nullable=False, default="COP")
    property_type = Column(String(50), nullable=False)
    source = Column(String(50), nullable=False, default="manual")
    source_url = Column(Text)
    notes = Column(Text)
    observed_date = Column(Text)
    created_by = Column(PGUUID(as_uuid=True))
    created_at = Column(Text)

    property = relationship("TestProperty", back_populates="price_observations")


class TestTransaction(TestBase):
    __tablename__ = "transactions"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    property_id = Column(PGUUID(as_uuid=True), ForeignKey("properties.id", ondelete="CASCADE"), nullable=False)
    transaction_type = Column(String(50), nullable=False, default="venta")
    transaction_date = Column(Text, nullable=False)
    price_total = Column(Numeric(15, 2), nullable=False)
    price_per_m2 = Column(Numeric(15, 2))
    currency = Column(String(3), nullable=False, default="COP")
    area_m2 = Column(Numeric(12, 2), nullable=False)
    buyer_name = Column(String(200))
    buyer_id_doc = Column(String(30))
    seller_name = Column(String(200))
    seller_id_doc = Column(String(30))
    broker_name = Column(String(200))
    notes = Column(Text)
    created_by = Column(PGUUID(as_uuid=True))
    created_at = Column(Text)

    property = relationship("TestProperty", back_populates="transactions")


class TestPropertyImage(TestBase):
    __tablename__ = "property_images"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    property_id = Column(PGUUID(as_uuid=True), ForeignKey("properties.id", ondelete="CASCADE"), nullable=False)
    url = Column(Text, nullable=False)
    caption = Column(String(300))
    is_primary = Column(String(10), default="false")
    uploaded_by = Column(PGUUID(as_uuid=True))
    created_at = Column(Text)

    property = relationship("TestProperty", back_populates="images")


@pytest_asyncio.fixture(scope="module")
async def engine():
    eng = create_async_engine("sqlite+aiosqlite:///:memory:")

    @event.listens_for(eng.sync_engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    async with eng.begin() as conn:
        await conn.run_sync(TestBase.metadata.create_all)
    yield eng
    await eng.dispose()


@pytest_asyncio.fixture
async def session(engine):
    async with engine.connect() as conn:
        trans = await conn.begin_nested()
        session_maker = async_sessionmaker(
            bind=conn, expire_on_commit=False, class_=AsyncSession, autoflush=False
        )
        sess = session_maker()
        yield sess
        await sess.close()
        await trans.rollback()


@pytest_asyncio.fixture
async def client(session):
    async def _override_get_db():
        yield session

    original = db_module.get_db
    db_module.get_db = _override_get_db
    app.dependency_overrides[original] = _override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()
    db_module.get_db = original


async def _create_property(session, **kwargs):
    prop = TestProperty(
        id=kwargs.get("id") or uuid.uuid4(),
        name=kwargs.get("name", "Test property"),
        property_type=kwargs.get("property_type", "vivienda"),
        status=kwargs.get("status", "en_venta"),
        created_at=datetime.utcnow().isoformat(),
        updated_at=datetime.utcnow().isoformat(),
    )
    session.add(prop)
    await session.flush()
    return prop


async def _count(session, model):
    result = await session.execute(select(func.count()).select_from(model))
    return result.scalar_one()


@pytest.mark.asyncio
async def test_delete_property_without_dependencies(client, session):
    prop = await _create_property(session)
    await session.commit()

    response = await client.delete(f"/properties/{prop.id}")
    assert response.status_code == 204

    await session.rollback()
    result = await session.execute(select(TestProperty).where(TestProperty.id == prop.id))
    assert result.scalar_one_or_none() is None


@pytest.mark.asyncio
async def test_delete_property_with_price_observation(client, session):
    prop = await _create_property(session)
    obs = TestPriceObservation(
        id=uuid.uuid4(),
        property_id=prop.id,
        price_per_m2=Decimal("5000000.00"),
        currency="COP",
        property_type="vivienda",
        source="manual",
        observed_date=date.today().isoformat(),
        created_at=datetime.utcnow().isoformat(),
    )
    session.add(obs)
    await session.commit()

    response = await client.delete(f"/properties/{prop.id}")
    assert response.status_code == 204

    await session.rollback()
    assert await _count(session, TestProperty) == 0
    assert await _count(session, TestPriceObservation) == 0


@pytest.mark.asyncio
async def test_delete_property_with_transaction(client, session):
    prop = await _create_property(session)
    tx = TestTransaction(
        id=uuid.uuid4(),
        property_id=prop.id,
        transaction_type="venta",
        transaction_date=date.today().isoformat(),
        price_total=Decimal("350000000.00"),
        area_m2=Decimal("70.00"),
        currency="COP",
        created_at=datetime.utcnow().isoformat(),
    )
    session.add(tx)
    await session.commit()

    response = await client.delete(f"/properties/{prop.id}")
    assert response.status_code == 204

    await session.rollback()
    assert await _count(session, TestProperty) == 0
    assert await _count(session, TestTransaction) == 0


@pytest.mark.asyncio
async def test_delete_property_with_image(client, session):
    prop = await _create_property(session)
    img = TestPropertyImage(
        id=uuid.uuid4(),
        property_id=prop.id,
        url="https://example.com/img.jpg",
        created_at=datetime.utcnow().isoformat(),
    )
    session.add(img)
    await session.commit()

    response = await client.delete(f"/properties/{prop.id}")
    assert response.status_code == 204

    await session.rollback()
    assert await _count(session, TestProperty) == 0
    assert await _count(session, TestPropertyImage) == 0


@pytest.mark.asyncio
async def test_delete_property_with_all_dependencies(client, session):
    prop = await _create_property(session)
    obs = TestPriceObservation(
        id=uuid.uuid4(), property_id=prop.id, price_per_m2=Decimal("5000000"),
        currency="COP", property_type="vivienda", source="manual",
        observed_date=date.today().isoformat(), created_at=datetime.utcnow().isoformat(),
    )
    tx = TestTransaction(
        id=uuid.uuid4(), property_id=prop.id, transaction_type="venta",
        transaction_date=date.today().isoformat(), price_total=Decimal("350000000"),
        area_m2=Decimal("70"), currency="COP", created_at=datetime.utcnow().isoformat(),
    )
    img = TestPropertyImage(
        id=uuid.uuid4(), property_id=prop.id, url="https://example.com/img.jpg",
        created_at=datetime.utcnow().isoformat(),
    )
    session.add_all([obs, tx, img])
    await session.commit()

    response = await client.delete(f"/properties/{prop.id}")
    assert response.status_code == 204

    await session.rollback()
    assert await _count(session, TestProperty) == 0
    assert await _count(session, TestPriceObservation) == 0
    assert await _count(session, TestTransaction) == 0
    assert await _count(session, TestPropertyImage) == 0


@pytest.mark.asyncio
async def test_delete_nonexistent_property_returns_404(client, session):
    fake_id = uuid.uuid4()
    response = await client.delete(f"/properties/{fake_id}")
    assert response.status_code == 404

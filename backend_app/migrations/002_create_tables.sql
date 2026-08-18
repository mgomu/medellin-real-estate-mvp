-- Migration 002: Create core tables for Medellín real estate knowledge base
-- All monetary values stored as NUMERIC(15,2) for precision

-- ============================================================
-- 1. USERS / AGENTS who register and manage data
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username      VARCHAR(50)  NOT NULL UNIQUE,
    full_name     VARCHAR(150) NOT NULL,
    email         VARCHAR(255),
    role          VARCHAR(30)  NOT NULL DEFAULT 'agent'
        CHECK (role IN ('admin', 'agent', 'analyst', 'readonly')),
    is_active     BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE  users IS 'Users and agents who register or manage real estate data';
COMMENT ON COLUMN users.role IS 'admin: full access; agent: registers data; analyst: queries only; readonly: view only';

-- ============================================================
-- 2. NEIGHBORHOODS (barrios) — geographic areas in Medellín
-- ============================================================
CREATE TABLE IF NOT EXISTS neighborhoods (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name          VARCHAR(120) NOT NULL,
    city          VARCHAR(80)  NOT NULL DEFAULT 'Medellín',
    commune       VARCHAR(80),          -- comuna within Medellín
    geom          GEOMETRY(POLYGON, 4326),  -- boundary polygon (WGS84)
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_neighborhoods_geom
    ON neighborhoods USING GIST (geom);

COMMENT ON TABLE neighborhoods IS 'Barrios / neighborhoods with optional boundary polygons';

-- ============================================================
-- 3. PROPERTIES / PROJECTS — the core entity
-- ============================================================
CREATE TYPE property_type AS ENUM ('vivienda', 'comercial', 'lote', 'oficina', 'industrial');
CREATE TYPE property_status AS ENUM ('en_diseno', 'en_desarrollo', 'en_venta', 'vendido', 'apartado', 'inactivo');

CREATE TABLE IF NOT EXISTS properties (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name            VARCHAR(200) NOT NULL,
    property_type   property_type NOT NULL,
    status          property_status NOT NULL DEFAULT 'en_venta',
    developer       VARCHAR(200),            -- promoteora / developer name
    address_full    TEXT,
    address_street  VARCHAR(200),
    address_number  VARCHAR(20),
    neighborhood_id UUID REFERENCES neighborhoods(id),
    area_m2         NUMERIC(12,2),           -- total area in m²
    rooms           SMALLINT,
    bathrooms       SMALLINT,
    parking         SMALLINT,
    year_built      SMALLINT,
    description     TEXT,
    geom            GEOMETRY(GEOMETRY, 4326), -- point (lat/lng) or polygon
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_properties_geom
    ON properties USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_properties_neighborhood
    ON properties (neighborhood_id);
CREATE INDEX IF NOT EXISTS idx_properties_type
    ON properties (property_type);
CREATE INDEX IF NOT EXISTS idx_properties_status
    ON properties (status);
CREATE INDEX IF NOT EXISTS idx_properties_developer
    ON properties (developer);

COMMENT ON TABLE  properties IS 'Real estate projects and individual properties';
COMMENT ON COLUMN properties.geom IS 'Geometry: POINT for single properties, POLYGON for project footprints (WGS84 / EPSG:4326)';
COMMENT ON COLUMN properties.property_type IS 'vivienda, comercial, lote, oficina, industrial';

-- ============================================================
-- 4. PRICE OBSERVATIONS — price per m² snapshots over time
-- ============================================================
CREATE TYPE price_currency AS ENUM ('COP', 'USD');
CREATE TYPE price_source  AS ENUM ('manual', 'agent', 'web_scrape', 'official');

CREATE TABLE IF NOT EXISTS price_observations (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    property_id     UUID NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
    price_per_m2    NUMERIC(15,2) NOT NULL,
    currency        price_currency NOT NULL DEFAULT 'COP',
    property_type   property_type NOT NULL,  -- snapshot of type at time of observation
    source          price_source  NOT NULL DEFAULT 'manual',
    source_url      TEXT,                    -- if scraped, the URL
    notes           TEXT,
    observed_date   DATE NOT NULL DEFAULT CURRENT_DATE,
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_price_obs_property
    ON price_observations (property_id);
CREATE INDEX IF NOT EXISTS idx_price_obs_date
    ON price_observations (observed_date);
CREATE INDEX IF NOT EXISTS idx_price_obs_type_currency
    ON price_observations (property_type, currency);

COMMENT ON TABLE  price_observations IS 'Price-per-m² observations over time for market analysis';
COMMENT ON COLUMN price_observations.observed_date IS 'Date the price was observed or recorded';

-- ============================================================
-- 5. TRANSACTIONS — actual sale/rental records
-- ============================================================
CREATE TYPE transaction_type AS ENUM ('venta', 'arriendo', 'cesion');

CREATE TABLE IF NOT EXISTS transactions (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    property_id     UUID NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
    transaction_type transaction_type NOT NULL DEFAULT 'venta',
    transaction_date DATE NOT NULL,
    price_total     NUMERIC(15,2) NOT NULL,
    price_per_m2    NUMERIC(15,2),
    currency        price_currency NOT NULL DEFAULT 'COP',
    area_m2         NUMERIC(12,2) NOT NULL,
    buyer_name      VARCHAR(200),
    buyer_id_doc    VARCHAR(30),
    seller_name     VARCHAR(200),
    seller_id_doc   VARCHAR(30),
    broker_name     VARCHAR(200),
    notes           TEXT,
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_transactions_property
    ON transactions (property_id);
CREATE INDEX IF NOT EXISTS idx_transactions_date
    ON transactions (transaction_date);
CREATE INDEX IF NOT EXISTS idx_transactions_type
    ON transactions (transaction_type);

COMMENT ON TABLE transactions IS 'Log of actual property transactions (sales, rentals)';

-- ============================================================
-- 6. PROPERTY IMAGES — photos attached to properties
-- ============================================================
CREATE TABLE IF NOT EXISTS property_images (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    property_id   UUID NOT NULL REFERENCES properties(id) ON DELETE CASCADE,
    url           TEXT NOT NULL,
    caption       VARCHAR(300),
    is_primary    BOOLEAN NOT NULL DEFAULT FALSE,
    uploaded_by   UUID REFERENCES users(id),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_property_images_property
    ON property_images (property_id);

COMMENT ON TABLE property_images IS 'Photos and media attached to properties';

-- ============================================================
-- 7. AUDIT LOG — track changes for compliance
-- ============================================================
CREATE TABLE IF NOT EXISTS audit_log (
    id            BIGSERIAL PRIMARY KEY,
    table_name    VARCHAR(50) NOT NULL,
    record_id     UUID NOT NULL,
    action        VARCHAR(10) NOT NULL CHECK (action IN ('INSERT', 'UPDATE', 'DELETE')),
    old_data      JSONB,
    new_data      JSONB,
    changed_by    UUID REFERENCES users(id),
    changed_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_audit_log_table_record
    ON audit_log (table_name, record_id);
CREATE INDEX IF NOT EXISTS idx_audit_log_changed_at
    ON audit_log (changed_at);

COMMENT ON TABLE audit_log IS 'Audit trail for all data changes';

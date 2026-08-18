-- Migration 003: Utility functions and triggers

-- ============================================================
-- Auto-update updated_at timestamp
-- ============================================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER trg_properties_updated_at
    BEFORE UPDATE ON properties
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================
-- Audit trigger — logs INSERT/UPDATE/DELETE on key tables
-- ============================================================
CREATE OR REPLACE FUNCTION audit_trigger_func()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO audit_log (table_name, record_id, action, new_data, changed_by)
        VALUES (TG_TABLE_NAME, NEW.id, 'INSERT', to_jsonb(NEW), NULL);
        RETURN NEW;
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO audit_log (table_name, record_id, action, old_data, new_data, changed_by)
        VALUES (TG_TABLE_NAME, NEW.id, 'UPDATE', to_jsonb(OLD), to_jsonb(NEW), NULL);
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        INSERT INTO audit_log (table_name, record_id, action, old_data, changed_by)
        VALUES (TG_TABLE_NAME, OLD.id, 'DELETE', to_jsonb(OLD), NULL);
        RETURN OLD;
    END IF;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_properties_audit
    AFTER INSERT OR UPDATE OR DELETE ON properties
    FOR EACH ROW EXECUTE FUNCTION audit_trigger_func();

CREATE TRIGGER trg_price_observations_audit
    AFTER INSERT OR UPDATE OR DELETE ON price_observations
    FOR EACH ROW EXECUTE FUNCTION audit_trigger_func();

CREATE TRIGGER trg_transactions_audit
    AFTER INSERT OR UPDATE OR DELETE ON transactions
    FOR EACH ROW EXECUTE FUNCTION audit_trigger_func();

-- ============================================================
-- Helper: find properties within radius (km) of a point
-- ============================================================
CREATE OR REPLACE FUNCTION find_properties_nearby(
    p_lat  DOUBLE PRECISION,
    p_lng  DOUBLE PRECISION,
    p_km   DOUBLE PRECISION DEFAULT 1.0
)
RETURNS TABLE (
    property_id   UUID,
    property_name VARCHAR,
    property_type property_type,
    status        property_status,
    distance_m    DOUBLE PRECISION,
    address       TEXT
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        p.id,
        p.name,
        p.property_type,
        p.status,
        ST_Distance(
            p.geom::geography,
            ST_SetSRID(ST_MakePoint(p_lng, p_lat), 4326)::geography
        ) AS dist,
        p.address_full
    FROM properties p
    WHERE p.geom IS NOT NULL
      AND ST_DWithin(
            p.geom::geography,
            ST_SetSRID(ST_MakePoint(p_lng, p_lat), 4326)::geography,
            p_km * 1000
          )
    ORDER BY dist;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION find_properties_nearby IS
    'Find properties within p_km radius of (p_lat, p_lng). Returns sorted by distance.';

-- ============================================================
-- Helper: average price per m² by neighborhood + type
-- ============================================================
CREATE OR REPLACE FUNCTION avg_price_by_neighborhood(
    p_type property_type DEFAULT NULL,
    p_currency price_currency DEFAULT 'COP'
)
RETURNS TABLE (
    neighborhood_name VARCHAR,
    commune           VARCHAR,
    property_type     property_type,
    avg_price_per_m2  NUMERIC,
    observation_count BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        n.name,
        n.commune,
        po.property_type,
        ROUND(AVG(po.price_per_m2), 2),
        COUNT(*)
    FROM price_observations po
    JOIN properties pr ON pr.id = po.property_id
    JOIN neighborhoods n ON n.id = pr.neighborhood_id
    WHERE po.currency = p_currency
      AND (p_type IS NULL OR po.property_type = p_type)
    GROUP BY n.name, n.commune, po.property_type
    ORDER BY n.name, po.property_type;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION avg_price_by_neighborhood IS
    'Average price per m² grouped by neighborhood and property type.';

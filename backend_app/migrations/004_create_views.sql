-- Migration 004: Useful views for reporting and analysis

-- ============================================================
-- View: Latest price per m² for each property
-- ============================================================
CREATE OR REPLACE VIEW v_latest_prices AS
SELECT DISTINCT ON (po.property_id)
    po.property_id,
    p.name               AS property_name,
    p.property_type,
    p.status,
    n.name               AS neighborhood,
    po.price_per_m2,
    po.currency,
    po.observed_date,
    po.source
FROM price_observations po
JOIN properties p ON p.id = po.property_id
LEFT JOIN neighborhoods n ON n.id = p.neighborhood_id
ORDER BY po.property_id, po.observed_date DESC;

COMMENT ON VIEW v_latest_prices IS 'Most recent price-per-m² observation for each property';

-- ============================================================
-- View: Market summary by neighborhood
-- ============================================================
CREATE OR REPLACE VIEW v_market_summary AS
SELECT
    n.name              AS neighborhood,
    n.commune,
    po.property_type,
    po.currency,
    COUNT(DISTINCT po.property_id)    AS properties_count,
    COUNT(po.id)                      AS observations_count,
    ROUND(MIN(po.price_per_m2), 0)    AS min_price_m2,
    ROUND(AVG(po.price_per_m2), 0)    AS avg_price_m2,
    ROUND(MAX(po.price_per_m2), 0)    AS max_price_m2,
    MIN(po.observed_date)             AS earliest_observation,
    MAX(po.observed_date)             AS latest_observation
FROM price_observations po
JOIN properties p ON p.id = po.property_id
JOIN neighborhoods n ON n.id = p.neighborhood_id
GROUP BY n.name, n.commune, po.property_type, po.currency
ORDER BY n.name, po.property_type;

COMMENT ON VIEW v_market_summary IS 'Aggregated price statistics per neighborhood and property type';

-- ============================================================
-- View: Properties with their latest price and location
-- ============================================================
CREATE OR REPLACE VIEW v_properties_full AS
SELECT
    p.id,
    p.name,
    p.property_type,
    p.status,
    p.developer,
    p.address_full,
    n.name              AS neighborhood,
    n.commune,
    p.area_m2,
    p.rooms,
    p.bathrooms,
    p.parking,
    p.year_built,
    lp.price_per_m2     AS latest_price_m2,
    lp.currency         AS latest_price_currency,
    lp.observed_date    AS latest_price_date,
    ST_Y(p.geom::geometry)  AS latitude,
    ST_X(p.geom::geometry)  AS longitude,
    p.created_at,
    p.updated_at
FROM properties p
LEFT JOIN neighborhoods n ON n.id = p.neighborhood_id
LEFT JOIN LATERAL (
    SELECT price_per_m2, currency, observed_date
    FROM price_observations po
    WHERE po.property_id = p.id
    ORDER BY po.observed_date DESC
    LIMIT 1
) lp ON TRUE;

COMMENT ON VIEW v_properties_full IS 'Properties with latest price, neighborhood, and coordinates';

-- ============================================================
-- View: Transaction history with property details
-- ============================================================
CREATE OR REPLACE VIEW v_transactions_detail AS
SELECT
    t.id                AS transaction_id,
    t.transaction_type,
    t.transaction_date,
    t.price_total,
    t.price_per_m2,
    t.currency,
    t.area_m2,
    p.name              AS property_name,
    p.property_type,
    n.name              AS neighborhood,
    t.buyer_name,
    t.seller_name,
    t.broker_name,
    t.created_at
FROM transactions t
JOIN properties p ON p.id = t.property_id
LEFT JOIN neighborhoods n ON n.id = p.neighborhood_id
ORDER BY t.transaction_date DESC;

COMMENT ON VIEW v_transactions_detail IS 'Full transaction history with property and neighborhood info';

-- Migration 005: Seed data — users, neighborhoods, properties, price observations
-- Coordinates are approximate centroids of each neighborhood (EPSG:4326)

-- ============================================================
-- USERS
-- ============================================================
INSERT INTO users (id, username, full_name, email, role) VALUES
    ('a0000000-0000-0000-0000-000000000001', 'admin_carlos',  'Carlos Ramírez',     'carlos@inmobiliaria.co', 'admin'),
    ('a0000000-0000-0000-0000-000000000002', 'agente_laura',   'Laura Mejía',        'laura@inmobiliaria.co',  'agent'),
    ('a0000000-0000-0000-0000-000000000003', 'analista_diego', 'Diego Ospina',       'diego@inmobiliaria.co',  'analyst');

-- ============================================================
-- NEIGHBORHOODS (Barrios de Medellín)
-- ============================================================
INSERT INTO neighborhoods (id, name, city, commune, geom) VALUES
    -- El Poblado (comuna 16) — centroid approx
    ('b0000000-0000-0000-0000-000000000001',
     'El Poblado', 'Medellín', 'Comuna 16',
     ST_SetSRID(ST_MakePolygon('LINESTRING(
        -75.5190 6.2000, -75.5050 6.2000, -75.5050 6.2130,
        -75.5190 6.2130, -75.5190 6.2000
     )'::geometry), 4326)),

    -- Laureles / Estadio (comuna 12)
    ('b0000000-0000-0000-0000-000000000002',
     'Laureles', 'Medellín', 'Comuna 12',
     ST_SetSRID(ST_MakePolygon('LINESTRING(
        -75.5940 6.2400, -75.5820 6.2400, -75.5820 6.2510,
        -75.5940 6.2510, -75.5940 6.2400
     )'::geometry), 4326)),

    -- Envigado (municipio separado, al sur)
    ('b0000000-0000-0000-0000-000000000003',
     'Envigado', 'Envigado', NULL,
     ST_SetSRID(ST_MakePolygon('LINESTRING(
        -75.5870 6.1720, -75.5750 6.1720, -75.5750 6.1820,
        -75.5870 6.1820, -75.5870 6.1720
     )'::geometry), 4326)),

    -- Sabaneta (municipio al sur de Envigado)
    ('b0000000-0000-0000-0000-000000000004',
     'Sabaneta', 'Sabaneta', NULL,
     ST_SetSRID(ST_MakePolygon('LINESTRING(
        -75.5900 6.1510, -75.5800 6.1510, -75.5800 6.1610,
        -75.5900 6.1610, -75.5900 6.1510
     )'::geometry), 4326)),

    -- Centro / La Candelaria (comuna 10)
    ('b0000000-0000-0000-0000-000000000005',
     'Centro', 'Medellín', 'Comuna 10',
     ST_SetSRID(ST_MakePolygon('LINESTRING(
        -75.5740 6.2500, -75.5650 6.2500, -75.5650 6.2580,
        -75.5740 6.2580, -75.5740 6.2500
     )'::geometry), 4326)),

    -- Belén (comuna 14)
    ('b0000000-0000-0000-0000-000000000006',
     'Belén', 'Medellín', 'Comuna 14',
     ST_SetSRID(ST_MakePolygon('LINESTRING(
        -75.6100 6.2350, -75.5980 6.2350, -75.5980 6.2470,
        -75.6100 6.2470, -75.6100 6.2350
     )'::geometry), 4326));

-- ============================================================
-- PROPERTIES — sample projects/properties
-- ============================================================
INSERT INTO properties (id, name, property_type, status, developer, address_full, neighborhood_id, area_m2, rooms, bathrooms, parking, year_built, geom, created_by) VALUES
    -- El Poblado
    ('c0000000-0000-0000-0000-000000000001',
     'Torre Atlas El Poblado', 'vivienda', 'en_venta', 'Constructora Central',
     'Cra 43A #1-50, El Poblado, Medellín',
     'b0000000-0000-0000-0000-000000000001', 85.00, 3, 2, 1, 2023,
     ST_SetSRID(ST_MakePoint(-75.5120, 6.2070), 4326),
     'a0000000-0000-0000-0000-000000000002'),

    ('c0000000-0000-0000-0000-000000000002',
     'Lote Campestre Llanogrande', 'lote', 'en_venta', NULL,
     'Vía Llanogrande, El Poblado, Medellín',
     'b0000000-0000-0000-0000-000000000001', 450.00, NULL, NULL, NULL, NULL,
     ST_SetSRID(ST_MakePoint(-75.5080, 6.2110), 4326),
     'a0000000-0000-0000-0000-000000000002'),

    -- Laureles
    ('c0000000-0000-0000-0000-000000000003',
     'Edificio Mirador Laureles', 'vivienda', 'en_desarrollo', 'Proyectos del Valle',
     'Cra 45 #68-20, Laureles, Medellín',
     'b0000000-0000-0000-0000-000000000002', 72.00, 2, 2, 1, NULL,
     ST_SetSRID(ST_MakePoint(-75.5880, 6.2450), 4326),
     'a0000000-0000-0000-0000-000000000002'),

    ('c0000000-0000-0000-0000-000000000004',
     'Local Comercial Parque Laureles', 'comercial', 'en_venta', NULL,
     'Cra 44 #70-15, Laureles, Medellín',
     'b0000000-0000-0000-0000-000000000002', 120.00, NULL, 2, 3, 2020,
     ST_SetSRID(ST_MakePoint(-75.5850, 6.2470), 4326),
     'a0000000-0000-0000-0000-000000000002'),

    -- Envigado
    ('c0000000-0000-0000-0000-000000000005',
     'Conjunto Residencial Envigado Verde', 'vivienda', 'vendido', 'Inmobiliaria Verde',
     'Cra 34 #37-80, Envigado',
     'b0000000-0000-0000-0000-000000000003', 65.00, 2, 1, 1, 2022,
     ST_SetSRID(ST_MakePoint(-75.5810, 6.1770), 4326),
     'a0000000-0000-0000-0000-000000000002'),

    -- Sabaneta
    ('c0000000-0000-0000-0000-000000000006',
     'Altos de Sabaneta', 'vivienda', 'en_venta', 'Constructora Sabaneta',
     'Cra 70 #33-50, Sabaneta',
     'b0000000-0000-0000-0000-000000000004', 95.00, 3, 2, 2, 2024,
     ST_SetSRID(ST_MakePoint(-75.5850, 6.1560), 4326),
     'a0000000-0000-0000-0000-000000000002'),

    -- Centro
    ('c0000000-0000-0000-0000-000000000007',
     'Oficina Centro Histórico', 'oficina', 'en_venta', NULL,
     'Cra 50 #52-30, Centro, Medellín',
     'b0000000-0000-0000-0000-000000000005', 55.00, NULL, 1, 1, 2019,
     ST_SetSRID(ST_MakePoint(-75.5700, 6.2540), 4326),
     'a0000000-0000-0000-0000-000000000002'),

    -- Belén
    ('c0000000-0000-0000-0000-000000000008',
     'Proyecto Belén del Río', 'vivienda', 'en_desarrollo', 'Grupo Constructor del Valle',
     'Cra 83 #37-40, Belén, Medellín',
     'b0000000-0000-0000-0000-000000000006', 78.00, 3, 2, 1, NULL,
     ST_SetSRID(ST_MakePoint(-75.6040, 6.2410), 4326),
     'a0000000-0000-0000-0000-000000000002');

-- ============================================================
-- PRICE OBSERVATIONS — realistic COP/m² values for Medellín
-- ============================================================
INSERT INTO price_observations (property_id, price_per_m2, currency, property_type, source, observed_date, created_by) VALUES
    -- El Poblado: ~5.5M-8M COP/m² (premium zone)
    ('c0000000-0000-0000-0000-000000000001', 6500000, 'COP', 'vivienda', 'agent',   '2025-01-15', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000001', 6750000, 'COP', 'vivienda', 'agent',   '2025-06-01', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000001', 7000000, 'COP', 'vivienda', 'web_scrape', '2026-01-10', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000002', 3200000, 'COP', 'lote',     'manual',  '2025-03-20', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000002', 3500000, 'COP', 'lote',     'manual',  '2026-02-15', 'a0000000-0000-0000-0000-000000000002'),

    -- Laureles: ~3.5M-5M COP/m² (consolidated, good value)
    ('c0000000-0000-0000-0000-000000000003', 4200000, 'COP', 'vivienda', 'agent',   '2025-02-01', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000003', 4500000, 'COP', 'vivienda', 'web_scrape', '2025-09-15', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000004', 5800000, 'COP', 'comercial', 'manual', '2025-05-10', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000004', 6100000, 'COP', 'comercial', 'manual', '2026-01-20', 'a0000000-0000-0000-0000-000000000002'),

    -- Envigado: ~3.8M-5.5M COP/m² (growing demand)
    ('c0000000-0000-0000-0000-000000000005', 4000000, 'COP', 'vivienda', 'agent',   '2024-06-01', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000005', 4300000, 'COP', 'vivienda', 'agent',   '2025-01-15', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000005', 4800000, 'COP', 'vivienda', 'web_scrape', '2026-01-05', 'a0000000-0000-0000-0000-000000000002'),

    -- Sabaneta: ~3M-4.5M COP/m² (emerging, more affordable)
    ('c0000000-0000-0000-0000-000000000006', 3200000, 'COP', 'vivienda', 'manual',  '2025-04-01', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000006', 3500000, 'COP', 'vivienda', 'web_scrape', '2025-11-01', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000006', 3800000, 'COP', 'vivienda', 'agent',   '2026-02-01', 'a0000000-0000-0000-0000-000000000002'),

    -- Centro: ~2.5M-4M COP/m² (historic, mixed use)
    ('c0000000-0000-0000-0000-000000000007', 3000000, 'COP', 'oficina',  'manual',  '2025-03-01', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000007', 3200000, 'COP', 'oficina',  'agent',   '2025-10-15', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000007', 3500000, 'COP', 'oficina',  'web_scrape', '2026-01-30', 'a0000000-0000-0000-0000-000000000002'),

    -- Belén: ~3.5M-5M COP/m² (developing, good access)
    ('c0000000-0000-0000-0000-000000000008', 3800000, 'COP', 'vivienda', 'agent',   '2025-07-01', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000008', 4100000, 'COP', 'vivienda', 'web_scrape', '2025-12-15', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000008', 4400000, 'COP', 'vivienda', 'agent',   '2026-03-01', 'a0000000-0000-0000-0000-000000000002');

-- ============================================================
-- TRANSACTIONS — sample completed sales
-- ============================================================
INSERT INTO transactions (property_id, transaction_type, transaction_date, price_total, price_per_m2, currency, area_m2, buyer_name, seller_name, broker_name, created_by) VALUES
    ('c0000000-0000-0000-0000-000000000005', 'venta', '2025-06-15', 273000000, 4200000, 'COP', 65.00,
     'María Fernanda López', 'Inmobiliaria Verde', 'Laura Mejía', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000001', 'venta', '2025-09-20', 573750000, 6750000, 'COP', 85.00,
     'Andrés Felipe Gómez', 'Constructora Central', 'Laura Mejía', 'a0000000-0000-0000-0000-000000000002'),
    ('c0000000-0000-0000-0000-000000000003', 'venta', '2026-01-10', 324000000, 4500000, 'COP', 72.00,
     'Santiago Restrepo', 'Proyectos del Valle', NULL, 'a0000000-0000-0000-0000-000000000002');

-- ============================================================
-- Verify seed data counts
-- ============================================================
DO $$
DECLARE
    v_users INT;
    v_neighborhoods INT;
    v_properties INT;
    v_prices INT;
    v_transactions INT;
BEGIN
    SELECT COUNT(*) INTO v_users FROM users;
    SELECT COUNT(*) INTO v_neighborhoods FROM neighborhoods;
    SELECT COUNT(*) INTO v_properties FROM properties;
    SELECT COUNT(*) INTO v_prices FROM price_observations;
    SELECT COUNT(*) INTO v_transactions FROM transactions;

    RAISE NOTICE 'Seed data loaded: % users, % neighborhoods, % properties, % price observations, % transactions',
        v_users, v_neighborhoods, v_properties, v_prices, v_transactions;
END $$;

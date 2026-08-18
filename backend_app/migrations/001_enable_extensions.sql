-- Migration 001: Enable required PostgreSQL extensions
-- Run as superuser or a user with CREATE privilege

-- PostGIS for geospatial data types and functions
CREATE EXTENSION IF NOT EXISTS postgis;

-- UUID extension for generating unique IDs
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Confirm installation
DO $$
BEGIN
  RAISE NOTICE 'Extensions enabled: postgis %, uuid-ossp',
    postgis_version(),
    (SELECT extversion FROM pg_extension WHERE extname = 'uuid-ossp');
END $$;

-- =====================================================
-- BIKESHARE DATABASE ACCESS CONTROL
-- =====================================================

-- 1. Create application roles if they don't exist.

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT FROM pg_catalog.pg_roles
        WHERE rolname = 'bikeshare_etl'
    ) THEN
        CREATE ROLE bikeshare_etl LOGIN;
    END IF;

    IF NOT EXISTS (
        SELECT FROM pg_catalog.pg_roles
        WHERE rolname = 'bikeshare_bi'
    ) THEN
        CREATE ROLE bikeshare_bi LOGIN;
    END IF;
END
$$;


-- 2. Database connection permissions.

GRANT CONNECT ON DATABASE bikeshare
TO bikeshare_etl, bikeshare_bi;


-- 3. Schema permissions.

GRANT USAGE ON SCHEMA staging
TO bikeshare_etl;

GRANT USAGE ON SCHEMA analytics
TO bikeshare_etl, bikeshare_bi;


-- 4. Remove excessive ETL privileges.

REVOKE ALL PRIVILEGES
ON ALL TABLES IN SCHEMA staging
FROM bikeshare_etl;

REVOKE ALL PRIVILEGES
ON ALL TABLES IN SCHEMA analytics
FROM bikeshare_etl;


-- 5. Grant ETL access to staging table.

GRANT SELECT, INSERT, TRUNCATE
ON TABLE staging.hourly_rentals_raw
TO bikeshare_etl;


-- 6. Grant ETL access to analytics fact table.

GRANT SELECT, INSERT, TRUNCATE
ON TABLE analytics.hourly_rentals
TO bikeshare_etl;


-- 7. Remove excessive BI privileges.

REVOKE ALL PRIVILEGES
ON ALL TABLES IN SCHEMA analytics
FROM bikeshare_bi;


-- 8. Grant read-only access to analytics.

GRANT SELECT
ON ALL TABLES IN SCHEMA analytics
TO bikeshare_bi;
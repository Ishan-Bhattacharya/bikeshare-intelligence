BEGIN;

GRANT SELECT, INSERT
ON analytics.demand_forecasts
TO bikeshare_etl;

GRANT SELECT
ON analytics.demand_forecasts
TO bikeshare_bi;

COMMIT;
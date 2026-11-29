BEGIN;

CREATE TABLE IF NOT EXISTS analytics.forecast_execution (
    execution_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    forecast_origin TIMESTAMP NOT NULL,
    model_version VARCHAR(20) NOT NULL,
    status VARCHAR(10) NOT NULL,
    inserted_records INTEGER NOT NULL,
    duration_seconds DOUBLE PRECISION NOT NULL,
    error TEXT,

    CONSTRAINT chk_execution_status
        CHECK (status IN ('success', 'failed')),

    CONSTRAINT chk_inserted_records
        CHECK (inserted_records BETWEEN 0 AND 24),

    CONSTRAINT chk_execution_duration
        CHECK (
            duration_seconds >= 0
            AND duration_seconds < 'Infinity'::DOUBLE PRECISION
        ),

    CONSTRAINT uq_forecast_execution
        UNIQUE (forecast_origin, model_version)
);

GRANT SELECT, INSERT
ON analytics.forecast_execution
TO bikeshare_etl;

GRANT SELECT
ON analytics.forecast_execution
TO bikeshare_bi;

COMMIT;
BEGIN;

CREATE TABLE IF NOT EXISTS analytics.demand_forecasts (
    forecast_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    forecast_origin TIMESTAMP NOT NULL,
    forecast_timestamp TIMESTAMP NOT NULL,
    predicted_cnt DOUBLE PRECISION NOT NULL,
    model_version VARCHAR(20) NOT NULL,
    generated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    run_id UUID NOT NULL,

    CONSTRAINT uq_demand_forecast
        UNIQUE (
            forecast_origin,
            forecast_timestamp,
            model_version
        ),

    CONSTRAINT chk_predicted_cnt
        CHECK (
            predicted_cnt >= 0
            AND predicted_cnt < 'Infinity'::DOUBLE PRECISION
        ),

    CONSTRAINT chk_forecast_horizon
        CHECK (
            forecast_timestamp > forecast_origin
            AND forecast_timestamp <=
                forecast_origin + INTERVAL '24 hours'
        ),

    CONSTRAINT chk_forecast_origin
        CHECK (
            forecast_origin::TIME = TIME '23:00:00'
        ),

    CONSTRAINT chk_forecast_hourly
        CHECK (
            forecast_timestamp =
                DATE_TRUNC('hour', forecast_timestamp)
        )
);

CREATE INDEX IF NOT EXISTS idx_forecast_timestamp
ON analytics.demand_forecasts (forecast_timestamp);

CREATE INDEX IF NOT EXISTS idx_forecast_run_id
ON analytics.demand_forecasts (run_id);

COMMIT;

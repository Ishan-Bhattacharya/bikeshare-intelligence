CREATE OR REPLACE VIEW analytics.forecast_performance AS
SELECT
    f.forecast_id,
    f.forecast_origin,
    f.forecast_timestamp,
    f.model_version,
    f.run_id,
    f.generated_at,
    f.predicted_cnt,
    h.cnt AS actual_cnt,

    h.cnt - f.predicted_cnt AS residual,

    ABS(h.cnt - f.predicted_cnt) AS absolute_error,

    POWER(h.cnt - f.predicted_cnt, 2) AS squared_error,

    CASE
        WHEN h.cnt IS NULL THEN NULL
        WHEN ABS(h.cnt) + ABS(f.predicted_cnt) = 0 THEN 0
        ELSE
            200.0 * ABS(h.cnt - f.predicted_cnt)
            / (ABS(h.cnt) + ABS(f.predicted_cnt))
    END AS smape,

    CASE
        WHEN h.cnt IS NULL THEN FALSE
        ELSE TRUE
    END AS actual_available

FROM analytics.demand_forecasts AS f

LEFT JOIN analytics.hourly_rentals AS h
    ON f.forecast_timestamp = h.timestamp;


GRANT SELECT
ON analytics.forecast_performance
TO bikeshare_bi;

CREATE OR REPLACE VIEW analytics.forecast_daily_metrics AS
SELECT
    forecast_origin,
    forecast_timestamp::DATE AS forecast_date,
    model_version,

    COUNT(*) AS total_predictions,
    COUNT(actual_cnt) AS evaluated_predictions,

    COUNT(*) - COUNT(actual_cnt)
        AS unavailable_actuals,

    ROUND(
        100.0 * COUNT(actual_cnt) / COUNT(*), 2
    ) AS actual_coverage_pct,

    AVG(absolute_error) AS mae,

    SQRT(AVG(squared_error)) AS rmse,

    AVG(smape) AS smape,

    AVG(residual) AS bias,

    SUM(predicted_cnt) AS total_predicted_demand,

    SUM(actual_cnt) AS total_actual_demand,

    SUM(predicted_cnt) FILTER (
        WHERE actual_available
    ) AS matched_predicted_demand

FROM analytics.forecast_performance

GROUP BY
    forecast_origin,
    forecast_timestamp::DATE,
    model_version;

GRANT SELECT
ON analytics.forecast_daily_metrics
TO bikeshare_bi;
# Database Setup and Deployment

## Overview

BikeShare Intelligence uses PostgreSQL as the centralized data store for historical rental observations, business analytics, demand forecasts, model evaluation and historical execution monitoring.

The database architecture emphasizes data integrity, transactional operations, reproducibility and least-privilege access.

## Database Architecture

The project uses two dedicated schemas:

- `staging`: Stores incoming transformed records from the Python ETL pipeline.
- `analytics`: Stores validated historical data, analytical views, demand forecasts and monitoring records.

```mermaid
flowchart TD
    A[Python ETL Pipeline] --> B[staging.hourly_rentals_raw]
    B --> C[analytics.hourly_rentals]
    C --> D[Business Analytics Views]
    C --> E[Forecast Inference Pipeline]
    E --> F[analytics.demand_forecasts]
    C --> G[analytics.forecast_performance]
    F --> G
    G --> H[analytics.forecast_daily_metrics]
    I[Historical Replay Summary] --> J[analytics.forecast_execution]
    D --> K[Power BI]
    C --> K
    G --> K
    H --> K
    J --> K
```

## Database Objects

### Staging Schema

| Object | Type | Responsibility |
|---|---|---|
| `staging.hourly_rentals_raw` | Table | Incoming transformed rental observations |

### Analytics Schema

| Object | Type | Responsibility |
|---|---|---|
| `analytics.hourly_rentals` | Table | Validated historical rental observations |
| `analytics.demand_by_hour` | View | Hourly demand analysis |
| `analytics.weekday_weekend_demand` | View | Weekday and weekend demand comparison |
| `analytics.customer_kpis` | View | Customer-segment metrics |
| `analytics.seasonal_demand` | View | Seasonal demand analysis |
| `analytics.weather_analysis` | View | Weather-related demand analysis |
| `analytics.demand_forecasts` | Table | Persisted hourly demand forecasts |
| `analytics.forecast_performance` | View | Hourly actual-versus-predicted evaluation |
| `analytics.forecast_daily_metrics` | View | Daily forecast performance summaries |
| `analytics.forecast_execution` | Table | Historical replay execution records |

## Deployment Scripts

| File | Purpose |
|---|---|
| `01_schema.sql` | Creates schemas, historical tables, constraints and analytical views |
| `02_permissions.sql` | Configures ETL and BI database access |
| `03_forecast_schema.sql` | Creates forecast storage and integrity constraints |
| `04_forecast_permissions.sql` | Configures forecasting permissions |
| `05_forecast_monitoring.sql` | Creates forecast evaluation and monitoring views |
| `06_forecast_execution.sql` | Creates historical replay execution storage and permissions |

## Database Roles

| Role | Responsibility |
|---|---|
| Administrative account | Database administration, schema deployment and permission management |
| `bikeshare_etl` | Historical data ingestion, transactional promotion, forecast persistence and execution-record ingestion |
| `bikeshare_bi` | Read-only access to authorized analytics tables and views |

The original deployment uses `globalrex` as an administrative account.

Other installations may use a different appropriately privileged administrative account.

Administrative access is not required for normal ETL, inference or business intelligence operations.

Passwords must be configured separately and must never be committed to version control.

## Deployment Instructions

### 1. Create the Database

Using an administrative account:

```bash
createdb -U postgres bikeshare
```

For Ubuntu installations using local peer authentication:

```bash
sudo -u postgres createdb bikeshare
```

Skip this step if the database already exists.

### 2. Execute the Deployment Scripts

From the project root, execute the scripts in numerical order.

```bash
for script in \
    sql/01_schema.sql \
    sql/02_permissions.sql \
    sql/03_forecast_schema.sql \
    sql/04_forecast_permissions.sql \
    sql/05_forecast_monitoring.sql \
    sql/06_forecast_execution.sql
do
    sudo -u postgres psql \
        -d bikeshare \
        -v ON_ERROR_STOP=1 \
        -f - < "$script" || exit 1
done
```

The example assumes an Ubuntu deployment with local PostgreSQL peer authentication.

For other environments, use `psql` with the appropriate administrative account and connection configuration.

If a schema restoration script references an existing database owner, ensure that the corresponding role exists or adapt the ownership configuration before restoration.

The deployment scripts are intended to be applied in the specified order. Do not assume that every migration can be safely reapplied to an existing database.

### 3. Configure Application Role Passwords

Open PostgreSQL:

```bash
sudo -u postgres psql -d bikeshare
```

Configure passwords:

```text
\password bikeshare_etl
\password bikeshare_bi
\q
```

### 4. Configure the Application Environment

Create a `.env` file using the repository's `.env.example` template.

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=bikeshare
DB_USER=bikeshare_etl
DB_PASSWORD=your_etl_password
DB_SSLMODE=require
```

Configure SSL according to the deployment environment.

The ETL role is used by the Python data ingestion and forecasting pipelines.

The BI role is used by Power BI.

### 5. Load Historical Data

From the project root:

```bash
python -m src.main
```

The pipeline loads transformed records into the staging schema and promotes validated records into the analytics schema transactionally.

### 6. Generate Demand Forecasts

```bash
python -m src.run_forecast
```

The forecasting pipeline reads historical observations and stores validated predictions in `analytics.demand_forecasts`.

### 7. Execute Historical Replay

```bash
python -m src.replay_forecast
```

Historical replay simulates forecasting across the configured historical evaluation period.

The replay summary is exported to:

```text
reports/forecast_replay_summary.csv
```

### 8. Load Historical Execution Records

The execution summary is stored separately from hourly forecasts.

After creating `analytics.forecast_execution`, load the replay summary using the ETL database connection.

From a Python session running at the project root:

```python
import pandas as pd
from src.database import get_database_engine

execution_df = pd.read_csv(
    "reports/forecast_replay_summary.csv"
)

execution_df["forecast_origin"] = pd.to_datetime(
    execution_df["forecast_origin"]
)

execution_df["model_version"] = "1.0.0"

engine = get_database_engine()

try:
    with engine.begin() as connection:
        inserted = execution_df.to_sql(
            name="forecast_execution",
            con=connection,
            schema="analytics",
            if_exists="append",
            index=False
        )

    print(f"Inserted records: {inserted}")

finally:
    engine.dispose()
```

This is a one-time ingestion procedure for the historical replay snapshot.

The uniqueness constraint prevents duplicate records for the same forecast origin and model version.

Repeated ingestion of the same snapshot may raise a uniqueness violation. The procedure is not an automated upsert.

Use the original replay summary when reproducing the published monitoring results. Replaying forecasts against an already populated database can produce different insertion statistics.

## Forecast Storage

The `analytics.demand_forecasts` table stores:

- Forecast identifier.
- Forecast origin.
- Forecast target timestamp.
- Predicted rental count.
- Model version.
- Generation timestamp.
- Run identifier.

The database enforces forecast integrity through constraints covering:

- Non-negative and finite predicted demand.
- Valid forecast origins.
- Valid hourly forecast timestamps.
- Forecast horizon restrictions.
- Unique origin, target timestamp and model-version combinations.

The Python forecast repository validates forecast completeness and performs transactional insertion.

Existing forecasts are protected against duplicate insertion.

## Forecast Performance Monitoring

### Hourly Monitoring

The `analytics.forecast_performance` view joins persisted forecasts with historical actual observations.

The view provides:

- Predicted rental count.
- Actual rental count.
- Residual.
- Absolute error.
- Squared error.
- Symmetric percentage error.
- Actual-data availability.

Residual is defined as:

```text
Residual = Actual demand - Predicted demand
```

Missing actual observations are retained as unavailable evaluation records rather than treated as zero demand.

### Daily Monitoring

The `analytics.forecast_daily_metrics` view aggregates hourly forecast performance into daily summaries.

Available metrics include:

- Prediction count.
- Evaluated prediction count.
- Actual-data coverage.
- Mean Absolute Error.
- Root Mean Squared Error.
- Symmetric Mean Absolute Percentage Error.
- Forecast bias.
- Actual and predicted demand totals.

### Execution Monitoring

The `analytics.forecast_execution` table stores historical replay execution records, including:

- Execution identifier.
- Forecast origin.
- Model version.
- Execution status.
- Inserted forecast count.
- Execution duration.
- Error information.

This table represents historical replay telemetry.

It is not currently populated automatically by every scheduled production inference execution.

## Database Validation

### Verify Historical Data

```sql
SELECT
    COUNT(*) AS total_records,
    SUM(cnt) AS total_rentals
FROM analytics.hourly_rentals;
```

Expected results for the complete historical dataset:

| Metric | Value |
|---|---:|
| Total records | 17,379 |
| Total rentals | 3,292,679 |

### Verify Forecast Storage

```sql
SELECT
    model_version,
    COUNT(*) AS predictions,
    COUNT(DISTINCT run_id) AS persisted_runs
FROM analytics.demand_forecasts
GROUP BY model_version;
```

The results depend on which forecast origins have been executed.

The completed reference deployment contains 2,064 predictions, including the historical replay and the additional next-day forecast.

### Verify Historical Execution Records

```sql
SELECT
    status,
    COUNT(*) AS total_runs,
    SUM(inserted_records) AS inserted_records,
    ROUND(
        AVG(duration_seconds)::numeric * 1000,
        2
    ) AS avg_duration_ms
FROM analytics.forecast_execution
GROUP BY status;
```

Expected results for the original replay snapshot:

| Status | Runs | Inserted predictions |
|---|---:|---:|
| Success | 85 | 2,040 |
| Failed | 7 | 0 |

### Verify BI Permissions

Connect using the read-only BI role:

```bash
psql -h localhost -U bikeshare_bi -d bikeshare
```

Execute:

```sql
SELECT COUNT(*)
FROM analytics.forecast_execution;
```

Expected result for the original replay snapshot:

```text
92
```

The BI role should have read access to the authorized analytics objects without requiring administrative or staging write permissions.

## Power BI Integration

Power BI retrieves historical and forecasting data directly from PostgreSQL.

The reporting layer uses:

- Historical rental observations.
- Analytical business views.
- Hourly forecast performance.
- Daily forecast metrics.
- Historical execution records.

The dashboard connects using the `bikeshare_bi` role.

For Power BI Service deployment, configure an on-premises data gateway with the same PostgreSQL server and database configuration used by the semantic model.

The PostgreSQL server and gateway host must remain available during scheduled refresh operations.

## Security Configuration

The database deployment follows least-privilege principles.

- Administrative operations use a dedicated privileged account.
- ETL operations use a restricted application role.
- Power BI uses a read-only reporting role.
- Credentials are stored outside source code.
- Remote connections are controlled through PostgreSQL host-based authentication.
- SSL is configured according to the deployment environment.
- Network access should be restricted to authorized hosts.
- PostgreSQL should not be exposed directly to the public internet.

If remote administrative access is denied, execute schema migrations locally on the database server rather than weakening authentication rules.

## Data Refresh and Persistence

The ETL pipeline refreshes historical staging and analytics records transactionally.

Analytical views remain available after historical data refreshes.

Forecasts are persisted separately and protected against duplicate insertion.

Monitoring views calculate performance against available historical actual observations.

Historical replay execution records are stored as a separate snapshot.

Power BI retrieves the latest available database contents during manual or scheduled semantic model refresh.

## Operational Limitations

- The current database contains a historical dataset rather than a live rental feed.
- Forecasting is executed locally.
- Historical replay execution records are not continuous production telemetry.
- Some forecasts cannot be generated because required historical observations are unavailable.
- Cloud reporting depends on gateway and database availability.
- Model retraining, automated drift detection and continuous execution monitoring remain future enhancements.
# Database Setup and Deployment

## Database Architecture

The project uses PostgreSQL with two dedicated schemas:

- `staging`: Stores incoming transformed records from the Python ETL pipeline.
- `analytics`: Stores validated analytical data and reusable SQL views.

## Database Objects

### Staging

- `staging.hourly_rentals_raw`

### Analytics

- `analytics.hourly_rentals`
- `analytics.demand_by_hour`
- `analytics.weekday_weekend_demand`
- `analytics.customer_kpis`
- `analytics.seasonal_demand`
- `analytics.weather_analysis`

## Deployment Scripts

| File | Purpose |
|---|---|
| `01_schema.sql` | Creates schemas, tables, constraints and analytical views. |
| `02_permissions.sql` | Configures ETL and BI database access. |

## Deployment Order

1. Create a PostgreSQL database named `bikeshare`.
2. Restore the database structure using `01_schema.sql`.
3. Execute `02_permissions.sql` using an administrative account.
4. Configure database credentials in the project's `.env` file.
5. Execute the Python ETL pipeline:

   `python -m src.main`

## Database Roles

| Role | Responsibility |
|---|---|
| `globalrex` | Database administration and ownership. |
| `bikeshare_etl` | Loads staging data and promotes validated records into analytics. |
| `bikeshare_bi` | Read-only access for Power BI reporting. |

Passwords are configured separately and must never be committed to version control.

## Data Refresh

The Python ETL pipeline refreshes the staging and analytics tables transactionally.

Analytical SQL views reference the analytics fact table and remain available after data refreshes.

Power BI uses the analytics schema as its reporting source.
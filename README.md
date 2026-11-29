# BikeShare Intelligence

An end-to-end data engineering, business intelligence and machine learning project for analyzing hourly bike rental demand, understanding customer behavior, forecasting future demand and monitoring predictive performance.

The system integrates automated Python pipelines, PostgreSQL, machine learning, interactive Power BI dashboards and hybrid cloud deployment.

## Project Highlights

| Metric | Result |
|---|---:|
| Historical hourly records | 17,379 |
| Total historical rentals | 3,292,679 |
| Forecast horizon | 24 hours |
| Test-set MAE improvement over seasonal baseline | 24.18% |
| Test-set RMSE improvement | 25.68% |
| Historical replay success rate | 92.39% |
| Evaluated historical predictions | 2,013 |
| Cloud dashboard deployment | Completed |
| Scheduled cloud refresh | Operational |

## Business Problem

Bike rental demand fluctuates throughout the day and across weekdays, weekends, seasons and weather conditions.

Without a consolidated analytical and forecasting system, management may struggle to identify demand patterns, understand customer segments, anticipate demand fluctuations and make evidence-based operational decisions.

BikeShare Intelligence addresses this problem through an integrated system that transforms raw rental records into validated analytical data, actionable business insights and hourly demand forecasts.

## Project Objectives

- Identify peak and off-peak rental periods.
- Analyze weekday and weekend demand patterns.
- Understand registered and casual customer behavior.
- Evaluate seasonal and weather-related demand variations.
- Develop a reusable and validated ETL pipeline.
- Implement secure relational data storage.
- Build interactive executive and operational dashboards.
- Forecast hourly rental demand for the next 24 hours.
- Evaluate forecasting performance against seasonal baselines.
- Automate forecast generation and persistence.
- Monitor prediction accuracy and historical execution reliability.
- Deploy the reporting layer to the cloud with scheduled refresh.

## System Architecture

The project follows a modular architecture that separates data ingestion, transformation, storage, machine learning, monitoring and business intelligence.

```mermaid
flowchart TD
    A[UCI Bike Sharing Dataset] --> B[Python ETL Pipeline]
    B --> C[Extraction and Cleaning]
    C --> D[Feature Transformation]
    D --> E[Data Validation]
    E --> F[CSV and Parquet Exports]
    E --> G[PostgreSQL Staging Schema]
    G --> H[PostgreSQL Analytics Schema]
    H --> I[Business Analytics Views]
    H --> J[Forecast Feature Generation]
    K[Trained ML Model] --> L[Forecast Inference]
    J --> L
    M[Cron Scheduler] --> L
    L --> N[Forecast Repository]
    N --> O[Demand Forecasts]
    O --> P[Performance Monitoring Views]
    H --> P
    Q[Historical Replay] --> R[Execution Records]
    I --> S[Power BI Semantic Model]
    H --> S
    P --> S
    R --> S
    S --> T[On-premises Data Gateway]
    T --> U[Power BI Service]
```

The Python pipelines and PostgreSQL database operate locally, while Power BI Service provides cloud-hosted reporting through an on-premises data gateway.

## Dataset

**Source:** UCI Machine Learning Repository, Bike Sharing Dataset.

The project uses the hourly rental dataset (`hour.csv`).

| Attribute | Value |
|---|---|
| Observed records | 17,379 |
| Original features | 17 |
| Expected hourly timestamps | 17,544 |
| Missing hourly timestamps | 165 |
| Time period | January 2011 – December 2012 |
| Granularity | Hourly |
| Target audience | Executive and operations management |

### Key Data Attributes

| Attribute | Description |
|---|---|
| `dteday` | Calendar date |
| `hr` | Hour of the day |
| `season` | Season category |
| `weathersit` | Weather category |
| `temp` | Normalized temperature |
| `hum` | Normalized humidity |
| `windspeed` | Normalized wind speed |
| `casual` | Casual rental count |
| `registered` | Registered rental count |
| `cnt` | Total rental count |

## Data Engineering

### Data Profiling and Preparation

The preprocessing workflow includes:

- Missing-value and schema validation.
- Duplicate record and timestamp checks.
- Date and timestamp conversion.
- Rental-total consistency validation.
- Statistical outlier investigation.
- Calendar feature engineering.
- Weather and season category mapping.
- Conversion of normalized weather variables into interpretable units.

A total of 505 statistical outliers were identified. These observations were retained because unusual rental counts were considered plausible demand observations rather than confirmed data errors.

### Automated ETL Pipeline

The Python ETL pipeline performs eight major stages:

1. Raw data extraction.
2. Data cleaning.
3. Feature transformation.
4. Data validation.
5. CSV and Parquet export.
6. PostgreSQL staging load.
7. Transactional promotion into the analytics schema.
8. Database integrity verification.

The pipeline is organized into independent Python modules with centralized configuration, logging and automated testing.

### Database Architecture

PostgreSQL provides centralized storage for historical data, analytical views, forecasts and monitoring records.

Two dedicated schemas separate incoming records from validated analytical data:

- `staging`: Incoming transformed rental records.
- `analytics`: Validated historical records, analytical views, forecasts and monitoring data.

Database constraints enforce record uniqueness, rental-total consistency, valid hourly timestamps and forecast integrity.

Separate database roles implement least-privilege access for administration, ETL operations and business intelligence.

See [Database Setup and Deployment](sql/README.md) for additional details.

## Key Business Findings

| Area | Finding |
|---|---|
| Overall demand | 3,292,679 total rentals |
| Average hourly demand | Approximately 189.46 rentals per observed hour |
| Customer composition | Registered rentals account for 81.17% of total rentals |
| Peak demand | 17:00 |
| Lowest demand | 04:00 |
| Seasonal demand | Fall has the highest average hourly demand |
| Weather | Clear weather has higher average demand than light rain or snow |
| Customer behavior | Casual rental share increases substantially on weekends |
| Weekday/weekend demand | Average weekend demand is approximately 95.89% of weekday demand |

### Business Implications

- Evening demand peaks suggest the importance of operational readiness before commuting hours.
- Registered rentals dominate overall usage, making registered-user service quality important.
- Higher casual rental participation on weekends suggests opportunities for targeted engagement.
- Seasonal demand differences can inform capacity planning.
- Weather-related demand variations can support operational planning.

These findings describe historical associations and do not establish causal relationships.

## Business Intelligence

The Power BI reporting layer provides historical business analysis, demand forecasting and model performance monitoring.

### Historical Analytics

The historical reporting layer includes:

- Executive overview.
- Hourly demand and operations analysis.
- Customer behavior analysis.
- Seasonal and weather analysis.
- Detailed drill-through reports.

### Demand Forecasting

The forecasting dashboard provides:

- Predicted daily rental demand.
- Peak predicted hourly demand.
- Forecast peak hour.
- Average predicted hourly demand.
- Hourly demand forecast visualization.
- Demand distribution by period of the day.
- Dynamic operational insights.

### Model Monitoring

The monitoring dashboard provides:

- Mean Absolute Error (MAE).
- Root Mean Squared Error (RMSE).
- Symmetric Mean Absolute Percentage Error (sMAPE).
- Forecast bias.
- Actual versus predicted demand.
- Daily and hourly forecasting error.
- Actual-data availability.
- Historical replay success rate.
- Forecast generation coverage.
- Historical execution duration and failure analysis.

### Semantic Data Model

The reporting architecture uses a fact constellation model with shared dimensions.

| Dimension | Responsibility |
|---|---|
| `DimDate` | Calendar attributes and date filtering |
| `DimHour` | Hourly and day-period analysis |
| `DimWeather` | Historical weather analysis |

| Fact table | Responsibility |
|---|---|
| `FactHourlyRentals` | Historical rental observations |
| `FactForecastPerformance` | Hourly forecasts and evaluation metrics |
| `FactForecastDailyMetrics` | Daily forecasting summaries |
| `FactForecastExecution` | Historical replay execution records |

Shared dimensions support consistent filtering across relevant historical and forecasting tables.

Power Query handles data preparation and DAX provides dynamic analytical measures.

## Machine Learning and Demand Forecasting

### Forecasting Objective

The forecasting system predicts rental demand for the next 24 hours using historical observations available at a daily forecast origin of 23:00.

The prediction target is the total hourly rental count.

### Time-Series Investigation

The hourly dataset was reconstructed against a complete chronological hourly index.

| Data quality metric | Result |
|---|---:|
| Expected hourly timestamps | 17,544 |
| Observed timestamps | 17,379 |
| Missing timestamps | 165 |
| Missing timestamp percentage | 0.94% |
| Contiguous missing blocks | 75 |
| Longest missing block | 36 hours |

Missing observations were investigated as contiguous temporal blocks rather than treated as independent missing values.

Missing target observations were not automatically replaced with zero. Long missing intervals were not fabricated through unrestricted interpolation.

The forecasting pipeline permits limited interpolation of isolated historical gaps when suitable neighboring observations are available. Forecasts requiring unavailable historical features are rejected.

### Chronological Data Splitting

| Partition | Period | Calendar hours |
|---|---|---:|
| Training | January 2011 – June 2012 | 13,128 |
| Validation | July 2012 – September 2012 | 2,208 |
| Testing | October 2012 – December 2012 | 2,208 |

Chronological splitting preserves temporal ordering and reduces the risk of future information leaking into model development.

### Feature Engineering

The final model uses 15 features.

| Feature category | Features |
|---|---|
| Calendar | Hour, day of week, month, day of year, weekend indicator |
| Cyclical | Sine and cosine encodings of hour, weekday and month |
| Historical demand | Lagged demand at 24, 48, 168 and 336 hours |

Cyclical encoding represents recurring temporal patterns, while lagged demand captures historical daily and weekly behavior.

Future actual weather conditions and contemporaneous customer rental counts are excluded from the forecasting inputs.

### Model Selection

The final model is a `HistGradientBoostingRegressor` implemented using scikit-learn.

The model was selected through baseline comparison, chronological validation and demand-weighting experiments.

Higher-demand observations received additional training weights to improve performance during operationally important demand periods.

The final model was retrained using the training and validation partitions before evaluation on the held-out test period.

### Model Evaluation

The final model was compared against a seasonal-naive baseline that predicts demand using the corresponding hour from the previous week.

Both models were evaluated on the same 2,035 usable test observations.

| Metric | Seasonal-naive baseline | Final ML model | Improvement |
|---|---:|---:|---:|
| MAE | 69.19 | 52.46 | 24.18% |
| RMSE | 114.70 | 85.25 | 25.68% |
| sMAPE | 40.01% | 35.06% | 12.37% |

The final model outperformed the seasonal-naive baseline across all three evaluation metrics.

The model achieved approximately 92.16% usable coverage of the complete test-period hourly index.

Forecasting errors remain higher during some peak-demand periods, holidays and unusual demand conditions.

### Model Serialization

The trained model and associated metadata are stored in:

- `models/bikeshare_hgb_24h.joblib`
- `models/bikeshare_hgb_24h_metadata.json`

The model bundle contains the trained estimator, expected feature configuration, forecast horizon and prediction postprocessing configuration.

The metadata records model version, training configuration and evaluation information.

## Automated Forecasting Pipeline

The forecasting pipeline is implemented independently of the exploratory notebooks.

Its workflow includes:

1. Retrieve historical rental observations from PostgreSQL.
2. Validate chronological data integrity.
3. Identify the forecast origin.
4. Load the trained model and metadata.
5. Construct features for the next 24 hours.
6. Generate and validate demand predictions.
7. Persist forecasts in PostgreSQL.
8. Export predictions to CSV.

Negative predictions are clipped to zero.

Database uniqueness constraints and conflict handling prevent duplicate forecasts for the same origin, target timestamp and model version.

The forecast repository performs transactional insertion and validates forecast completeness.

### Forecast Automation

The inference pipeline is executable through:

```bash
python -m src.run_forecast
```

Cron is used on Ubuntu to schedule forecast execution using the project's dedicated Python virtual environment.

An example daily schedule is:

```cron
5 23 * * * cd /path/to/bikeshare-intelligence && /path/to/bikeshare-intelligence/.venv/bin/python -m src.run_forecast >> /path/to/bikeshare-intelligence/logs/cron_forecast.log 2>&1
```

Create the log directory before enabling this schedule and replace the example paths with the actual project location.

Because the current dataset is historical and static, repeated execution demonstrates automation and duplicate prevention rather than continuously advancing live forecasts.

## Historical Replay and Model Monitoring

Historical replay simulates daily forecasting operations across the held-out test period.

Each replay execution generates forecasts using historical information available at its respective forecast origin.

### Historical Replay Results

| Metric | Result |
|---|---:|
| Total scheduled replay runs | 92 |
| Successful runs | 85 |
| Failed runs | 7 |
| Replay success rate | 92.39% |
| Persisted replay predictions | 2,040 |
| Average replay execution duration | Approximately 55.3 ms |

The seven failed executions were associated with unavailable historical observations arising from a prolonged missing-data interval.

These failures demonstrate the forecasting pipeline's data-quality safeguards rather than silently generating predictions from invalid inputs.

### Historical Forecast Performance

| Metric | Result |
|---|---:|
| Persisted historical replay predictions | 2,040 |
| Evaluated predictions | 2,013 |
| Predictions without actual observations | 27 |
| Actual-data coverage | 98.68% |
| MAE | 52.36 |
| RMSE | 85.46 |
| sMAPE | 35.82% |
| Forecast bias | -0.71 |

Forecast bias is calculated as actual demand minus predicted demand.

Historical replay metrics and notebook test-set metrics use different evaluated observation sets and should not be interpreted as directly interchangeable.

### Monitoring Architecture

PostgreSQL monitoring views join persisted forecasts with actual rental observations to calculate:

- Residuals.
- Absolute errors.
- Squared errors.
- Symmetric percentage errors.
- Actual-data availability.
- Daily performance summaries.

Historical execution records are stored separately in PostgreSQL.

Power BI retrieves monitoring data directly from PostgreSQL, eliminating its dependency on local replay CSV files.

Execution monitoring currently represents historical replay telemetry rather than a continuously updated production execution log.

## Cloud Deployment

The project implements a hybrid cloud reporting architecture.

| Component | Deployment |
|---|---|
| ETL pipeline | Local Python environment |
| PostgreSQL | Ubuntu server |
| ML inference | Ubuntu server |
| Forecast scheduling | Cron |
| Dashboard development | Power BI Desktop |
| Gateway | On-premises Data Gateway |
| Cloud reporting | Power BI Service |
| Scheduled semantic model refresh | Configured and verified |

The on-premises data gateway connects Power BI Service to the privately hosted PostgreSQL database.

The database is not exposed directly to the public internet.

Manual and scheduled semantic model refreshes have been successfully verified.

The database server and gateway host must remain available during scheduled refresh operations.

## Security and Reliability

The project incorporates:

- Environment-based credential management.
- Separate administrative, ETL and BI database roles.
- Least-privilege database permissions.
- PostgreSQL host-based access restrictions.
- Configurable SSL database connectivity.
- Transactional data loading.
- Database-level integrity constraints.
- Duplicate forecast prevention.
- Automated regression testing.
- Pipeline logging and exception handling.

Sensitive environment files, raw datasets, generated logs and virtual environments are excluded from version control.

Only trusted serialized model artifacts should be loaded using joblib.

## Technology Stack

| Category | Tools |
|---|---|
| Programming | Python 3.12.9 |
| Data processing | Pandas, NumPy |
| Database | PostgreSQL |
| Database connectivity | SQLAlchemy, psycopg2 |
| Data storage formats | CSV, Parquet |
| Machine learning | scikit-learn |
| Model serialization | joblib |
| Visualization | Matplotlib, Seaborn |
| Business intelligence | Microsoft Power BI |
| Semantic modeling | Power Query, DAX |
| Cloud reporting | Power BI Service |
| Hybrid connectivity | On-premises Data Gateway |
| Automation | Linux Cron |
| Development | Jupyter Notebook |
| Testing | pytest |
| Configuration | python-dotenv |
| Version control | Git, GitHub |

## Repository Structure

```text
bikeshare-intelligence/
├── dashboard/
│   └── Bikeshare_dashboard.pbix
├── data/
│   ├── raw/
│   └── processed/
├── models/
│   ├── bikeshare_hgb_24h.joblib
│   └── bikeshare_hgb_24h_metadata.json
├── notebooks/
│   ├── data_profiling.ipynb
│   ├── data_cleaning.ipynb
│   ├── data_transformation.ipynb
│   ├── exploratory_data_analysis.ipynb
│   ├── business_analysis.ipynb
│   ├── postgre_analytics.ipynb
│   └── demand_forecasts.ipynb
├── outputs/
│   └── forecasts/
├── reports/
│   ├── business_kpi_report.csv
│   ├── forecast_replay_summary.csv
│   └── data_source.md
├── sql/
│   ├── 01_schema.sql
│   ├── 02_permissions.sql
│   ├── 03_forecast_schema.sql
│   ├── 04_forecast_permissions.sql
│   ├── 05_forecast_monitoring.sql
│   ├── 06_forecast_execution.sql
│   └── README.md
├── src/
│   ├── config.py
│   ├── database.py
│   ├── extract.py
│   ├── clean.py
│   ├── transform.py
│   ├── validation.py
│   ├── export.py
│   ├── load.py
│   ├── project_logging.py
│   ├── main.py
│   ├── forecast.py
│   ├── forecast_repository.py
│   ├── run_forecast.py
│   └── replay_forecast.py
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── LICENSE
```

Raw and processed datasets are excluded from version control. Forecast output samples and analytical reports are retained as demonstrable project deliverables.

## Installation and Setup

### Prerequisites

- Python 3.12.9, the tested Python version.
- PostgreSQL 18 or a compatible version.
- Git.
- Microsoft Power BI Desktop for dashboard exploration.
- Linux or another compatible scheduling environment for automated inference.

### 1. Clone the Repository

```bash
git clone https://github.com/Ishan-Bhattacharya/bikeshare-intelligence.git
cd bikeshare-intelligence
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
python -m pip check
```

### 4. Configure PostgreSQL

Create a PostgreSQL database named `bikeshare`.

Execute the six SQL deployment scripts in numerical order using an appropriately privileged administrative account.

Follow the instructions in [sql/README.md](sql/README.md) for database deployment and role configuration.

### 5. Configure Environment Variables

Copy the provided environment template:

```bash
cp .env.example .env
```

Configure the database connection:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=bikeshare
DB_USER=bikeshare_etl
DB_PASSWORD=your_etl_password
DB_SSLMODE=require
```

Replace the example values with the actual database configuration.

For remote deployments, use the appropriate server hostname or IP address and configure PostgreSQL authentication and SSL.

Use `verify-full` with a properly configured trusted certificate authority when server identity verification is required.

Never commit actual credentials or private keys to version control.

### 6. Obtain the Dataset

Download the Bike Sharing Dataset from the UCI Machine Learning Repository.

Place the hourly dataset at:

```text
data/raw/hour.csv
```

### 7. Execute the ETL Pipeline

```bash
python -m src.main
```

### 8. Generate Demand Forecasts

```bash
python -m src.run_forecast
```

With the complete historical dataset, this generates the next-day forecast following the final historical observation.

### 9. Execute Historical Replay

```bash
python -m src.replay_forecast
```

Historical replay generates forecasts across the configured historical evaluation period.

The replay summary is exported to:

```text
reports/forecast_replay_summary.csv
```

For a complete monitoring dashboard reproduction, load the historical replay summary into `analytics.forecast_execution` using the procedure documented in the SQL README.

Replay execution statistics depend on the existing database state. Previously persisted forecasts are protected against duplicate insertion.

### 10. Run Automated Tests

```bash
python -m pytest tests/ -v
```

### 11. Access the Dashboard

Open:

```text
dashboard/Bikeshare_dashboard.pbix
```

Configure the PostgreSQL data source to match your database host and authenticate using the `bikeshare_bi` role.

Refresh the semantic model.

For cloud reporting, publish or upload the PBIX file to Power BI Service, configure an on-premises data gateway, map the PostgreSQL connection and enable scheduled refresh.

## Testing and Validation

The project includes automated testing and database-level validation.

### Python Testing

The test suite covers:

- Database connectivity and configuration.
- Raw data extraction.
- Data cleaning.
- Feature transformation.
- Data validation.
- CSV and Parquet export.
- PostgreSQL staging loads.
- Transactional promotion.
- Forecast feature generation.
- Model loading and inference.

The complete regression test suite passed in the project's tested environment.

### Database Validation

Database integrity checks include:

- Source and destination record counts.
- Rental-total consistency.
- Duplicate record identifiers.
- Duplicate timestamps.
- Forecast horizon validation.
- Non-negative forecast validation.
- Forecast uniqueness.

### Analytical Cross-Validation

Key business metrics were independently calculated using Python, PostgreSQL and Power BI DAX measures.

Results were compared across these analytical layers to verify consistency.

### Deployment Validation

Deployment verification included:

- Gateway connectivity.
- Cloud semantic model refresh.
- Scheduled refresh.
- Dashboard regression checks.
- PostgreSQL reporting permissions.

## Known Limitations

- Historical data covers only 2011 and 2012.
- No continuously updated rental data feed is available.
- No station-level, fleet availability, revenue or maintenance information is provided.
- Missing historical intervals can prevent forecast generation.
- Extreme weather observations are insufficient for reliable conclusions.
- Historical associations do not establish causation.
- Forecasting errors remain elevated during some unusual and peak-demand periods.
- ML inference and PostgreSQL are locally hosted rather than fully cloud-hosted.
- Scheduled cloud refresh depends on database and gateway availability.
- Execution monitoring represents historical replay telemetry rather than continuous production telemetry.
- Direct dependency versions are pinned, but complete transitive dependency reproducibility is not guaranteed.

## Future Enhancements

- Integrate a continuously updated rental data source.
- Deploy inference and database services to cloud infrastructure.
- Introduce continuous execution telemetry and automated failure alerts.
- Implement data drift and model drift monitoring.
- Introduce model registry and retraining workflows.
- Explore probabilistic demand forecasts and prediction intervals.
- Evaluate holiday-aware forecasting and forecast fallback strategies.
- Explore station-level fleet allocation optimization when suitable data becomes available.
- Introduce continuous integration and deployment workflows.

## Data Source and Attribution

**Dataset:** Bike Sharing Dataset  
**Source:** UCI Machine Learning Repository  
**Repository:** https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset

The dataset contains hourly and daily rental records from a bike-sharing system, including weather, calendar and customer-segment information.

All original dataset ownership and attribution remain with the respective creators.

## License

This project's source code is distributed under the MIT License.

See [LICENSE](LICENSE) for details.

Dataset usage remains subject to the original dataset's applicable terms and conditions.

## Author

**Ishan Bhattacharya**

Developed as an end-to-end data engineering, business intelligence and applied machine learning portfolio project, emphasizing data quality, analytical validation, predictive performance, automation and deployment.
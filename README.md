# BikeShare Intelligence

An end-to-end business intelligence and data engineering project
for analyzing hourly bike rental demand, customer behavior,
seasonal patterns and weather-related demand variations.

## Business Problem

Bike rental demand fluctuates throughout the day and across
weekdays, weekends, seasons and weather conditions.

Without a consolidated analytical system, management may
struggle to identify demand patterns, understand customer
segments and make evidence-based operational decisions.

BikeShare Intelligence addresses this problem by building
an integrated data pipeline and business intelligence platform
that transforms raw bike-sharing records into validated,
queryable and actionable analytical insights.

## Project Objectives

- Identify peak and off-peak rental periods.
- Analyze weekday and weekend demand patterns.
- Understand registered and casual customer behavior.
- Evaluate seasonal and weather-related demand variations.
- Develop a reusable data pipeline for analytical reporting.
- Build an interactive executive dashboard.
- Establish a foundation for hourly demand forecasting.

## System Architecture

BikeShare Intelligence follows a modular data engineering and
business intelligence architecture.

### Data Pipeline

```text
             UCI Bike Sharing Dataset
               UCI Bike Sharing Dataset
                         |
                         v
                  Python / Pandas
                         |
              +----------+----------+
              |          |          |
              v          v          v
           Extract     Clean     Transform
                         |
                         v
                  Data Validation
                         |
                         v
                Transformed DataFrame
                         |
             +-----------+-----------+
             |           |           |
             v           v           v
         CSV Export  Parquet Export  PostgreSQL
                                      |
                               +------+------+
                               |             |
                               v             v
                            Staging      Analytics
                            Schema        Schema
                                            |
                                            v
                                     Analytical Views
                                            |
                                            v
                                         Power BI
                                            |
                                            v
                                   Interactive Dashboard
```
## Dataset

**Source:** UCI Machine Learning Repository, Bike Sharing Dataset.

The project uses the hourly rental dataset (`hour.csv`).

| Attribute | Value |
|---|---|
| Records | 17,379 |
| Original features | 17 |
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

The dataset contains additional calendar and operational attributes.

### Data Quality and Preparation

The preprocessing workflow includes:

- Missing-value validation.
- Duplicate record and timestamp checks.
- Date and timestamp conversion.
- Rental-total consistency validation.
- Calendar feature engineering.
- Weather and season category mapping.
- Conversion of normalized weather variables into interpretable units.

Statistical outliers were investigated and retained because high rental counts were considered plausible demand observations rather than confirmed data errors.

## Key Business Findings

The exploratory and business analysis identified several patterns:

| Area | Finding |
|---|---|
| Overall demand | 3,292,679 total rentals |
| Customer composition | Registered rentals account for 81.17% of total rentals |
| Peak demand | 17:00 |
| Lowest demand | 04:00 |
| Seasonal demand | Fall has the highest average hourly demand |
| Weather | Clear weather has higher average demand than light rain/snow |
| Customer behavior | Casual rental share increases substantially on weekends |
| Weekday/weekend demand | Average weekend demand is approximately 95.89% of weekday demand |

### Business Implications

- Demand peaks around evening commuting hours, suggesting the importance of operational readiness before peak periods.
- Registered rentals dominate overall usage, making registered-user service quality important.
- The higher casual rental share on weekends suggests opportunities for targeted weekend engagement.
- Seasonal demand differences can inform capacity planning.
- Weather conditions can be considered when planning operations, although the observed associations do not establish causation.

**Analytical limitations:** The dataset covers only two years, contains no revenue or fleet availability records, and has only three observations in the heaviest weather category. These limitations constrain long-term forecasting and operational conclusions.

## Technology Stack

| Category | Tools | Purpose |
|---|---|---|
| Programming | Python | ETL pipeline and data processing |
| Data manipulation | Pandas, NumPy | Cleaning, transformation and analysis |
| Database | PostgreSQL | Relational storage and SQL analytics |
| Database connectivity | SQLAlchemy, psycopg2 | Python-to-PostgreSQL integration |
| Data formats | CSV, Parquet | Data exchange and analytical storage |
| Business intelligence | Microsoft Power BI | Interactive dashboards |
| Data modeling | Power Query | Dimension tables and data preparation |
| Calculations | DAX | Dynamic KPIs and business measures |
| Development | Jupyter Notebook | Exploratory analysis and experimentation |
| Testing | pytest | Pipeline component testing |
| Version control | Git, GitHub | Source control and project collaboration |

## Repository Structure

```text
BikeShare-Intelligence/
│
├── dashboard/
│   └── Bikeshare_dashboard.pbix
│
├── data/
│   ├── raw/
│   │   ├── hour.csv
│   │   ├── day.csv
│   │   └── Readme.txt
│   │
│   └── processed/
│       ├── hourly_cleaned.csv
│       ├── hourly_cleaned.parquet
│       ├── hourly_transformed.csv
│       └── hourly_transformed.parquet
│
├── notebooks/
│   ├── data_profiling.ipynb
│   ├── data_cleaning.ipynb
│   ├── data_transformation.ipynb
│   ├── exploratory_data_analysis.ipynb
│   ├── business_analysis.ipynb
│   └── postgre_analytics.ipynb
│
├── reports/
│   ├── business_kpi_report.csv
│   └── data_source.md
│
├── sql/
│   ├── 01_schema.sql
│   ├── 02_permissions.sql
│   └── README.md
│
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
│   └── main.py
│
├── tests/
│   ├── test_validation.py
│   ├── test_database.py
│   ├── test_extract.py
│   ├── test_clean.py
│   ├── test_transform.py
│   ├── test_export.py
│   ├── test_load.py
│   └── test_promotion.py
│
├── README.md
├── requirements.txt
├── .gitignore
└── LICENSE
```
## Installation and Setup

### Prerequisites

- Python 3.10 or later
- PostgreSQL 18 or compatible version
- Git
- Microsoft Power BI Desktop (for dashboard exploration)

### 1. Clone the Repository

```bash
git clone https://github.com/Ishan-Bhattacharya/bikeshare-intelligence.git
cd bikeshare-intelligence
```
### 2. Create a virtual environment

```bash
python -m venv .venv
```
Then activate it

```bash
source .venv/bin/activate
```
### 3. Install Dependencies

```bash
pip install -r requirements.txt
```
### 4. Configure PostgreSQL

Create the project database:

```bash
createdb -U postgres bikeshare
```
Restore the database schema:
```bash
psql -h localhost -p 5432 -U postgres \
-d bikeshare -v ON_ERROR_STOP=1 \
-f sql/01_schema.sql
```

Configure database roles and permissions:
```bash
psql -h localhost -p 5432 -U postgres \
-d bikeshare -v ON_ERROR_STOP=1 \
-f sql/02_permissions.sql
```
Set passwords for the application roles:
```bash
psql -U postgres -d bikeshare
```
Inside PostgreSQL:
```text
\password bikeshare_etl
\password bikeshare_bi
\q
```
The ETL role is used by the Python pipeline, while the BI role provides read-only access to analytical data.

See `sql/README.md` for database deployment details.


### 5. Configure Environment Variables

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=bikeshare
DB_USER=bikeshare_etl
DB_PASSWORD=your_etl_password
DB_SSLMODE=prefer
```

The Python ETL pipeline connects using the bikeshare_etl role.

For Power BI, use the separate `bikeshare_bi` role, which has read-only access to the analytics schema.

For a remote PostgreSQL server, replace localhost with the database server's reachable IP address or hostname and configure SSL appropriately.

Never commit .env, database passwords or private certificates to version control.

### 6. Execute the ETL Pipeline
Ensure the source dataset is available at:

`data/raw/hour.csv`

Then

```bash
python -m src.main
```

The pipeline performs:
1. Raw data extraction.
2. Data cleaning.
3. Feature transformation.
4. Data validation.
5. CSV and Parquet export.
6. PostgreSQL staging load.
7. Promotion into the analytics schema.
8. Database integrity verification.

### 7. Run Automated Tests
Execute:
```bash
pytest -v
```

### 8. Access the Power BI Dashboard
Open: `dashboard/Bikeshare_dashboard.pbix`

### Important configuration detail
The README currently uses `DB_SSLMODE=prefer` as a local example. For a remote database connection, a local connection setting will not work and thus the ip of the host server is needed as the database host.

## Testing and Validation

The project includes automated tests and database-level validation.

### Python Testing

The `tests/` directory covers:

- Database connectivity.
- Raw data extraction.
- Data cleaning.
- Feature transformation.
- Data validation.
- CSV and Parquet exports.
- PostgreSQL staging loads.
- Promotion into the analytics table.

Run the complete test suite:

```bash
pytest -v
```

### Database Validation
The ETL pipeline performs integrity checks covering:
- Source and destination record counts.
- Total rental consistency.
- Duplicate record identifiers.
- Duplicate timestamps.
- Missing timestamps.
- Rental-total consistency.
The database also enforces primary keys, unique constraints and check constraints.
### Analytical Cross-Validation
Key business metrics were independently calculated using:
- Python and Pandas.
- PostgreSQL analytical queries.
- Power BI DAX measures.
The results were compared to verify consistency across analytical layers.
### Deployment Architecture
The current implementation uses a locally hosted PostgreSQL database and a Python ETL pipeline.

The deployment workflow is:
1. Execute the Python ETL pipeline.
2. Validate and refresh PostgreSQL analytical tables.
3. Refresh the Power BI semantic model.
4. Review dashboard outputs.
Power BI currently runs as a Desktop report.

A future deployment can use Power BI Service and an On-premises Data Gateway to support scheduled refreshes from a privately hosted PostgreSQL database, subject to licensing and workspace availability.

The project does not expose its PostgreSQL database directly to the public internet.
### Known Limitations
- Historical data covers only 2011 and 2012.
- No geographic station-level or fleet availability information is provided.
- Revenue, operating costs and maintenance records are unavailable.
- Heavy weather observations are insufficient for reliable conclusions.
- Historical associations do not establish causal relationships.
- The current dashboard is a Power BI Desktop report rather than a publicly hosted production application.
- Demand forecasting is a planned extension and is not yet part of the completed pipeline.
### Future Enhancements
- Develop and quantitatively evaluate hourly demand forecasting models.
- Compare forecasting models against naive and seasonal-naive baselines.
- Deploy the Power BI semantic model to Power BI Service.
- Configure automated refresh orchestration.
- Introduce operational monitoring and pipeline failure alerts.
- Explore fleet allocation optimization when suitable operational data becomes available.

## Data Source and Attribution

This project uses the Bike Sharing Dataset from the UCI Machine Learning Repository.

**Dataset:** Bike Sharing Dataset  
**Source:** UCI Machine Learning Repository  
**Repository:** https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset

The dataset contains hourly and daily rental records from a bike-sharing system, including weather, calendar and customer-segment information.

All original dataset ownership and attribution remain with the respective creators.

## License

This project's source code is distributed under the MIT License.

See the [LICENSE](LICENSE) file for details.

Dataset usage remains subject to the original dataset's applicable terms and conditions.

## Author

Developed as an end-to-end data engineering and business intelligence portfolio project.
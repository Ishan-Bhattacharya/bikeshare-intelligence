--
-- PostgreSQL database dump
--

\restrict ZtVUeG1u4sXzwwJweADOJEzqlnrivH3aEg61xchlb9PCTQ3FWc6IJu3aAn2AFIc

-- Dumped from database version 18.6 (Ubuntu 18.6-0ubuntu0.26.04.1)
-- Dumped by pg_dump version 18.6 (Ubuntu 18.6-0ubuntu0.26.04.1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: analytics; Type: SCHEMA; Schema: -; Owner: -
--

CREATE SCHEMA analytics;


--
-- Name: staging; Type: SCHEMA; Schema: -; Owner: -
--

CREATE SCHEMA staging;


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: hourly_rentals; Type: TABLE; Schema: analytics; Owner: -
--

CREATE TABLE analytics.hourly_rentals (
    instant integer NOT NULL,
    dteday date NOT NULL,
    season smallint NOT NULL,
    yr smallint NOT NULL,
    mnth smallint NOT NULL,
    hr smallint NOT NULL,
    holiday smallint NOT NULL,
    weekday smallint NOT NULL,
    workingday smallint NOT NULL,
    weathersit smallint NOT NULL,
    temp double precision,
    atemp double precision,
    hum double precision,
    windspeed double precision,
    casual integer NOT NULL,
    registered integer NOT NULL,
    cnt integer NOT NULL,
    "timestamp" timestamp without time zone NOT NULL,
    year smallint,
    month smallint,
    day smallint,
    hour smallint,
    day_of_week smallint,
    day_name character varying(10),
    quarter smallint,
    isweekend smallint,
    season_name character varying(10),
    weather_name character varying(30),
    temp_c double precision,
    atemp_c double precision,
    humidity_pct double precision,
    windspeed_kmh double precision,
    CONSTRAINT chk_rental_total CHECK ((cnt = (casual + registered))),
    CONSTRAINT hourly_rentals_casual_check CHECK ((casual >= 0)),
    CONSTRAINT hourly_rentals_cnt_check CHECK ((cnt >= 0)),
    CONSTRAINT hourly_rentals_holiday_check CHECK ((holiday = ANY (ARRAY[0, 1]))),
    CONSTRAINT hourly_rentals_hr_check CHECK (((hr >= 0) AND (hr <= 23))),
    CONSTRAINT hourly_rentals_isweekend_check CHECK ((isweekend = ANY (ARRAY[0, 1]))),
    CONSTRAINT hourly_rentals_mnth_check CHECK (((mnth >= 1) AND (mnth <= 12))),
    CONSTRAINT hourly_rentals_registered_check CHECK ((registered >= 0)),
    CONSTRAINT hourly_rentals_season_check CHECK (((season >= 1) AND (season <= 4))),
    CONSTRAINT hourly_rentals_weathersit_check CHECK (((weathersit >= 1) AND (weathersit <= 4))),
    CONSTRAINT hourly_rentals_weekday_check CHECK (((weekday >= 0) AND (weekday <= 6))),
    CONSTRAINT hourly_rentals_workingday_check CHECK ((workingday = ANY (ARRAY[0, 1]))),
    CONSTRAINT hourly_rentals_yr_check CHECK ((yr = ANY (ARRAY[0, 1])))
);


--
-- Name: customer_kpis; Type: VIEW; Schema: analytics; Owner: -
--

CREATE VIEW analytics.customer_kpis AS
 WITH overall_metrics AS (
         SELECT sum(hourly_rentals.casual) AS total_casual_rentals,
            sum(hourly_rentals.registered) AS total_registered_rentals,
            sum(hourly_rentals.cnt) AS total_rentals,
            round((((sum(hourly_rentals.casual))::numeric / (NULLIF(sum(hourly_rentals.cnt), 0))::numeric) * (100)::numeric), 2) AS casual_share_pct,
            round((((sum(hourly_rentals.registered))::numeric / (NULLIF(sum(hourly_rentals.cnt), 0))::numeric) * (100)::numeric), 2) AS registered_share_pct,
            round(((sum(hourly_rentals.casual))::numeric / (NULLIF(sum(hourly_rentals.registered), 0))::numeric), 3) AS casual_to_registered_ratio
           FROM analytics.hourly_rentals
        ), day_type_metrics AS (
         SELECT
                CASE
                    WHEN (hourly_rentals.isweekend = 1) THEN 'Weekend'::text
                    ELSE 'Weekday'::text
                END AS day_type,
            sum(hourly_rentals.casual) AS casual_rentals,
            sum(hourly_rentals.registered) AS registered_rentals,
            sum(hourly_rentals.cnt) AS total_rentals,
            round((((sum(hourly_rentals.casual))::numeric / (NULLIF(sum(hourly_rentals.cnt), 0))::numeric) * (100)::numeric), 2) AS casual_share_pct,
            round((((sum(hourly_rentals.registered))::numeric / (NULLIF(sum(hourly_rentals.cnt), 0))::numeric) * (100)::numeric), 2) AS registered_share_pct
           FROM analytics.hourly_rentals
          GROUP BY hourly_rentals.isweekend
        )
 SELECT 'Overall'::text AS metric_scope,
    'All Days'::text AS day_type,
    overall_metrics.total_casual_rentals AS casual_rentals,
    overall_metrics.total_registered_rentals AS registered_rentals,
    overall_metrics.total_rentals,
    overall_metrics.casual_share_pct,
    overall_metrics.registered_share_pct,
    overall_metrics.casual_to_registered_ratio
   FROM overall_metrics
UNION ALL
 SELECT 'Day Type'::text AS metric_scope,
    day_type_metrics.day_type,
    day_type_metrics.casual_rentals,
    day_type_metrics.registered_rentals,
    day_type_metrics.total_rentals,
    day_type_metrics.casual_share_pct,
    day_type_metrics.registered_share_pct,
    NULL::numeric AS casual_to_registered_ratio
   FROM day_type_metrics;


--
-- Name: demand_by_hour; Type: VIEW; Schema: analytics; Owner: -
--

CREATE VIEW analytics.demand_by_hour AS
 WITH hourly_stats AS (
         SELECT hourly_rentals.hour,
            round(avg(hourly_rentals.cnt), 2) AS avg_rentals,
            sum(hourly_rentals.cnt) AS total_rentals,
            count(*) AS observations
           FROM analytics.hourly_rentals
          GROUP BY hourly_rentals.hour
        ), ranked_stats AS (
         SELECT hourly_stats.hour,
            hourly_stats.avg_rentals,
            hourly_stats.total_rentals,
            hourly_stats.observations,
            rank() OVER (ORDER BY hourly_stats.avg_rentals DESC) AS demand_rank,
            round(((100.0 * (hourly_stats.total_rentals)::numeric) / sum(hourly_stats.total_rentals) OVER ()), 2) AS pct_of_total_volume,
            round((hourly_stats.avg_rentals - ( SELECT avg(hourly_rentals.cnt) AS avg
                   FROM analytics.hourly_rentals)), 2) AS diff_from_overall_avg
           FROM hourly_stats
        )
 SELECT hour,
    avg_rentals,
    total_rentals,
    observations,
    demand_rank,
    pct_of_total_volume,
    diff_from_overall_avg,
        CASE
            WHEN (demand_rank <= 3) THEN 'Peak Demand'::text
            WHEN (diff_from_overall_avg >= (0)::numeric) THEN 'Above Average'::text
            ELSE 'Off-Peak'::text
        END AS demand_tier
   FROM ranked_stats;


--
-- Name: seasonal_demand; Type: VIEW; Schema: analytics; Owner: -
--

CREATE VIEW analytics.seasonal_demand AS
 SELECT season,
    season_name,
    count(*) AS hourly_observations,
    sum(cnt) AS total_rentals,
    round(avg(cnt), 2) AS avg_rentals_per_hour,
    round((avg(temp_c))::numeric, 2) AS avg_temperature_c,
    round((avg(humidity_pct))::numeric, 2) AS avg_humidity_pct,
    rank() OVER (ORDER BY (avg(cnt)) DESC) AS demand_rank
   FROM analytics.hourly_rentals
  GROUP BY season, season_name;


--
-- Name: weather_analysis; Type: VIEW; Schema: analytics; Owner: -
--

CREATE VIEW analytics.weather_analysis AS
 SELECT weathersit,
    weather_name,
    count(*) AS hourly_observations,
    sum(cnt) AS total_rentals,
    round(avg(cnt), 2) AS avg_rentals_per_hour,
    round((avg(temp_c))::numeric, 2) AS avg_temperature_c,
    round((avg(humidity_pct))::numeric, 2) AS avg_humidity_pct
   FROM analytics.hourly_rentals
  GROUP BY weathersit, weather_name;


--
-- Name: weekday_weekend_demand; Type: VIEW; Schema: analytics; Owner: -
--

CREATE VIEW analytics.weekday_weekend_demand AS
 SELECT
        CASE
            WHEN (isweekend = 1) THEN 'Weekend'::text
            ELSE 'Weekday'::text
        END AS day_type,
    hour,
    round(avg(cnt), 2) AS avg_rentals,
    sum(cnt) AS total_rentals,
    count(*) AS observations,
    round(avg(casual), 2) AS avg_casual_rentals,
    round(avg(registered), 2) AS avg_registered_rentals
   FROM analytics.hourly_rentals
  GROUP BY isweekend, hour;


--
-- Name: hourly_rentals_raw; Type: TABLE; Schema: staging; Owner: -
--

CREATE TABLE staging.hourly_rentals_raw (
    instant integer,
    dteday date,
    season smallint,
    yr smallint,
    mnth smallint,
    hr smallint,
    holiday smallint,
    weekday smallint,
    workingday smallint,
    weathersit smallint,
    temp double precision,
    atemp double precision,
    hum double precision,
    windspeed double precision,
    casual integer,
    registered integer,
    cnt integer,
    "timestamp" timestamp without time zone,
    year smallint,
    month smallint,
    day smallint,
    hour smallint,
    day_of_week smallint,
    day_name character varying(10),
    quarter smallint,
    isweekend smallint,
    season_name character varying(10),
    weather_name character varying(30),
    temp_c double precision,
    atemp_c double precision,
    humidity_pct double precision,
    windspeed_kmh double precision
);


--
-- Name: hourly_rentals hourly_rentals_pkey; Type: CONSTRAINT; Schema: analytics; Owner: -
--

ALTER TABLE ONLY analytics.hourly_rentals
    ADD CONSTRAINT hourly_rentals_pkey PRIMARY KEY (instant);


--
-- Name: hourly_rentals hourly_rentals_timestamp_key; Type: CONSTRAINT; Schema: analytics; Owner: -
--

ALTER TABLE ONLY analytics.hourly_rentals
    ADD CONSTRAINT hourly_rentals_timestamp_key UNIQUE ("timestamp");


--
-- PostgreSQL database dump complete
--

\unrestrict ZtVUeG1u4sXzwwJweADOJEzqlnrivH3aEg61xchlb9PCTQ3FWc6IJu3aAn2AFIc


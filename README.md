BoxOffice Predictor — Data Engineering & ML Pipeline

End-to-end data pipeline for predicting movie box-office revenue using TMDB metadata.

Pipeline architecture:

TMDB API
   │
   ▼
Raw (NDJSON)
   │
   ▼
Staging (Parquet)
   │
   ▼
PostgreSQL (Bronze)
   │
   ▼
Gold Feature View
   │
   ▼
RandomForest Model
   │
   ▼
Streamlit Dashboard

-------------------------------------------------------------------------------------
## Project Overview

This project demonstrates:

Data ingestion from TMDB API

Data cleaning and feature engineering

PostgreSQL data warehouse (Bronze → Gold)

Machine learning model training

Dockerized deployment

Interactive prediction dashboard

-------------------------------------------------------------------------------------
## Architecture
                ┌──────────────┐
                │   TMDB API   │
                └──────┬───────┘
                       │
               (NDJSON raw data)
                       │
                ┌──────▼───────┐
                │   Staging    │
                │   Parquet    │
                └──────┬───────┘
                       │
                ┌──────▼────────┐
                │ PostgreSQL    │
                │ Bronze Table  │
                └──────┬────────┘
                       │
                ┌──────▼────────┐
                │ Gold View     │
                │ Engineered    │
                │ Features      │
                └──────┬────────┘
                       │
                ┌──────▼────────┐
                │ ML Training   │
                │ RandomForest  │
                └──────┬────────┘
                       │
                ┌──────▼────────┐
                │ Streamlit App │
                └───────────────┘
------------------------------------------------------------------------------------                
## Quickstart (Docker — Recommended)

1️⃣ Build and start
docker compose down -v
docker compose up -d --build

2️⃣ Access dashboard

Open:

http://localhost:8501
What Docker does

Starts PostgreSQL (warehouse database)

Creates tables and views automatically

Launches Streamlit dashboard

Connects app → database via internal Docker network

-------------------------------------------------------------------------------------
## Data Persistence

PostgreSQL data is stored in a Docker volume:

pgdata

To completely reset the database:

docker compose down -v

To backup the database:

docker exec -t projet_boxofficepredictor-postgres-1 pg_dump -U warehouse warehouse > backup.sql

To restore:

docker exec -i projet_boxofficepredictor-postgres-1 psql -U warehouse warehouse < backup.sql

-------------------------------------------------------------------------------------
## Model

Algorithm: RandomForestRegressor

Target: log(revenue + 1)

R² ≈ 0.66 (small dataset)

Features:

log_budget

runtime

popularity

vote_average

vote_count

genre_count

cast_size

crew_size

has_director

Model file:

models/revenue_model.pkl

-------------------------------------------------------------------------------------
## Local Development (without Docker)

1️⃣ Create virtual environment
python -m venv .venv

2️⃣ Install dependencies
pip install -r requirements.txt

3️⃣ Start Postgres (Docker only)
docker compose up -d postgres

4️⃣ Run dashboard
python -m streamlit run dashboard/streamlit_app.py

-------------------------------------------------------------------------------------
## Project Structure
.
├── dashboard/
│   └── streamlit_app.py
│
├── src/
│   └── boxoffice/
│       ├── extract/
│       ├── transform/
│       ├── load/
│       ├── pipelines/
│       └── ml/
│
├── db/
│   └── init/
│       ├── 010_bronze_tables.sql
│       └── 030_gold_features.sql
│
├── models/
│   └── revenue_model.pkl
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md

-------------------------------------------------------------------------------------
## Environment Variables

For local execution (.env):

TMDB_API_KEY=your_key
POSTGRES_HOST=localhost
POSTGRES_PORT=5433
POSTGRES_DB=warehouse
POSTGRES_USER=warehouse
POSTGRES_PASSWORD=warehouse

Docker version does not require .env.

-------------------------------------------------------------------------------------
## Features Engineered (Gold Layer)

log_budget

log_revenue

ROI

is_hit (revenue ≥ 2×budget)

runtime_bucket

vote_bucket

-------------------------------------------------------------------------------------
## Data Source

This product uses the TMDB API but is not endorsed or certified by TMDB.

-------------------------------------------------------------------------------------
## Why This Project Matters

This repository demonstrates:

End-to-end data engineering pipeline

Feature engineering best practices

Clean separation Bronze / Gold

Containerized deployment

ML model serving in dashboard

-------------------------------------------------------------------------------------
## Possible Improvements

Larger dataset (10k+ movies)

XGBoost model

Feature store layer

Airflow orchestration

CI/CD pipeline

Cloud deployment (AWS / GCP)

-------------------------------------------------------------------------------------
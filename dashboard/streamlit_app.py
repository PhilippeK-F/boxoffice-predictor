from __future__ import annotations

import math
import os
from pathlib import Path

import joblib
import pandas as pd
import psycopg
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="BoxOffice Predictor", layout="wide")

MODEL_PATH = Path("models/revenue_model.pkl")


# -------------------------
# Database connection
# -------------------------
def conninfo() -> str:
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5433")
    db = os.getenv("POSTGRES_DB", "warehouse")
    user = os.getenv("POSTGRES_USER", "warehouse")
    pwd = os.getenv("POSTGRES_PASSWORD", "warehouse")
    return f"host={host} port={port} dbname={db} user={user} password={pwd}"


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


@st.cache_data(ttl=60)
def load_dataset(limit: int = 2000) -> pd.DataFrame:
    query = f"""
        SELECT
            log_budget,
            runtime,
            popularity,
            vote_average,
            vote_count,
            genre_count,
            cast_size,
            crew_size,
            has_director,
            log_revenue,
            budget,
            revenue,
            roi,
            is_hit,
            release_year,
            original_language,
            genres
        FROM gold_ml_features
        LIMIT {limit}
    """
    with psycopg.connect(conninfo()) as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()
            cols = [d.name for d in cur.description]

    df = pd.DataFrame(rows, columns=cols)

    # Convert numeric columns safely
    numeric_cols = [
        "log_budget",
        "runtime",
        "popularity",
        "vote_average",
        "vote_count",
        "genre_count",
        "cast_size",
        "crew_size",
        "has_director",
        "log_revenue",
        "budget",
        "revenue",
        "roi",
        "is_hit",
    ]

    for c in numeric_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    return df


def to_log(x: float) -> float:
    return math.log(x + 1.0)


def from_log(x: float) -> float:
    return math.exp(x) - 1.0


# -------------------------
# App UI
# -------------------------

st.title("BoxOffice Predictor (TMDB)")
st.caption(
    "Pipeline: TMDB raw → staging parquet → Postgres Bronze → Gold features → ML model → Streamlit dashboard."
)

if not MODEL_PATH.exists():
    st.error("Model not found. Train it first: python -m boxoffice.ml.train_model")
    st.stop()

try:
    df = load_dataset()
except Exception as e:
    st.error(f"Database connection error: {e}")
    st.stop()

model = load_model()

tab1, tab2, tab3 = st.tabs(["Predict", "Dataset", "Model"])

# =========================
# TAB 1 — Prediction
# =========================
with tab1:
    st.subheader("Predict revenue from movie metadata")

    c1, c2, c3 = st.columns(3)

    with c1:
        budget = st.number_input("Budget (USD)", min_value=0, value=10_000_000, step=500_000)
        runtime = st.number_input("Runtime (minutes)", min_value=1, value=110, step=1)
        genre_count = st.number_input("Genre count", min_value=0, value=2, step=1)

    with c2:
        popularity = st.number_input("TMDB popularity", min_value=0.0, value=20.0, step=1.0)
        vote_average = st.number_input("Vote average", min_value=0.0, max_value=10.0, value=6.5, step=0.1)
        vote_count = st.number_input("Vote count", min_value=0, value=2000, step=100)

    with c3:
        cast_size = st.number_input("Cast size", min_value=0, value=20, step=1)
        crew_size = st.number_input("Crew size", min_value=0, value=30, step=1)
        has_director = st.selectbox("Has director info", options=[0, 1], index=1)

    if st.button("Predict"):
        X = pd.DataFrame(
            [{
                "log_budget": to_log(float(budget)),
                "runtime": float(runtime),
                "popularity": float(popularity),
                "vote_average": float(vote_average),
                "vote_count": float(vote_count),
                "genre_count": float(genre_count),
                "cast_size": float(cast_size),
                "crew_size": float(crew_size),
                "has_director": float(has_director),
            }]
        )

        pred_log = float(model.predict(X)[0])
        pred_rev = from_log(pred_log)

        st.success("Prediction computed")

        m1, m2, m3 = st.columns(3)
        m1.metric("Predicted Revenue (USD)", f"{pred_rev:,.0f}")
        m2.metric("Predicted ROI", f"{(pred_rev / budget) if budget > 0 else 0:.2f}")
        m3.metric("Predicted log(revenue+1)", f"{pred_log:.3f}")

        st.dataframe(X)


# =========================
# TAB 2 — Dataset overview
# =========================
with tab2:
    st.subheader("Dataset overview")

    st.write(f"Rows loaded: {len(df):,}")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Median budget", f"{df['budget'].median():,.0f}")
    k2.metric("Median revenue", f"{df['revenue'].median():,.0f}")
    k3.metric("Median ROI", f"{df['roi'].median():.2f}")
    k4.metric("Hit rate (revenue ≥ 2×budget)", f"{df['is_hit'].mean():.2%}")

    st.write("Top movies by revenue")
    show_cols = ["release_year", "genres", "budget", "revenue", "roi", "vote_average"]
    st.dataframe(df.sort_values("revenue", ascending=False)[show_cols].head(20))

    st.write("Revenue distribution (log scale)")
    st.bar_chart(df["log_revenue"].round(1).value_counts().sort_index())


# =========================
# TAB 3 — Model info
# =========================
with tab3:
    st.subheader("Model information")

    st.write("Algorithm: RandomForestRegressor")
    st.write("Target: log(revenue + 1)")
    st.write("R² achieved during training ≈ 0.66")

    feature_names = [
        "log_budget",
        "runtime",
        "popularity",
        "vote_average",
        "vote_count",
        "genre_count",
        "cast_size",
        "crew_size",
        "has_director",
    ]

    if hasattr(model, "feature_importances_"):
        importance = pd.Series(model.feature_importances_, index=feature_names).sort_values(ascending=False)
        st.write("Feature importance")
        st.bar_chart(importance)

    st.info(
        "Data source: TMDB. This product uses the TMDB API but is not endorsed or certified by TMDB."
    )
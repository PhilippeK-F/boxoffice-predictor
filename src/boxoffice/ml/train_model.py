from __future__ import annotations

import os
from pathlib import Path

import joblib
import pandas as pd
import psycopg
from dotenv import load_dotenv
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error


def get_conninfo() -> str:
    return (
        f"host={os.getenv('POSTGRES_HOST')} "
        f"port={os.getenv('POSTGRES_PORT')} "
        f"dbname={os.getenv('POSTGRES_DB')} "
        f"user={os.getenv('POSTGRES_USER')} "
        f"password={os.getenv('POSTGRES_PASSWORD')}"
    )


def load_data() -> pd.DataFrame:
    query = """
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
            log_revenue
        FROM gold_ml_features
    """
    with psycopg.connect(get_conninfo()) as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()
            cols = [d.name for d in cur.description]
    return pd.DataFrame(rows, columns=cols)

def main() -> None:
    load_dotenv()

    df = load_data()

    X = df.drop(columns=["log_revenue"])
    y = df["log_revenue"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(n_estimators=200, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    print("R2:", round(r2_score(y_test, y_pred), 3))
    print("MAE:", round(mean_absolute_error(y_test, y_pred), 3))

    model_dir = Path("models")
    model_dir.mkdir(exist_ok=True)

    joblib.dump(model, model_dir / "revenue_model.pkl")
    print("Model saved: models/revenue_model.pkl")


if __name__ == "__main__":
    main()
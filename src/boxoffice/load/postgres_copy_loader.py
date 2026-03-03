from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import psycopg


def parquet_to_csv(parquet_path: Path, csv_out: Path) -> list[str]:
    df = pd.read_parquet(parquet_path)

    # Int columns (nullable)
    int_cols = ["movie_id", "release_year", "runtime", "vote_count", "genre_count", "cast_size", "crew_size", "has_director"]
    for c in int_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int64")

    # Big ints
    for c in ["budget", "revenue"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int64")

    # Floats
    for c in ["popularity", "vote_average"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    df = df.where(pd.notnull(df), None)

    csv_out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_out, index=False)
    return list(df.columns)


def _conninfo() -> str:
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5433")
    db = os.getenv("POSTGRES_DB", "warehouse")
    user = os.getenv("POSTGRES_USER", "warehouse")
    pwd = os.getenv("POSTGRES_PASSWORD", "warehouse")
    return f"host={host} port={port} dbname={db} user={user} password={pwd}"


def copy_csv_to_postgres(csv_path: Path, table: str, columns: list[str]) -> None:
    conninfo = _conninfo()
    copy_sql = f"COPY {table} ({', '.join(columns)}) FROM STDIN WITH (FORMAT csv, HEADER true)"

    with psycopg.connect(conninfo) as conn:
        with conn.cursor() as cur:
            with cur.copy(copy_sql) as copy:
                with csv_path.open("r", encoding="utf-8") as f:
                    for line in f:
                        copy.write(line)
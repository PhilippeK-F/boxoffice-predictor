from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def _has_director(credits: dict[str, Any]) -> int:
    crew = credits.get("crew", []) if isinstance(credits, dict) else []
    for p in crew:
        if p.get("job") == "Director":
            return 1
    return 0


def _safe_len(x: Any) -> int:
    return len(x) if isinstance(x, list) else 0


def transform_raw_ndjson(raw_path: Path) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []

    with raw_path.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)

            budget = obj.get("budget") or 0
            revenue = obj.get("revenue") or 0
            runtime = obj.get("runtime")

            # Keep only movies with a meaningful target and basic info
            if budget <= 0 or revenue <= 0:
                continue

            release_date = obj.get("release_date") or ""
            year = release_date[:4] if len(release_date) >= 4 else None

            genres = obj.get("genres") or []
            genre_names = [
                g.get("name") for g in genres if isinstance(g, dict) and g.get("name")
            ]
            genre_count = len(genre_names)

            credits = obj.get("credits") or {}

            rows.append(
                {
                    "movie_id": obj.get("id"),
                    "title": obj.get("title"),
                    "release_year": year,
                    "original_language": obj.get("original_language"),
                    "status": obj.get("status"),
                    "budget": budget,
                    "revenue": revenue,
                    "runtime": runtime,
                    "popularity": obj.get("popularity"),
                    "vote_average": obj.get("vote_average"),
                    "vote_count": obj.get("vote_count"),
                    "genre_count": genre_count,
                    "genres": ",".join(genre_names) if genre_names else None,
                    "cast_size": _safe_len(credits.get("cast")),
                    "crew_size": _safe_len(credits.get("crew")),
                    "has_director": _has_director(credits),
                }
            )

    # Build dataframe AFTER reading all lines
    df = pd.DataFrame(rows)

    if df.empty:
        print("WARNING: DataFrame is empty after filtering.")
        return df

    # Types
    df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce").astype("Int64")

    num_cols = [
        "budget",
        "revenue",
        "runtime",
        "popularity",
        "vote_average",
        "vote_count",
        "genre_count",
        "cast_size",
        "crew_size",
        "has_director",
    ]
    for c in num_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    # Drop rows with missing essentials
    df = df.dropna(subset=["movie_id", "release_year", "budget", "revenue", "runtime"])

    # Remove obvious outliers / bad values
    df = df[(df["budget"] > 0) & (df["revenue"] > 0) & (df["runtime"] > 0)]

    return df
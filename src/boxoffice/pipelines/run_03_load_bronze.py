from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

from boxoffice.load.postgres_copy_loader import parquet_to_csv, copy_csv_to_postgres


def main() -> None:
    load_dotenv()

    data_dir = Path(os.getenv("DATA_DIR", "data"))
    parquet_path = data_dir / "staging" / "tmdb" / "tmdb_movies.parquet"
    csv_path = data_dir / "staging" / "tmdb" / "tmdb_movies.csv"

    print("Converting parquet -> csv...")
    cols = parquet_to_csv(parquet_path, csv_path)

    print("Loading into Postgres (COPY)...")
    copy_csv_to_postgres(csv_path, table="bronze_tmdb_movies", columns=cols)

    print("Load completed: bronze_tmdb_movies")


if __name__ == "__main__":
    main()
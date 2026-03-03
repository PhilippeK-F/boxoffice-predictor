from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

from boxoffice.transform.tmdb_clean import transform_raw_ndjson


def main() -> None:
    load_dotenv()

    data_dir = Path(os.getenv("DATA_DIR", "data"))
    raw_dir = data_dir / "raw" / "tmdb"
    staging_dir = data_dir / "staging" / "tmdb"
    staging_dir.mkdir(parents=True, exist_ok=True)

    raw_files = sorted(raw_dir.glob("tmdb_movies_*.ndjson"))
    if not raw_files:
        raise FileNotFoundError("No raw TMDB NDJSON found in data/raw/tmdb. Run step 1 first.")

    raw_path = raw_files[-1]
    print(f"Reading raw: {raw_path}")

    df = transform_raw_ndjson(raw_path)
    print(f"Rows after cleaning: {len(df):,}")
    print(df.head(3))

    out_path = staging_dir / "tmdb_movies.parquet"
    df.to_parquet(out_path, index=False)

    print(f"Staging written: {out_path}")


if __name__ == "__main__":
    main()
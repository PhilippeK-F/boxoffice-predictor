from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

from boxoffice.extract.tmdb_client import TmdbClient
from boxoffice.extract.tmdb_exports import download_daily_export, iter_export_ids


def main() -> None:
    load_dotenv()

    api_key = os.getenv("TMDB_API_KEY")
    if not api_key:
        raise RuntimeError("Missing TMDB_API_KEY. Put it in .env or environment variables.")

    data_dir = Path(os.getenv("DATA_DIR", "data"))
    raw_dir = data_dir / "raw" / "tmdb"
    raw_dir.mkdir(parents=True, exist_ok=True)

    export_path = raw_dir / f"movie_ids_{date.today():%Y%m%d}.json.gz"
    print("Downloading daily export...")
    download_daily_export(export_path)

    client = TmdbClient(api_key=api_key)

    out_path = raw_dir / f"tmdb_movies_{date.today():%Y%m%d}.ndjson"
    max_ids = int(os.getenv("TMDB_MAX_IDS", "200"))

    print(f"Collecting movie details (max {max_ids}) -> {out_path}")

    n_ok = 0
    n_fail = 0

    with out_path.open("w", encoding="utf-8") as f:
        for movie_id in iter_export_ids(export_path, max_ids=max_ids):
            try:
                obj = client.movie_details(movie_id)
                f.write(json.dumps(obj, ensure_ascii=False) + "\n")
                n_ok += 1
            except Exception:
                n_fail += 1

            if (n_ok + n_fail) % 50 == 0:
                print(f"Progress: ok={n_ok} fail={n_fail}")

    print(f"Done: ok={n_ok} fail={n_fail}")
    print(f"Output: {out_path}")


if __name__ == "__main__":
    main()
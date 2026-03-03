from __future__ import annotations

import gzip
import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable

import requests


@dataclass(frozen=True)
class TmdbExportConfig:
    base_url: str = "https://files.tmdb.org/p/exports"
    kind: str = "movie_ids"


def download_daily_export(out_path: Path, export_date: date | None = None) -> Path:
    """
    Download TMDB daily export file for movie IDs.
    Example filename: movie_ids_03_02_2026.json.gz
    """
    cfg = TmdbExportConfig()
    d = export_date or date.today()
    filename = f"{cfg.kind}_{d:%m_%d_%Y}.json.gz"
    url = f"{cfg.base_url}/{filename}"

    out_path.parent.mkdir(parents=True, exist_ok=True)

    r = requests.get(url, stream=True, timeout=60)
    r.raise_for_status()

    with out_path.open("wb") as f:
        for chunk in r.iter_content(chunk_size=1024 * 1024):
            if chunk:
                f.write(chunk)

    return out_path


def iter_export_ids(gz_path: Path, *, max_ids: int | None = None) -> Iterable[int]:
    """
    Each line in the export is a JSON object.
    We'll skip adult titles.
    """
    n = 0
    with gzip.open(gz_path, "rt", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            if obj.get("adult") is True:
                continue
            yield int(obj["id"])
            n += 1
            if max_ids is not None and n >= max_ids:
                return
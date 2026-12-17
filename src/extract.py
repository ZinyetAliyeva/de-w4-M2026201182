"""Discover and extract the personalized API using a page generator."""
import json
import logging
import os
import tempfile
from datetime import date
from pathlib import Path

import requests

from src.retry import get_with_retry

ROOT = Path(os.environ.get("PIPELINE_ROOT", Path(__file__).resolve().parents[1])).resolve()
API_URL = os.environ.get("API_URL", "http://localhost:8000/v1/readings")
STUDENT_ID = "M2026201182"
LOG = logging.getLogger("week4")


def setup_logging():
    log_dir = ROOT / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    LOG.setLevel(logging.INFO)
    if not LOG.handlers:
        formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        file_handler = logging.FileHandler(log_dir / "pipeline.log", encoding="utf-8")
        file_handler.setFormatter(formatter)
        LOG.addHandler(file_handler)
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        LOG.addHandler(console_handler)
        LOG.propagate = False
    return LOG


def checked_day(day):
    return date.fromisoformat(day).isoformat()


def iter_pages(day, per_page=20):
    day = checked_day(day)
    if per_page <= 0:
        raise ValueError("per_page must be positive")
    with requests.Session() as session:
        for page in range(1, 10001):
            response = get_with_retry(session, API_URL, {
                "date": day, "page": page, "per_page": per_page
            })
            data = response.json()
            if data.get("page") != page or not isinstance(data.get("items"), list):
                raise ValueError(f"Invalid response for page {page}")
            items = data["items"]
            yield page, response.content, data
            if len(items) < per_page:
                return
        raise RuntimeError("Pagination did not terminate")


def extract(day, per_page=20):
    setup_logging()
    day = checked_day(day)
    bronze = ROOT / "bronze"
    bronze.mkdir(parents=True, exist_ok=True)
    target = bronze / day
    row_count = data_pages = requests_ok = 0
    city = None
    with tempfile.TemporaryDirectory(prefix=f".{day}-", dir=bronze) as temp:
        stage = Path(temp)
        for page, raw, data in iter_pages(day, per_page):
            (stage / f"page_{page}.json").write_bytes(raw)
            requests_ok += 1
            city = data["city"]
            row_count += len(data["items"])
            data_pages += bool(data["items"])
        if not row_count:
            raise RuntimeError(f"No readings for {day}")
        target.mkdir(parents=True, exist_ok=True)
        for old in target.glob("page_*.json"):
            if not (stage / old.name).exists():
                old.unlink()
        for new in stage.glob("page_*.json"):
            new.replace(target / new.name)
    LOG.info("event=extract student_id=%s date=%s city=%s rows=%d data_pages=%d successful_pages=%d",
             STUDENT_ID, day, city, row_count, data_pages, requests_ok)
    return target

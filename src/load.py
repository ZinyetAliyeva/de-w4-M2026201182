"""Idempotent SQLite load: one row per sensor and day."""
import sqlite3

import pyarrow.parquet as pq
from src.extract import ROOT, LOG, checked_day, setup_logging

DB = ROOT / "gold" / "warehouse.sqlite3"

CREATE = """
CREATE TABLE IF NOT EXISTS gold_readings (
    sensor TEXT NOT NULL, day TEXT NOT NULL, city TEXT NOT NULL,
    avg_temp_c REAL NOT NULL, max_pm25 REAL NOT NULL,
    hours_pm25_gt35 INTEGER NOT NULL CHECK(hours_pm25_gt35 BETWEEN 0 AND 24),
    PRIMARY KEY(sensor, day)
)
"""
UPSERT = """
INSERT INTO gold_readings(sensor, day, city, avg_temp_c, max_pm25, hours_pm25_gt35)
VALUES (?, ?, ?, ?, ?, ?)
ON CONFLICT(sensor, day) DO UPDATE SET
    city=excluded.city, avg_temp_c=excluded.avg_temp_c,
    max_pm25=excluded.max_pm25, hours_pm25_gt35=excluded.hours_pm25_gt35
"""


def load(day):
    setup_logging()
    day = checked_day(day)
    path = ROOT / "gold" / day / "readings.parquet"
    rows = pq.read_table(path).to_pylist()
    DB.parent.mkdir(parents=True, exist_ok=True)
    values = [(r["sensor"], r["day"].isoformat(), r["city"], r["avg_temp_c"],
               r["max_pm25"], r["hours_pm25_gt35"]) for r in rows]
    with sqlite3.connect(DB, timeout=30) as conn:
        conn.execute(CREATE)
        before = conn.execute("SELECT COUNT(*) FROM gold_readings").fetchone()[0]
        conn.executemany(UPSERT, values)
        after = conn.execute("SELECT COUNT(*) FROM gold_readings").fetchone()[0]
    LOG.info("event=load date=%s upserts=%d total_before=%d total_after=%d",
             day, len(values), before, after)
    return after


def counts():
    with sqlite3.connect(DB, timeout=30) as conn:
        return conn.execute("SELECT COUNT(*) FROM gold_readings").fetchone()[0]

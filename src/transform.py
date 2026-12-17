"""Validate Bronze readings and write typed Silver and Gold Parquet."""
import json
from datetime import datetime

import pyarrow as pa
import pyarrow.parquet as pq
from src.extract import ROOT, LOG, checked_day, setup_logging

SILVER_SCHEMA = pa.schema([
    ("sensor", pa.string()), ("city", pa.string()),
    ("ts", pa.timestamp("s")), ("temp_c", pa.float64()),
    ("pm25", pa.float64())
])
GOLD_SCHEMA = pa.schema([
    ("sensor", pa.string()), ("day", pa.date32()), ("city", pa.string()),
    ("avg_temp_c", pa.float64()), ("max_pm25", pa.float64()),
    ("hours_pm25_gt35", pa.int32())
])


def write_partition(rows, schema, layer, day):
    path = ROOT / layer / day / "readings.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    pq.write_table(pa.Table.from_pylist(rows, schema=schema), temp)
    temp.replace(path)
    return path


def transform(day):
    setup_logging()
    day = checked_day(day)
    bronze = ROOT / "bronze" / day
    paths = sorted(bronze.glob("page_*.json"), key=lambda p: int(p.stem.split("_")[-1]))
    if not paths:
        raise FileNotFoundError(f"No Bronze pages for {day}")
    rows = []
    seen = set()
    for path in paths:
        body = json.loads(path.read_bytes())
        for item in body["items"]:
            ts = datetime.fromisoformat(item["ts"])
            if ts.date().isoformat() != day or ts.minute or ts.second or ts.microsecond:
                raise ValueError(f"Invalid hourly timestamp: {ts}")
            key = (str(item["sensor"]), ts)
            if key in seen:
                raise ValueError(f"Duplicate sensor/hour: {key}")
            seen.add(key)
            row = {"sensor": key[0], "city": str(item["city"]), "ts": ts,
                   "temp_c": float(item["temp_c"]), "pm25": float(item["pm25"])}
            if row["pm25"] < 0:
                raise ValueError("PM2.5 must be non-negative")
            rows.append(row)
    if not rows:
        raise ValueError("No readings to transform")
    groups = {}
    for row in rows:
        groups.setdefault(row["sensor"], []).append(row)
    gold = []
    for sensor, readings in sorted(groups.items()):
        if len(readings) != 24:
            raise ValueError(f"{sensor}: expected 24 hourly readings")
        if len({r["city"] for r in readings}) != 1:
            raise ValueError(f"{sensor}: inconsistent city")
        gold.append({"sensor": sensor, "day": datetime.fromisoformat(day).date(),
                     "city": readings[0]["city"],
                     "avg_temp_c": sum(r["temp_c"] for r in readings) / len(readings),
                     "max_pm25": max(r["pm25"] for r in readings),
                     "hours_pm25_gt35": sum(r["pm25"] > 35 for r in readings)})
    write_partition(rows, SILVER_SCHEMA, "silver", day)
    result = write_partition(gold, GOLD_SCHEMA, "gold", day)
    LOG.info("event=transform date=%s silver_rows=%d gold_rows=%d", day, len(rows), len(gold))
    return result

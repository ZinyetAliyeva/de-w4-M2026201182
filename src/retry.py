"""Retry transient API failures, respecting HTTP Retry-After."""
import logging
import os
import random
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import requests

ROOT_LOG = logging.getLogger("week4")


def retry_after_seconds(value):
    if not value:
        return 0.0
    try:
        return max(0.0, float(value))
    except ValueError:
        try:
            stamp = parsedate_to_datetime(value)
            if stamp.tzinfo is None:
                stamp = stamp.replace(tzinfo=timezone.utc)
            return max(0.0, (stamp - datetime.now(timezone.utc)).total_seconds())
        except (TypeError, ValueError, OverflowError):
            return 0.0


def get_with_retry(session, url, params, *, max_attempts=None, timeout=10):
    max_attempts = max_attempts if max_attempts is not None else int(os.getenv("MAX_ATTEMPTS", "8"))
    base = float(os.getenv("BACKOFF_BASE", "1"))
    cap = float(os.getenv("BACKOFF_CAP", "30"))
    if max_attempts < 1 or base <= 0 or cap <= 0:
        raise ValueError("Retry settings must be positive")
    for attempt in range(1, max_attempts + 1):
        after = 0.0
        error = None
        try:
            response = session.get(url, params=params, timeout=timeout)
        except (requests.ConnectionError, requests.Timeout) as exc:
            error = exc
            status = "network_error"
        else:
            status = response.status_code
            if status in (429, 503):
                after = retry_after_seconds(response.headers.get("Retry-After"))
                error = requests.HTTPError(f"HTTP {status}", response=response)
        ROOT_LOG.info("event=request date=%s page=%s attempt=%d status=%s",
                      params["date"], params["page"], attempt, status)
        if error is None:
            response.raise_for_status()
            return response
        if attempt == max_attempts:
            ROOT_LOG.error("event=exhausted date=%s page=%s attempts=%d",
                           params["date"], params["page"], attempt)
            raise error
        # Full jitter reduces simultaneous retries. Retry-After is a minimum.
        delay = max(after, random.uniform(0, min(cap, base * 2 ** (attempt - 1))))
        ROOT_LOG.info("event=retry date=%s page=%s status=%s wait_seconds=%.3f",
                      params["date"], params["page"], status, delay)
        time.sleep(delay)
    raise RuntimeError("unreachable")

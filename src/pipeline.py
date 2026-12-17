"""CLI: run the full pipeline and prove repeated execution is idempotent."""
import argparse
from datetime import date, timedelta

from src.extract import extract, setup_logging, STUDENT_ID, LOG
from src.transform import transform
from src.load import load, counts


def run(day):
    setup_logging()
    LOG.info("event=run_start student_id=%s date=%s", STUDENT_ID, day)
    extract(day)
    transform(day)
    result = load(day)
    LOG.info("event=run_success date=%s total_rows=%d", day, result)
    return result


def prove_idempotence(day):
    run(day)
    first = counts()
    run(day)
    second = counts()
    LOG.info("event=idempotence date=%s count_first=%d count_second=%d pass=%s",
             day, first, second, first == second)
    if first != second:
        raise AssertionError(f"COUNT(*) changed: {first} → {second}")
    print(f"ID={STUDENT_ID} date={day} COUNT(*) first={first} second={second} PASS")


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    daily = sub.add_parser("run")
    daily.add_argument("day")
    backfill = sub.add_parser("backfill")
    backfill.add_argument("start")
    backfill.add_argument("end")
    proof = sub.add_parser("prove")
    proof.add_argument("day")
    args = parser.parse_args()
    if args.command == "run":
        run(args.day)
    elif args.command == "prove":
        prove_idempotence(args.day)
    else:
        curr, end = date.fromisoformat(args.start), date.fromisoformat(args.end)
        if curr > end:
            parser.error("start must be <= end")
        while curr <= end:
            run(curr.isoformat())
            curr += timedelta(days=1)


if __name__ == "__main__":
    main()

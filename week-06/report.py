import argparse
import csv
import logging
import os
import sys
from datetime import date

VERSION = "0.1.0"

DEFAULTS = {
    "source": "~/de-bootcamp/ostad-de-bootcamp/module-06/data/sales_week3.csv",
    "top": 5,
    "by": "revenue",
    "group": "item",
}

COLUMNS = ["order_id", "order_date", "customer_name", "item_name",
           "quantity", "amount", "payment", "status"]

GROUP_COLUMN = {
    "item": "item_name",
    "customer": "customer_name",
    "payment": "payment",
}

log = logging.getLogger("report")


class BadRecordError(Exception):
    pass


def setup_logging(level_name):
    log.setLevel(logging.DEBUG)
    log.handlers.clear()
    to_screen = logging.StreamHandler()
    to_screen.setLevel(getattr(logging, level_name))
    to_screen.setFormatter(logging.Formatter("   %(levelname)-8s %(message)s"))
    log.addHandler(to_screen)


def parse_row(row):
    if len(row) != len(COLUMNS):
        raise BadRecordError(f"expected {len(COLUMNS)} fields, got {len(row)}")

    rec = {}
    for name, value in zip(COLUMNS, row):
        rec[name] = value.strip()

    if not rec["order_id"]:
        raise BadRecordError("order_id is empty")

    try:
        date.fromisoformat(rec["order_date"])
    except ValueError as err:
        raise BadRecordError(f"bad date: {rec['order_date']!r}") from err

    try:
        rec["quantity"] = int(rec["quantity"])
    except ValueError as err:
        raise BadRecordError(
            f"quantity is not a number: {rec['quantity']!r}") from err

    if rec["quantity"] <= 0:
        raise BadRecordError(f"quantity is zero or negative: {rec['quantity']}")

    try:
        rec["amount"] = float(rec["amount"])
    except ValueError as err:
        raise BadRecordError(f"amount is not a number: {rec['amount']!r}") from err

    return rec


def read_rows(path, include_cancelled=False):
    with open(path, encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh))

    kept = []
    dropped = 0
    cancelled = 0

    for offset, row in enumerate(rows[1:]):
        line_no = offset + 2
        try:
            rec = parse_row(row)
        except BadRecordError as err:
            dropped = dropped + 1
            log.error("line %d dropped — %s", line_no, err)
            continue
        if rec["status"].lower() == "cancelled":
            cancelled = cancelled + 1
            if not include_cancelled:
                continue
        kept.append(rec)

    return kept, dropped, cancelled


def rank(records, group, by, top):
    totals = {}
    for rec in records:
        key = rec[GROUP_COLUMN[group]]
        if by == "revenue":
            value = rec["amount"]
        else:
            value = rec["quantity"]
        totals[key] = totals.get(key, 0) + value

    pairs = []
    for key in totals:
        pairs.append((key, round(totals[key], 2)))

    pairs.sort(key=lambda pair: (-pair[1], pair[0]))
    return pairs[:top]


def as_table(pairs, group, by):
    lines = [f"{'rank':>4}  {group:<22}{by:>9}"]
    for index, pair in enumerate(pairs, start=1):
        name, value = pair
        cell = f"{value:>9.2f}" if by == "revenue" else f"{value:>9d}"
        lines.append(f"{index:>4}  {name:<22}{cell}")
    return "\n".join(lines)


def build_parser():
    parser = argparse.ArgumentParser(
        prog="report.py",
        description="Rank ThelaGari sales by revenue or quantity.",
    )
    parser.add_argument("--source", help="CSV file to read")
    parser.add_argument("--top", type=int, help="how many rows to show")
    parser.add_argument("--by", choices=["revenue", "quantity"],
                        help="what to rank on")
    parser.add_argument("--group", choices=["item", "customer", "payment"],
                        help="what to group by")
    parser.add_argument("--include-cancelled", action="store_true",
                        help="count cancelled orders too")
    parser.add_argument("--format", choices=["table", "json", "csv"],
                        default="table", help="how to print the result")
    parser.add_argument("--out", help="write the result to this file")
    parser.add_argument("--config", default="week-06/config.yaml",
                        help="YAML file with default settings")
    parser.add_argument("--log-level", choices=["DEBUG", "INFO", "WARNING", "ERROR"],
                        default="WARNING", help="how much to show on screen")
    parser.add_argument("--version", action="version",
                        version="ThelaGari report " + VERSION)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    setup_logging(args.log_level)

    settings = dict(DEFAULTS)
    if args.source is not None:
        settings["source"] = args.source
    if args.top is not None:
        settings["top"] = args.top
    if args.by is not None:
        settings["by"] = args.by
    if args.group is not None:
        settings["group"] = args.group

    source = os.path.expanduser(settings["source"])
    if not os.path.exists(source):
        print("source file not found: " + source, file=sys.stderr)
        return 2

    records, dropped, cancelled = read_rows(source, args.include_cancelled)
    pairs = rank(records, settings["group"], settings["by"], settings["top"])
    text = as_table(pairs, settings["group"], settings["by"])

    total = round(sum(rec["amount"] for rec in records), 2)

    print(text)
    print(f"\n{len(records)} rows counted · {dropped} dropped · "
          f"{cancelled} cancelled · total BDT {total:.2f}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

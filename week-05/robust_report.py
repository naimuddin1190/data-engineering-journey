import csv
import logging
import os
from datetime import date

BASE_DIR = os.path.expanduser("~/data-engineering-journey/week-05")
SOURCE = os.path.join(BASE_DIR, "sales_week3_dirty.csv")
OUT_DIR = os.path.join(BASE_DIR, "output")
PAYMENTS = ["bkash", "nagad", "rocket", "card", "cash on delivery"]
LIMIT = 5.0


class BadRecordError(Exception):
    pass


class MissingFieldError(BadRecordError):
    pass


class BadValueError(BadRecordError):
    pass


class DuplicateOrderError(BadRecordError):
    pass


def setup_logging():
    logger = logging.getLogger("robust_report")
    logger.setLevel(logging.DEBUG)

    file_handler = logging.FileHandler(os.path.join(OUT_DIR, "pipeline.log"), mode="w", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)-7s %(message)s"))

    screen_handler = logging.StreamHandler()
    screen_handler.setLevel(logging.WARNING)
    screen_handler.setFormatter(logging.Formatter("   %(levelname)-7s %(message)s"))

    logger.addHandler(file_handler)
    logger.addHandler(screen_handler)
    return logger


def parse_row(row, seen_ids):
    if len(row) != 8:
        raise MissingFieldError(f"expected 8 columns, got {len(row)}")

    order_id = row[0].strip()
    order_date = row[1].strip()
    customer_name = " ".join(row[2].split())
    item_name = row[3].strip()
    quantity_text = row[4].strip()
    amount_text = row[5].strip()
    payment = row[6].strip().lower()
    status = row[7].strip().lower()

    if order_id == "":
        raise MissingFieldError("order_id is empty")
    if customer_name == "":
        raise MissingFieldError("customer_name is empty")
    if order_id in seen_ids:
        raise DuplicateOrderError(f"{order_id} was already seen")

    try:
        date.fromisoformat(order_date)
    except ValueError:
        raise BadValueError(f"order_date is not a real date: {order_date}")

    try:
        quantity = int(quantity_text)
    except ValueError:
        raise BadValueError(f"quantity is not a whole number: {quantity_text}")
    if quantity <= 0:
        raise BadValueError(f"quantity must be above 0: {quantity}")

    try:
        amount = float(amount_text)
    except ValueError:
        raise BadValueError(f"amount is not a number: '{amount_text}'")

    if payment not in PAYMENTS:
        raise BadValueError(f"unknown payment: {payment}")

    record = {}
    record["order_id"] = order_id
    record["order_date"] = order_date
    record["customer_name"] = customer_name
    record["item_name"] = item_name
    record["quantity"] = quantity
    record["amount"] = amount
    record["payment"] = payment
    record["status"] = status
    return record


def write_rejected(rejected, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["line_no", "error_type", "reason"])
        writer.writeheader()
        for item in rejected:
            writer.writerow(item)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    logger = setup_logging()

    seen_ids = set()
    good = []
    rejected = []
    error_counts = {}
    total = 0
    cancelled = 0
    sales = 0.0

    with open(SOURCE, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)
        line_no = 1
        for row in reader:
            line_no += 1
            total += 1
            try:
                record = parse_row(row, seen_ids)
            except BadRecordError as err:
                error_type = type(err).__name__
                logger.error(f"line {line_no}: {error_type} - {err}")
                item = {}
                item["line_no"] = line_no
                item["error_type"] = error_type
                item["reason"] = str(err)
                rejected.append(item)
                error_counts[error_type] = error_counts.get(error_type, 0) + 1
            else:
                seen_ids.add(record["order_id"])
                good.append(record)
                logger.debug(f"line {line_no}: accepted {record['order_id']}")
                if record["status"] == "cancelled":
                    cancelled += 1
                else:
                    sales += record["amount"]

    write_rejected(rejected, os.path.join(OUT_DIR, "rejected.csv"))

    failure_rate = len(rejected) / total * 100

    print()
    print(f"  Total rows     : {total}")
    print(f"  Good rows      : {len(good)}  (of which cancelled: {cancelled})")
    print(f"  Rejected rows  : {len(rejected)}")
    print(f"  Sales amount   : Tk {sales:.2f}   (cancelled not counted)")
    for error_type in error_counts:
        print(f"    {error_type:<20}: {error_counts[error_type]}")
    if failure_rate > LIMIT:
        logger.warning(f"failure rate {failure_rate:.1f}% is above the {LIMIT:.0f}% limit")
        print(f"  Failure rate   : {failure_rate:.1f}%  (limit {LIMIT:.0f}%) -> ABOVE LIMIT - check before publishing")
    else:
        print(f"  Failure rate   : {failure_rate:.1f}%  (limit {LIMIT:.0f}%) -> OK")


if __name__ == "__main__":
    main()

import csv
import os

import item_report

OUT_DIR = os.path.expanduser("~/data-engineering-journey/week-04/output")

FIELDS = ["order_id", "order_date", "customer_name", "item_name", "quantity", "amount", "payment", "status"]


def write_clean(records, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for rec in records:
            writer.writerow(rec)


def write_summary(records, path):
    totals = item_report.totals_by(records, "item_name")
    counts = item_report.counts_by(records, "item_name")
    names = list(totals.keys())
    names.sort()

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["item_name", "orders", "total_amount"])
        writer.writeheader()
        for name in names:
            row = {}
            row["item_name"] = name
            row["orders"] = counts[name]
            row["total_amount"] = round(totals[name], 2)
            writer.writerow(row)
    return len(names)


def main():
    records = item_report.load_records(item_report.DATA_PATH)

    clean_path = os.path.join(OUT_DIR, "sales_week2_clean.csv")
    summary_path = os.path.join(OUT_DIR, "item_summary.csv")

    write_clean(records, clean_path)
    item_count = write_summary(records, summary_path)

    print(f"লেখা হলো: week-04/output/sales_week2_clean.csv  ({len(records)}টা সারি + হেডার)")
    print(f"লেখা হলো: week-04/output/item_summary.csv       ({item_count}টা সারি + হেডার)")
    print()

    expected = 0.0
    for rec in records:
        expected += rec["amount"]

    total = 0.0
    count = 0
    with open(clean_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            total += float(row["amount"])
            count += 1

    print(f"CSV থেকে ফেরত পড়লাম: {count}টা record")
    if round(total, 2) == round(expected, 2):
        print(f"সব মিলিয়ে: {item_report.taka(total)}   ← মিলে গেছে")
    else:
        print(f"সব মিলিয়ে: {item_report.taka(total)}   ← মিলছে না")


if __name__ == "__main__":
    main()

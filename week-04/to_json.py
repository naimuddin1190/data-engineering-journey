import json
import os

import item_report

OUT_DIR = os.path.expanduser("~/data-engineering-journey/week-04/output")


def rounded(numbers):
    result = {}
    for key in numbers:
        result[key] = round(numbers[key], 2)
    return result


def main():
    total_lines = len(item_report.read_lines(item_report.DATA_PATH))
    records = item_report.load_records(item_report.DATA_PATH)

    by_item = rounded(item_report.totals_by(records, "item_name"))
    by_date = rounded(item_report.totals_by(records, "order_date"))
    counts = item_report.counts_by(records, "item_name")

    grand_total = 0.0
    top_name = ""
    top_total = 0.0
    for name in by_item:
        grand_total += by_item[name]
        if by_item[name] > top_total:
            top_name = name
            top_total = by_item[name]

    top_item = {}
    top_item["item_name"] = top_name
    top_item["orders"] = counts[top_name]
    top_item["total_amount"] = top_total

    report = {}
    report["company"] = "ThelaGari"
    report["week"] = "2026-10-12 → 2026-10-18"
    report["counted"] = len(records)
    report["cancelled"] = total_lines - len(records)
    report["grand_total"] = round(grand_total, 2)
    report["top_item"] = top_item
    report["by_item"] = by_item
    report["by_date"] = by_date

    path = os.path.join(OUT_DIR, "report_week2.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    print("লেখা হলো: week-04/output/report_week2.json")

    with open(path, encoding="utf-8") as fh:
        report = json.load(fh)

    print(type(report["grand_total"]))
    print(report["top_item"]["item_name"])


if __name__ == "__main__":
    main()

import os

DATA_PATH = os.path.expanduser("~/de-bootcamp/ostad-de-bootcamp/module-04/data/raw_sales_week2.txt")


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return f.readlines()


def clean_amount(text):
    return float(text.replace("৳", "").replace(",", "").strip())


def taka(amount):
    return f"৳{amount:.2f}"


def parse_record(line):
    parts = line.split(";")
    record = {}
    record["order_id"] = parts[0].strip().upper()
    record["order_date"] = parts[1].strip()
    record["customer_name"] = " ".join(parts[2].split()).title()
    record["item_name"] = parts[3].strip()
    record["quantity"] = int(parts[4].strip())
    record["amount"] = clean_amount(parts[5])
    record["payment"] = parts[6].strip().lower()
    record["status"] = parts[7].strip().lower()
    return record


def load_records(path):
    lines = read_lines(path)
    records = []
    for line in lines:
        record = parse_record(line)
        if record["status"] != "cancelled":
            records.append(record)
    return records


def totals_by(records, key):
    totals = {}
    for rec in records:
        name = rec[key]
        totals[name] = totals.get(name, 0.0) + rec["amount"]
    return totals


def counts_by(records, key):
    counts = {}
    for rec in records:
        name = rec[key]
        counts[name] = counts.get(name, 0) + 1
    return counts


def main():
    total_lines = len(read_lines(DATA_PATH))
    records = load_records(DATA_PATH)
    cancelled = total_lines - len(records)

    totals = totals_by(records, "item_name")
    counts = counts_by(records, "item_name")

    grand_total = 0.0
    best_name = ""
    best_total = 0.0
    for name in totals:
        grand_total += totals[name]
        if totals[name] > best_total:
            best_name = name
            best_total = totals[name]

    print(f"মোট লাইন: {total_lines}টা  ·  বাতিল: {cancelled}টা  ·  হিসাবে: {len(records)}টা")
    print()
    print("পণ্য ধরে হিসাব")
    for name in totals:
        print(f"   {name:<20} {counts[name]}টা   {taka(totals[name])}")
    print(f"   {'সব মিলিয়ে':<20} {len(records)}টা   {taka(grand_total)}")
    print()
    print(f"সবচেয়ে বেশি বিক্রি: {best_name} — {taka(best_total)} ({counts[best_name]}টা অর্ডার)")


if __name__ == "__main__":
    main()

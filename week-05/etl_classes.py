import csv
import json
import logging
import time
import os
from abc import ABC, abstractmethod

import robust_report

CLEAN_FIELDS = ["order_id", "order_date", "customer_name", "item_name", "quantity", "amount", "payment", "status"]


class Extractor(ABC):
    @abstractmethod
    def extract(self):
        pass


class Transformer(ABC):
    def __init__(self):
        self.rejected = []

    @abstractmethod
    def transform(self, pairs):
        pass


class Loader(ABC):
    @abstractmethod
    def load(self, rows):
        pass


class CsvExtractor(Extractor):
    def __init__(self, path):
        self.path = path
        self.rows_read = 0

    def extract(self):
        pairs = []
        with open(self.path, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader)
            line_no = 1
            for row in reader:
                line_no += 1
                pairs.append((line_no, row))
        self.rows_read = len(pairs)
        return pairs


class WeekTransformer(Transformer):
    def __init__(self, logger):
        super().__init__()
        self.seen_ids = set()
        self.logger = logger

    def transform(self, pairs):
        good = []
        for line_no, row in pairs:
            try:
                record = robust_report.parse_row(row, self.seen_ids)
            except robust_report.BadRecordError as err:
                error_type = type(err).__name__
                self.logger.error(f"line {line_no}: {error_type} - {err}")
                item = {}
                item["line_no"] = line_no
                item["error_type"] = error_type
                item["reason"] = str(err)
                self.rejected.append(item)
            else:
                self.seen_ids.add(record["order_id"])
                self.logger.debug(f"line {line_no}: accepted {record['order_id']}")
                good.append(record)
        return good


class CsvLoader(Loader):
    def __init__(self, path):
        self.path = path

    def load(self, rows):
        with open(self.path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CLEAN_FIELDS)
            writer.writeheader()
            for row in rows:
                writer.writerow(row)


class RejectLoader(Loader):
    def __init__(self, path):
        self.path = path

    def load(self, rows):
        robust_report.write_rejected(rows, self.path)


class Pipeline:
    def __init__(self, extractor, transformer, loaders, reject_loader):
        self.extractor = extractor
        self.transformer = transformer
        self.loaders = loaders
        self.reject_loader = reject_loader

    def run(self):
        pairs = self.extractor.extract()
        good = self.transformer.transform(pairs)
        for loader in self.loaders:
            loader.load(good)
        self.reject_loader.load(self.transformer.rejected)
        return good


def main():
    os.makedirs(robust_report.OUT_DIR, exist_ok=True)
    logger = robust_report.setup_logging()

    extractor = CsvExtractor(robust_report.SOURCE)
    transformer = WeekTransformer(logger)
    clean_loader = CsvLoader(os.path.join(robust_report.OUT_DIR, "orders_week3_clean.csv"))
    reject_loader = RejectLoader(os.path.join(robust_report.OUT_DIR, "rejected.csv"))

    pipeline = Pipeline(extractor, transformer, [clean_loader], reject_loader)
    good = pipeline.run()

    cancelled = 0
    sales = 0.0
    for record in good:
        if record["status"] == "cancelled":
            cancelled += 1
        else:
            sales += record["amount"]

    print()
    print(f"  Total rows     : {extractor.rows_read}")
    print(f"  Good rows      : {len(good)}  (of which cancelled: {cancelled})")
    print(f"  Rejected rows  : {len(transformer.rejected)}")
    print(f"  Sales amount   : Tk {sales:.2f}   (cancelled not counted)")


class TransientError(Exception):
    pass


class FlakyCsvExtractor(CsvExtractor):
    def __init__(self, path, fail_times=2):
        super().__init__(path)
        self.fail_times = fail_times
        self.calls = 0

    def extract(self):
        self.calls += 1
        if self.calls <= self.fail_times:
            raise TransientError("network drive not available")
        return super().extract()


class RetryingExtractor(Extractor):
    def __init__(self, inner, logger, max_tries=4, delay=0.1):
        self.inner = inner
        self.logger = logger
        self.max_tries = max_tries
        self.delay = delay
        self.attempts = 0

    def extract(self):
        wait = self.delay
        for attempt in range(1, self.max_tries + 1):
            self.attempts = attempt
            try:
                return self.inner.extract()
            except TransientError as err:
                if attempt == self.max_tries:
                    raise
                self.logger.warning(f"Attempt {attempt} failed ({err}) - retrying in {wait} s")
                time.sleep(wait)
                wait = wait * 2


class JsonLoader(Loader):
    def __init__(self, path):
        self.path = path

    def load(self, rows):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=2)


def run_level3():
    logger = logging.getLogger("robust_report")

    flaky = FlakyCsvExtractor(robust_report.SOURCE)
    extractor = RetryingExtractor(flaky, logger)
    transformer = WeekTransformer(logger)
    clean_loader = CsvLoader(os.path.join(robust_report.OUT_DIR, "orders_week3_clean.csv"))
    json_loader = JsonLoader(os.path.join(robust_report.OUT_DIR, "orders_week3_clean.json"))
    reject_loader = RejectLoader(os.path.join(robust_report.OUT_DIR, "rejected.csv"))

    pipeline = Pipeline(extractor, transformer, [clean_loader, json_loader], reject_loader)
    good = pipeline.run()

    print()
    print(f"  Level 3: {flaky.rows_read} rows read after {extractor.attempts} attempts, {len(good)} good rows")


if __name__ == "__main__":
    main()
    run_level3()

# Week 05 — Exceptions, Logging, ETL Classes

তিনটা লেভেলই করেছি।

- Level 1 (robust_report.py): নষ্ট ডেটা ফাইল পড়ে, ভুল সারি log করে বাদ দেয়, প্রোগ্রাম থামে না। ৩০টা সারির ৮টা বাদ গেছে (লাইন 4, 7, 9, 12, 16, 20, 25, 28), বিক্রি Tk 19564.25।
- Level 2 (etl_classes.py): একই কাজ Extractor, Transformer, Loader আর Pipeline class দিয়ে। সংখ্যা Level 1-এর সাথে হুবহু এক।
- Level 3: FlakyCsvExtractor, RetryingExtractor আর JsonLoader। Pipeline, WeekTransformer, CsvLoader একটুও বদলাইনি।

আটকেছিলাম: .gitignore-এ *.csv থাকায় sales_week3_dirty.csv commit হচ্ছিল না, git add -f দিয়ে ঠিক করেছি।

## RetryingExtractor নিয়ে

RetryingExtractor নিজে একটা Extractor, আবার ভেতরে আরেকটা Extractor রাখে। তাই Pipeline-এর কাছে সে অন্য যেকোনো extractor-এর মতোই, আর retry-এর কাজটা আলাদা জায়গায় থাকে।

ভবিষ্যতে ApiExtractor এলে RetryingExtractor(ApiExtractor(...)) লিখলেই retry পাওয়া যাবে, কোনো কিছু না বদলিয়ে।

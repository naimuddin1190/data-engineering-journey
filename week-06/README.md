# Week 06 — Config-driven reporting CLI

## ১. fresh clone থেকে চালানোর কমান্ড

```
git clone https://github.com/naimuddin1190/data-engineering-journey.git
cd data-engineering-journey
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp week-06/.env.example week-06/.env
python3 week-06/report.py
```

ডেটা ফাইল (`sales_week3.csv`) course repo-তে থাকে। config.yaml-এর পথ অনুযায়ী course repo `~/de-bootcamp/ostad-de-bootcamp`-এ থাকতে হবে। অন্য জায়গায় থাকলে `--source` দিয়ে পথ দিতে হবে।

## ২. precedence: defaults < config.yaml < environment < flags

config.yaml-এ `top: 5` আছে।

flag জেতে:

```
python3 week-06/report.py --top 2
```
```
rank  item                    revenue
   1  Ilish 1kg               4560.00
   2  Miniket Chal 5kg        4341.75

17 rows counted · 6 dropped · 1 cancelled · total BDT 14030.75
```

env জেতে config.yaml-এর উপরে:

```
REPORT_TOP=3 python3 week-06/report.py
```
```
rank  item                    revenue
   1  Ilish 1kg               4560.00
   2  Miniket Chal 5kg        4341.75
   3  Apel 1kg                1657.50

17 rows counted · 6 dropped · 1 cancelled · total BDT 14030.75
```

flag এখনও env-কে হারায়:

```
REPORT_TOP=3 python3 week-06/report.py --top 2
```
```
rank  item                    revenue
   1  Ilish 1kg               4560.00
   2  Miniket Chal 5kg        4341.75

17 rows counted · 6 dropped · 1 cancelled · total BDT 14030.75
```

DEBUG লাইনে দেখা যায় কোন setting কোথা থেকে এসেছে:

```
   DEBUG    source = ~/de-bootcamp/ostad-de-bootcamp/module-06/data/sales_week3.csv  (from config.yaml)
   DEBUG    top = 2  (from command line)
   DEBUG    by = revenue  (from config.yaml)
   DEBUG    group = item  (from config.yaml)
   INFO     API key: sk-demo...3f9a
```

## ৩. git status (.env লুকানো আছে)

`week-06/.env.example` তালিকায় আছে, `week-06/.env` নেই:

```
Untracked files:
        requirements.txt
        week-06/.env.example
        week-06/config.yaml
```

## ৪. প্রায় hard-code করে ফেলেছিলাম

আমি প্রায় ডেটা ফাইলের পথটা কোডের ভেতরে hard-code করে ফেলেছিলাম। প্রথমে report.py-তে নিজের কম্পিউটারের পথ ~/de-bootcamp/ostad-de-bootcamp/module-06/data/sales_week3.csv সরাসরি লিখে দিয়েছিলাম, আর এটা আমার কম্পিউটারে ঠিকই চলছিল। পরে বুঝলাম অন্য কেউ repo clone করলে তার কম্পিউটারে এই পথ নাও থাকতে পারে, তখন কোড বদলাতে হতো। তাই পথটা config.yaml-এ নিয়ে গেছি। এখন কোড না বদলিয়ে config.yaml, REPORT_SOURCE বা --source দিয়ে পথ বদলানো যায়।

# Experiments

## Experiment 1: The same city twice
My guess: Khulna দুইবার থাকলে Khulna-র সব order দুইবার করে আসবে, তাই row বাড়বে। টাকাও বাড়বে, কারণ একই টাকা দুইবার গোনা হবে। প্রতিটা Khulna order-এর জন্য একটা করে বাড়তি row হবে।
Real output:
```
rows before: 1110
rows after: 1235
total now: 847298.25  real total: 755196.25
```
Why: আমার guess মিলেছে। Khulna-র line দুইবার থাকায় প্রতিটা Khulna order merge-এ দুইটা match পেয়েছে, তাই row 1110 থেকে 1235 হয়েছে, মানে 125টা বাড়তি row। বাড়তি row গুলোতে একই টাকা আবার গোনা হয়েছে, তাই total 92102.00 বেড়ে গেছে। এটা ঠিক Khulna-র Tamim-এর আসল total-এর সমান।

## Experiment 2: Forget one line
My guess: total একই হবে না। No manager-এর টাকা বাদ পড়বে, মানে প্রায় 79615.50 কম হবে। আমার মনে হচ্ছে manager না থাকলে groupby ওই row গুলো ধরে না।
Real output:
```
manager
Arif     373339.50
Nasir     57392.75
Rima     103148.50
Sumon     49598.00
Tamim     92102.00
table total: 675580.75  real total: 755196.25
missing: 79615.5
```
Why: আমার guess মিলেছে। `fillna("No manager")` না থাকলে ফাঁকা manager (NaN) groupby-তে বাদ পড়ে যায়, তাই Barishal আর city ফাঁকা customer-দের টাকা table-এ আসেনি। 79615.50 টাকা কম পড়েছে, যেটা আগের No manager-এর টাকার সমান। কোনো error আসেনি বলে ভুলটা চুপচাপ থেকে যেত।

## Experiment 3: The wrong clock
My guess: total একই থাকবে, কারণ order গুলো তো একই, শুধু মাস বদলাবে। Dhaka UTC থেকে ৬ ঘণ্টা এগিয়ে, তাই মাসের শেষের রাতের কিছু order পরের মাসে চলে যাবে।
Real output:
```
utc total: 755196.25  real total: 755196.25
14
       order_id        ordered_at_utc          ordered_at_dhaka month_utc   month
261   ORD308877  2026-09-30T19:13:00Z 2026-10-01 01:13:00+06:00   2026-09 2026-10
```
Why: আমার guess মিলেছে। total একই আছে কারণ order আর টাকা একই, শুধু মাসের লেবেল বদলেছে। 14টা order অন্য মাসে গেছে। যেমন ORD308877 UTC-তে 30 সেপ্টেম্বর 19:13, কিন্তু Dhaka-তে 6 ঘণ্টা যোগ হয়ে 1 অক্টোবর 01:13 হয়, তাই UTC table-এ সেপ্টেম্বরে আর Dhaka table-এ অক্টোবরে পড়ে। একই কারণে Dhaka সময়ে 2027-01 নামে একটা বাড়তি মাস এসেছিল, UTC-তে সেটা ছিল না।

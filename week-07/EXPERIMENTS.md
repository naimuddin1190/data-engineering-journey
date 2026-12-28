# Experiments

## Experiment 1: The same city twice
My guess: Khulna দুইবার থাকলে Khulna-র সব order দুইবার করে আসবে, তাই row বাড়বে। টাকাও বাড়বে, কারণ একই টাকা দুইবার গোনা হবে। প্রতিটা Khulna order-এর জন্য একটা করে বাড়তি row হবে।
Real output:
Why:

## Experiment 2: Forget one line
My guess: total একই হবে না। No manager-এর টাকা বাদ পড়বে, মানে প্রায় 79615.50 কম হবে। আমার মনে হচ্ছে manager না থাকলে groupby ওই row গুলো ধরে না।
Real output:
Why:

## Experiment 3: The wrong clock
My guess: total একই থাকবে, কারণ order গুলো তো একই, শুধু মাস বদলাবে। Dhaka UTC থেকে ৬ ঘণ্টা এগিয়ে, তাই মাসের শেষের রাতের কিছু order পরের মাসে চলে যাবে।
Real output:
Why:

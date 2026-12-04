# টুলস

## `build_status.py`
হ্যান্ডঅফ ফোল্ডারের `completed/essays/`, `arabic_source/` এবং মূল প্রকল্পের `web/public/data/topics/` পড়ে নিম্নলিখিত ফাইল তৈরি/রিফ্রেশ করে:

- `STATUS.json`
- `reports/সম্পূর্ণ_তালিকা.csv`
- `reports/সম্পূর্ণ_তালিকা.md`
- `reports/যাচাই_রিপোর্ট.txt`
- `remaining/review_queue.csv`

চালান:

```powershell
python tools\build_status.py
```

## `validate_topic_essays.py`
মূল ভ্যালিডেটর। হ্যান্ডঅফ ফোল্ডারে এটি স্বয়ংক্রিয়ভাবে `completed/essays/` ও `arabic_source/` ব্যবহার করে।

```powershell
python tools\validate_topic_essays.py
```

## `build_bahouth_stores.py`
মূল প্রকল্পের ওয়েব টপিক-স্টোর (`web/public/data/topics/`) তৈরির স্ক্রিপ্ট। হ্যান্ডঅফ ফোল্ডারে এটি চালালে `web/` কাঠামো এখানে তৈরি হবে; সাধারণত মূল প্রকল্পে চালানো উচিত।

## `gen_topic_essays_hq.py`, `gen_topic_essays_all.py`
পুরোনো জেনারেশন স্ক্রিপ্ট—রেফারেন্স হিসেবে রাখা হয়েছে। এগুলো দিয়ে বিদ্যমান ভালো প্রবন্ধ প্রতিস্থাপন করার আগে যাচাই করুন।

## `bahouth_common.py`
`build_bahouth_stores.py`-এর সহায়ক মডিউল।

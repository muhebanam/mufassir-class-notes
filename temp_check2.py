import json
with open('00_প্রজেক্ট_তথ্য/state.json', encoding='utf-8') as f:
    data = json.load(f)
with open('state_out.txt', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print("Done")
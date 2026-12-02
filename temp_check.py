import json
with open('00_প্রজেক্ট_তথ্য/audit_results.json', encoding='utf-8') as f:
    data = json.load(f)
sp = [(k, v) for k, v in data['rukus'].items() if v.get('provenance') == 'sealed_partial']
surahs = set()
for k, v in sp:
    sid = int(k.split('_')[0])
    surahs.add(sid)
print('Surahs with sealed_partial:', sorted(surahs))
print('Count:', len(surahs))
for k, v in sp:
    print(' ', k, 'status=', v['status'], 'errors=', len(v['errors']))
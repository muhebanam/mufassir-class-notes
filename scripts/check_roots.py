import json
with open('reference/quran_morphology_qac.json', encoding='utf-8') as f:
    qac = json.load(f)

for a in qac:
    if a.get('surah') == 78 and a.get('ayah') in [2, 6, 7, 9, 13, 14, 21, 23, 25, 31, 33, 34]:
        for w in a.get('words', []):
            if w.get('root'):
                print(f"Ayah {a.get('ayah')}: text={w.get('text')}, root={w.get('root')}")

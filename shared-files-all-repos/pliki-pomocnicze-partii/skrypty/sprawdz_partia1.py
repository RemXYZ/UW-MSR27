"""Sprawdza spójność ukończonego przebiegu pierwszej partii."""
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

base = Path(__file__).resolve().parent
part = int(sys.argv[1]) if len(sys.argv) > 1 else 1
if part not in (1, 2, 3):
    raise SystemExit('Dozwolone partie: 1, 2 lub 3')
out = base / f'wyniki-partia{part}'
csv.field_size_limit(2**31 - 1)
meta = json.loads((out / 'metadane-analizy.json').read_text(encoding='utf-8'))
omitted = set(meta.get('pominiete_repozytoria', []))
def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)
source = list(rows(base / f'pozostale/partia-{part}.csv'))
expected = {r['repozytorium'] for r in source} - omitted
assert len(expected) == meta['liczba_repozytoriow']
assert sum(int(r['liczba_sciezek']) for r in source if r['repozytorium'] in expected) == meta['liczba_sciezek']
checks = {}
for filename in ('podsumowanie.csv', 'podsumowanie-sciezek.csv', 'miary.csv', 'miary-sciezek.csv', 'pokrycie-plikow-pomocniczych.csv'):
    data = list(rows(out / filename))
    seen = Counter(r['repozytorium'] for r in data)
    want = expected | omitted if filename == 'pokrycie-plikow-pomocniczych.csv' else expected
    per_repo = 2 if filename in ('miary.csv', 'miary-sciezek.csv') else 1
    assert set(seen) == want and all(n == per_repo for n in seen.values()), filename
    if per_repo == 2:
        variants = Counter((r['repozytorium'], r['wariant']) for r in data)
        assert len(variants) == 2 * len(want) and all(variants[(name, variant)] == 1 for name in want for variant in ('wystapienia', 'unikalne_tresci'))
    checks[filename] = {'wiersze': len(data), 'repozytoria': len(seen)}
skills = Counter()
for r in rows(out / 'wszystkie_skille.csv'):
    skills[r['repozytorium']] += 1
counts = {r['repozytorium']: int(r['liczba_sciezek']) for r in source if r['repozytorium'] in expected}
assert dict(skills) == counts
checks['wszystkie_skille.csv'] = {'wiersze': sum(skills.values()), 'repozytoria': len(skills)}
refs = out / 'odwolania.csv'
h = hashlib.sha256()
with refs.open('rb') as f:
    for block in iter(lambda: f.read(1024 * 1024), b''):
        h.update(block)
assert h.hexdigest() == meta['odwolania_sha256']
checks['odwolania.csv'] = {'sha256': h.hexdigest(), 'zgodnosc_z_metadanymi': True}
summary_refs = sum(int(r['odwolania']) for r in rows(out / 'podsumowanie-sciezek.csv'))
assert summary_refs == meta['liczba_wykryc']
sample = list(rows(out / 'probka-do-weryfikacji.csv'))
assert len(sample) == meta['liczba_w_probce'] and all(r['repozytorium'] in expected for r in sample)
checks['probka-do-weryfikacji.csv'] = {'wiersze': len(sample)}
result = {'status': 'OK', 'repozytoria_w_analizie': len(expected), 'pominiete': sorted(omitted),
          'sciezki_skilli': sum(skills.values()), 'wykrycia_w_podsumowaniu': summary_refs, 'kontrole': checks,
          'uwaga': 'Pliki pomocnicze obejmuja cala liste, wlaczajac pominiete repozytoria. Kontrola spojnosci nie potwierdza poprawnosci merytorycznej wykryc.'}
(out / 'weryfikacja-spojnosci.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))

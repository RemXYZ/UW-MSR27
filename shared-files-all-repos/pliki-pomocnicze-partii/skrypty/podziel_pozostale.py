"""Odtwarzalny podział pozostałej populacji na trzy rozłączne partie."""
import csv
import hashlib
import json
from pathlib import Path

base = Path(__file__).resolve().parent
source = base.parent / 'gitskills-repos/results/skills_per_repository.csv'
sample = base / 'dane/wylosowane.csv'
out = base / 'pozostale'
if out.exists() and any(out.iterdir()):
    raise SystemExit('Katalog pozostale nie jest pusty')
with source.open(encoding='utf-8-sig', newline='') as f:
    population = list(csv.DictReader(f))
with sample.open(encoding='utf-8-sig', newline='') as f:
    selected = list(csv.DictReader(f))
names = {r['repozytorium'] for r in selected}
assert len(names) == len(selected) == 50000
eligible = {r['repo_full_name']: int(r['n_skills']) for r in population if int(r['n_skills']) >= 2}
assert len(eligible) == 160773 and names <= eligible.keys()
assert all(eligible[r['repozytorium']] == int(r['liczba_sciezek']) for r in selected)
remaining = [(n, c) for n, c in eligible.items() if n not in names]
parts = [[], [], []]
totals = [0, 0, 0]
# Największe repozytoria przydzielamy najpierw, by wyrównać liczbę ścieżek.
for name, count in sorted(remaining, key=lambda x: (-x[1], x[0])):
    i = min(range(3), key=lambda k: (totals[k], len(parts[k]), k))
    parts[i].append((name, count))
    totals[i] += count
assert sum(map(len, parts)) == len(remaining)
assert len({n for part in parts for n, _ in part}) == len(remaining)
out.mkdir(parents=True, exist_ok=True)
info = []
for i, part in enumerate(parts, 1):
    path = out / f'partia-{i}.csv'
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['repozytorium', 'liczba_sciezek', 'status_kwalifikacji'])
        for name, count in sorted(part, key=lambda x: (x[1], x[0])):
            w.writerow([name, count, 'nie sprawdzono'])
    info.append({'partia': i, 'repozytoria': len(part), 'sciezki': totals[i-1],
                 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
metadata = {'zrodlo_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
            'proba_50k_sha256': hashlib.sha256(sample.read_bytes()).hexdigest(),
            'algorytm': 'Malejąco według liczby ścieżek, remis po nazwie; każdorazowo do partii o najmniejszej sumie ścieżek, remis po liczbie repozytoriów i numerze. Kolejność w pliku rosnąca według liczby ścieżek i nazwy.',
            'partie': info}
(out / 'podzial.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps(info, ensure_ascii=False, indent=2))

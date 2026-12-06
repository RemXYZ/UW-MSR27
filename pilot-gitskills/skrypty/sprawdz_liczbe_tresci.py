"""Sprawdza liczbę różnych hashy plików w 20 wcześniej wylosowanych repozytoriach."""
import csv
import json
from collections import defaultdict
from pathlib import Path
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.ipc as ipc

base = Path(__file__).resolve().parent.parent
workspace = base.parent if (base.parent / 'gitskills-cache').exists() else base.parent.parent
root = workspace / 'gitskills-cache/mvaccargiu___gitskills/artifacts/0.0.0/ebab17454a7c236f8f26b183567f1a126f42e3f8'
files = sorted(root.glob('gitskills-train-*-of-00031.arrow'))
if len(files) != 31:
    raise SystemExit(f'Niekompletny cache: znaleziono {len(files)} z 31 części.')
with (base / 'dane' / 'wylosowane.csv').open(encoding='utf-8-sig', newline='') as f:
    selected = list(csv.DictReader(f))
names = [r['repozytorium'] for r in selected]
sets = defaultdict(set)
counts = defaultdict(int)
missing = defaultdict(int)
total = 0
for path in files:
    with pa.memory_map(str(path), 'r') as source:
        reader = ipc.open_stream(source)
        for batch in reader:
            total += batch.num_rows
            names_col = batch.column(batch.schema.get_field_index('repo_full_name'))
            mask = pc.is_in(names_col, value_set=pa.array(names))
            selected_batch = batch.select(['repo_full_name', 'file_sha']).filter(mask)
            for name, sha in zip(selected_batch.column(0).to_pylist(), selected_batch.column(1).to_pylist()):
                counts[name] += 1
                if sha:
                    sets[name].add(sha)
                else:
                    missing[name] += 1
if total != 3797117:
    raise SystemExit(f'Nieoczekiwana liczba rekordów: {total}')
results = []
for row in selected:
    name = row['repozytorium']
    lo, hi = map(int, row['warstwa'].split('-'))
    distinct = len(sets[name])
    results.append({'warstwa_losowania': row['warstwa'], 'repozytorium': name,
                    'liczba_sciezek_z_agregacji': int(row['liczba_sciezek']),
                    'liczba_sciezek_w_cache': counts[name], 'rozne_hashe': distinct,
                    'brak_hasha': missing[name],
                    'w_zadanym_przedziale': not missing[name] and lo <= distinct <= hi})
with (base / 'dane' / 'sprawdzenie_unikalnych_tresci.csv').open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys()); writer.writeheader(); writer.writerows(results)
print(json.dumps({'liczba_rekordow': total, 'wyniki': results}, ensure_ascii=False, indent=2))

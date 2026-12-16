"""Sumuje miary repozytoriów z czterech rozłącznych przebiegów GitSkills."""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

base = Path(__file__).resolve().parent
source = base.parent / 'shared-files-big-sample'
dirs = [source / 'wyniki-50k'] + [source / f'wyniki-partia{i}' for i in (1, 2, 3)]
csv.field_size_limit(2**31 - 1)

def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)

total = Counter()
metrics = defaultdict(Counter)
seen = set()
for path in dirs:
    meta = json.loads((path / 'metadane-analizy.json').read_text(encoding='utf-8'))
    for k in ('liczba_repozytoriow', 'liczba_sciezek', 'liczba_wykryc', 'liczba_tresci_z_niezgodnym_git_blob_sha'):
        total[k] += meta[k]
    names = {r['repozytorium'] for r in rows(path / 'podsumowanie.csv')}
    assert len(names) == meta['liczba_repozytoriow'] and not (seen & names), str(path)
    seen.update(names)
    for row in rows(path / 'podsumowanie-sciezek.csv'):
        for field in ('odwolania', 'bez_sciezki', 'wzgledna_wyliczona', 'sciezka_nierozstrzygnieta', 'import_w_przykladzie'):
            total[field] += int(row[field])
    for row in rows(path / 'miary.csv'):
        c = metrics[row['wariant']]
        c['skille'] += int(row['skille'])
        c['repozytoria_wspolna_nazwa'] += int(row['nazwy_wspolne']) > 0
        c['skille_wspolna_nazwa'] += int(row['skille_wspolna_nazwa'])
        c['wspolne_nazwy'] += int(row['nazwy_wspolne'])
    for row in rows(path / 'miary-sciezek.csv'):
        c = metrics[row['wariant']]
        c['repozytoria_wspolna_sciezka'] += int(row['wspolne_sciezki']) > 0
        c['wspolne_sciezki'] += int(row['wspolne_sciezki'])
assert len(seen) == total['liczba_repozytoriow'] == 160769
assert total['liczba_sciezek'] == metrics['wystapienia']['skille']
assert total['liczba_wykryc'] == total['odwolania'] == sum(total[k] for k in ('bez_sciezki', 'wzgledna_wyliczona', 'sciezka_nierozstrzygnieta'))
result = {'razem': dict(total), 'miary': {k: dict(v) for k, v in metrics.items()}}
(base / 'podsumowanie.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))

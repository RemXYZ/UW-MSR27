"""Odtwarzalne losowanie repozytoriów z agregacji pełnego GitSkills."""
import csv
import hashlib
import html
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DANE = BASE / 'dane'
DANE.mkdir(exist_ok=True)
SOURCE = BASE.parent / 'gitskills-repos/results/skills_per_repository.csv'
if not SOURCE.exists():
    SOURCE = BASE.parent / 'UW-MSR27/gitskills-repos/results/skills_per_repository.csv'
SEED = 'msr-pilot-2026-12-05'
REVISION = 'ebab17454a7c236f8f26b183567f1a126f42e3f8'
STRATA = [(2, 5, 5), (6, 15, 5), (16, 30, 5), (31, 50, 3), (51, 100, 2)]

def key(name):
    return hashlib.sha256((SEED + '\0' + name).encode('utf-8')).hexdigest()

rows = list(csv.DictReader(SOURCE.open(encoding='utf-8-sig', newline='')))
chosen = []
populations = {}
for low, high, size in STRATA:
    pool = [r for r in rows if low <= int(r['n_skills']) <= high]
    pool.sort(key=lambda r: (key(r['repo_full_name']), r['repo_full_name']))
    populations[f'{low}-{high}'] = len(pool)
    for rank, row in enumerate(pool[:size], 1):
        chosen.append({'warstwa': f'{low}-{high}', 'losowanie_pozycja': rank,
                       'repozytorium': row['repo_full_name'], 'liczba_sciezek': int(row['n_skills']),
                       'status_kwalifikacji': 'nie sprawdzono',
                       'prawdopodobienstwo_doboru': size / len(pool)})

with (DANE / 'wylosowane.csv').open('w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=chosen[0].keys()); w.writeheader(); w.writerows(chosen)
metadata = {'seed': SEED, 'algorytm': 'SHA-256(UTF-8(seed + NUL + repo_full_name)), rosnąco; pierwsze n w warstwie',
            'dataset': 'mvaccargiu/gitskills', 'revision': REVISION,
            'source_file': 'UW-MSR27/gitskills-repos/results/skills_per_repository.csv',
            'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            'warstwy': populations, 'uwaga': 'Liczba ścieżek artefaktów, nie liczba unikatowych treści. Repozytoria nie zostały jeszcze zakwalifikowane.'}
(DANE / 'losowanie.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
catalog_path = DANE / 'lista_repozytoriow.csv'
if catalog_path.exists():
    with catalog_path.open(encoding='utf-8-sig', newline='') as f:
        catalog = {row['repozytorium']: row for row in csv.DictReader(f)}
else:
    catalog = {}
comments_path = DANE / 'komentarze.json'
comments = json.loads(comments_path.read_text(encoding='utf-8')) if comments_path.exists() else {}
body = ''.join('<tr><td><a href="przeglady/repo-'+str(i).zfill(2)+'.html">'+html.escape(r['repozytorium'])+'</a></td><td>'+str(r['liczba_sciezek'])+'</td><td>'+html.escape(catalog.get(r['repozytorium'], {}).get('rozne_tresci_sha', '—'))+'</td><td class="comment">'+html.escape(comments.get(r['repozytorium'], ''))+'</td></tr>' for i, r in enumerate(chosen, 1))
page = '''<!doctype html><html lang="pl"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>GitSkills – repozytoria pilotażowe</title><style>body{font:16px/1.5 system-ui;background:#f4f6fb;color:#17243a;margin:0}main{max-width:1300px;margin:auto;padding:32px}table{border-collapse:collapse;background:white;width:100%}td,th{text-align:left;padding:12px;border-bottom:1px solid #dce4ee}a{color:#4540a7}.note{color:#526580}.comment{width:35%;white-space:pre-wrap;overflow-wrap:anywhere}</style><main><h1>GitSkills: repozytoria pilotażowe</h1><p class="note">Kliknij nazwę repozytorium, aby przejrzeć skille. Liczba ścieżek obejmuje wszystkie wystąpienia; liczba unikalnych oznacza różne treści plików według Git blob SHA.</p><table><thead><tr><th>Repozytorium</th><th>Liczba ścieżek</th><th>Unikalne treści</th><th>Komentarz</th></tr></thead><tbody>'''+body+'''</tbody></table></main></html>'''
(BASE / 'index.html').write_text(page, encoding='utf-8')
print(json.dumps(chosen, ensure_ascii=False, indent=2))

"""Eksport pełnych wystąpień z GitSkills i widok unikalnych treści."""
import csv
import hashlib
import html
import json
import zipfile
from collections import defaultdict
from pathlib import Path
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.ipc as ipc

BASE = Path(__file__).resolve().parent
REV = 'ebab17454a7c236f8f26b183567f1a126f42e3f8'
WORKSPACE = BASE.parent if (BASE.parent / 'gitskills-cache').exists() else BASE.parent.parent
ROOT = WORKSPACE / 'gitskills-cache/mvaccargiu___gitskills/artifacts/0.0.0' / REV
FILES = sorted(ROOT.glob('gitskills-train-*-of-00031.arrow'))
if len(FILES) != 31:
    raise SystemExit(f'Niekompletny cache: {len(FILES)}/31 plików')
with (BASE / 'wylosowane.csv').open(encoding='utf-8-sig', newline='') as f:
    selected = list(csv.DictReader(f))
names = [r['repozytorium'] for r in selected]
occurrences = defaultdict(list)
total = 0
for path in FILES:
    with pa.memory_map(str(path), 'r') as src:
        for batch in ipc.open_stream(src):
            total += batch.num_rows
            names_col = batch.column(batch.schema.get_field_index('repo_full_name'))
            filtered = batch.select(['repo_full_name', 'path', 'filename', 'file_sha', 'location_class']).filter(pc.is_in(names_col, value_set=pa.array(names)))
            for item in filtered.to_pylist():
                occurrences[item['repo_full_name']].append(item)
if total != 3797117:
    raise SystemExit(f'Nieoczekiwana liczba rekordów: {total}')
hashes = sorted({row['file_sha'] for rows in occurrences.values() for row in rows if row['file_sha']})
hash_set = pa.array(hashes)
contents = {}
conflicts = set()
for path in FILES:
    with pa.memory_map(str(path), 'r') as src:
        for batch in ipc.open_stream(src):
            sha_col = batch.column(batch.schema.get_field_index('file_sha'))
            mask = pc.is_in(sha_col, value_set=hash_set)
            filtered = batch.select(['file_sha', 'content', 'name', 'description', 'content_sha_ok', 'dedup_primary']).filter(mask)
            for row in filtered.to_pylist():
                if row['content'] is not None:
                    old = contents.get(row['file_sha'])
                    if old is not None and old['content'] != row['content']:
                        conflicts.add(row['file_sha'])
                    elif old is None or row['dedup_primary'] == 1:
                        contents[row['file_sha']] = row
if conflicts:
    raise SystemExit('Sprzeczne treści dla hashy: ' + ', '.join(sorted(conflicts)))

catalog = []
data = {'schema_version': 1, 'source': 'mvaccargiu/gitskills', 'revision': REV,
        'seed': 'msr-pilot-2026-12-05', 'unit': 'wystąpienie: repozytorium i ścieżka',
        'repositories': [], 'contents': {}}
for sha, row in contents.items():
    raw = row['content'].encode('utf-8')
    actual = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    data['contents'][sha] = {'text': row['content'], 'name': row['name'], 'description': row['description'],
                             'sha256_utf8': hashlib.sha256(raw).hexdigest(),
                             'git_blob_verified': actual == sha, 'source_content_sha_ok': row['content_sha_ok']}
for entry in selected:
    name = entry['repozytorium']
    rows = sorted(occurrences[name], key=lambda x: x['path'])
    if len(rows) != int(entry['liczba_sciezek']):
        raise SystemExit(f'Niezgodna liczba ścieżek: {name}')
    groups = defaultdict(list)
    for r in rows:
        groups[r['file_sha']].append(r['path'])
    catalog.append({'repozytorium': name, 'warstwa_sciezki': entry['warstwa'], 'skille_wystapienia': len(rows),
                    'rozne_tresci_sha': len(groups), 'bez_tresci': sum(len(v) for h,v in groups.items() if h not in contents)})
    data['repositories'].append({'repository': name, 'stratum_by_occurrences': entry['warstwa'],
                                 'eligibility': 'not_reviewed', 'occurrences': rows})

with (BASE / 'lista_repozytoriow.csv').open('w', encoding='utf-8-sig', newline='') as f:
    out = csv.DictWriter(f, fieldnames=catalog[0].keys()); out.writeheader(); out.writerows(catalog)
raw_json = json.dumps(data, ensure_ascii=False, indent=2)
(BASE / 'dane-dla-rema.json').write_text(raw_json + '\n', encoding='utf-8')
template = (BASE / 'widok-szablon.txt').read_text(encoding='utf-8')
views = BASE / 'przeglady'
views.mkdir(exist_ok=True)
for i, repo in enumerate(data['repositories'], 1):
    used = {row['file_sha'] for row in repo['occurrences']}
    repo_data = {**data, 'repositories': [repo], 'contents': {key: data['contents'][key] for key in used if key in data['contents']}}
    embedded = json.dumps(repo_data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    (views / f'repo-{i:02}.html').write_text(template.replace('/*__DANE__*/', embedded), encoding='utf-8')
notes = '''# Próbka GitSkills dla SkillOps

Dane w dane-dla-rema.json pochodzą ze snapshotu GitSkills ebab17454a7c236f8f26b183567f1a126f42e3f8.
repositories zawiera każde wylosowane repozytorium i wszystkie jego wystąpienia (repozytorium, path, file_sha).
contents jest słownikiem file_sha -> oryginalny tekst i metadane. Połączenie wykonuje się po file_sha;
identyczne pliki pod różnymi ścieżkami pozostają osobnymi wystąpieniami. Porównywać skille tylko w tym samym repozytorium.

To format wymiany, nie jest bezpośrednio gotowym manifestem SkillOps. Obecny SkillOps ogranicza
library do trzech stałych nazw i wymaga commitów repozytoriów upstream; danych GitSkills nie wolno
przedstawiać jako snapshotu konkretnego commitu GitHub. Trzeba dodać importer danych GitSkills i
dynamiczne biblioteki: jedno repozytorium = jedna biblioteka. Zachować ścieżki, hashe i wystąpienia.
Nie pobierano plików pomocniczych ani repozytoriów GitHub. Liczby ścieżek obejmują cały
zakres artifacts, nie tylko dokładnie SKILL.md. Repozytoria nie zostały jeszcze zakwalifikowane
według reguł Stencla. Puste treści lub wątpliwości co do oryginalnych bajtów są oznaczone w JSON.
'''
(BASE / 'README-dla-rema.txt').write_text(notes, encoding='utf-8')
with zipfile.ZipFile(BASE / 'paczka-dla-rema.zip', 'w', compression=zipfile.ZIP_DEFLATED) as z:
    for name in ['dane-dla-rema.json', 'lista_repozytoriow.csv', 'losowanie.json', 'README-dla-rema.txt']:
        z.write(BASE / name, name)
print(json.dumps({'repositories':len(catalog), 'occurrences':sum(x['skille_wystapienia'] for x in catalog),
                  'unique_hashes_global':len(hashes), 'missing_hashes':[h for h in hashes if h not in contents],
                  'unverified_hashes':[h for h in hashes if h in contents and not data['contents'][h]['git_blob_verified']],
                  'catalog':catalog}, ensure_ascii=False, indent=2))

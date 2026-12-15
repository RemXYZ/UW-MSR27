"""Strumieniowo zapisuje pliki pomocnicze i pokrycie dla kandydatów GitSkills."""
import argparse
import csv
import hashlib
import itertools
import json
import posixpath
import shutil
import sqlite3
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.ipc as ipc

BASE = Path(__file__).resolve().parent
REVISION = 'ebab17454a7c236f8f26b183567f1a126f42e3f8'


def log(*args):
    print(datetime.now().strftime('%H:%M:%S'), *args, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--lista', type=Path, required=True)
    p.add_argument('--wyniki', type=Path, required=True)
    p.add_argument('--cache', type=Path, default=BASE.parents[1] / 'gitskills-cache/mvaccargiu___gitskills')
    args = p.parse_args()
    with args.lista.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    if not rows or len({r['repozytorium'] for r in rows}) != len(rows):
        p.error('Lista jest pusta lub zawiera powtorzenia')
    if any(r['status_kwalifikacji'] != 'nie sprawdzono' for r in rows):
        p.error('Ten tryb wymaga wylacznie kandydatow bez kwalifikacji')
    names = {r['repozytorium'] for r in rows}
    selected = pa.array(list(names))
    output = args.wyniki.resolve()
    if not output.is_dir():
        p.error('Katalog wynikow nie istnieje')
    for name in ['pliki-pomocnicze.csv', 'pokrycie-plikow-pomocniczych.csv', 'inne-wpisy-siblings.csv', 'metadane-plikow-pomocniczych.json']:
        if (output / name).exists():
            p.error('Plik juz istnieje: ' + name)
    work = (output / '_robocze-siblings').resolve()
    if work.parent != output or work.name != '_robocze-siblings' or work.exists():
        p.error('Katalog roboczy juz istnieje lub jest nieprawidlowy')
    work.mkdir()
    db = sqlite3.connect(work / 'siblings.sqlite')
    db.execute('PRAGMA journal_mode=WAL')
    db.execute('CREATE TABLE files(repo TEXT, path TEXT, skill TEXT, PRIMARY KEY(repo,path,skill)) WITHOUT ROWID')
    coverage, nonreps = Counter(), Counter()
    files = sorted((args.cache / 'artifacts' / '0.0.0' / REVISION).glob('*.arrow'))
    siblings = sorted((args.cache / 'artifact_siblings' / '0.0.0' / REVISION).glob('*.arrow'))
    if len(files) != 31 or len(siblings) != 45:
        raise RuntimeError(f'Niekompletny cache: artifacts={len(files)}/31; siblings={len(siblings)}/45')
    for i, path in enumerate(files, 1):
        with pa.memory_map(str(path), 'r') as src:
            for batch in ipc.open_stream(src):
                col = batch.column(batch.schema.get_field_index('repo_full_name')).to_pylist()
                filtered = batch.select(['repo_full_name','dedup_primary']).filter(pa.array([x in names for x in col]))
                for r in filtered.to_pylist():
                    (coverage if r['dedup_primary'] == 1 else nonreps)[r['repo_full_name']] += 1
        if i % 10 == 0 or i == len(files):
            log('Pokrycie artifacts',f'{i}/{len(files)}')
    for r in rows:
        if coverage[r['repozytorium']] + nonreps[r['repozytorium']] != int(r['liczba_sciezek']):
            raise RuntimeError('Niezgodna liczba artefaktow: ' + r['repozytorium'])
    other_path = output / 'inne-wpisy-siblings.csv'
    with other_path.open('w', encoding='utf-8-sig', newline='') as f:
        other = csv.DictWriter(f, fieldnames=['repo_full_name','artifact_path','entry_name','entry_type','skipped_reason']);other.writeheader()
        for i, path in enumerate(siblings, 1):
            with pa.memory_map(str(path), 'r') as src:
                for batch in ipc.open_stream(src):
                    col = batch.column(batch.schema.get_field_index('repo_full_name')).to_pylist()
                    mask = pa.array([x in names for x in col])
                    records = batch.select(['repo_full_name','artifact_path','entry_name','entry_type','skipped_reason']).filter(mask).to_pylist()
                    for r in records:
                        if r['entry_type'] != 'file' or not r['entry_name']:
                            other.writerow(r); continue
                        if posixpath.basename(r['entry_name']).lower().split('.')[0] == 'license':
                            continue
                        full = posixpath.normpath(posixpath.join(posixpath.dirname(r['artifact_path']), r['entry_name']))
                        if full != r['artifact_path']:
                            db.execute('INSERT OR IGNORE INTO files VALUES (?,?,?)', (r['repo_full_name'], full, r['artifact_path']))
            db.commit()
            log('Pliki pomocnicze',f'{i}/{len(siblings)}')
    unique_counts = Counter()
    with (output / 'pliki-pomocnicze.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f);w.writerow(['repozytorium','sciezka_pliku','skille'])
        cursor = db.execute('SELECT repo,path,skill FROM files ORDER BY repo,path,skill')
        for (repo, path), group in itertools.groupby(cursor, key=lambda x:(x[0],x[1])):
            skills = [item[2] for item in group];w.writerow([repo,path,' | '.join(skills)]);unique_counts[repo] += 1
    with (output / 'pokrycie-plikow-pomocniczych.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f);w.writerow(['repozytorium','skille','reprezentatywne','niereprezentatywne','liczba_sciezek_plikow','status'])
        for r in rows:
            name=r['repozytorium'];w.writerow([name,int(r['liczba_sciezek']),coverage[name],nonreps[name],unique_counts[name] if coverage[name] else '', 'dostepne' if coverage[name] else 'brak danych'])
    metadata={'revision': REVISION,'status_repozytoriow':'wylosowani_kandydaci_bez_kwalifikacji',
              'lista_sha256':hashlib.sha256(args.lista.read_bytes()).hexdigest(),'liczba_repozytoriow':len(rows),
              'liczba_sciezek_plikow_pomocniczych':sum(unique_counts.values()),
              'zasieg':'artifact_siblings tylko dla reprezentatywnych skilli; nie jest to pelne drzewo',
              'zakonczono_utc':datetime.now(timezone.utc).isoformat()}
    (output/'metadane-plikow-pomocniczych.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    db.close()
    if work.parent != output or work.name != '_robocze-siblings':
        raise RuntimeError('Nieprawidlowa sciezka robocza')
    shutil.rmtree(work)
    log('KONIEC: pliki pomocnicze',sum(unique_counts.values()))


if __name__ == '__main__':
    main()

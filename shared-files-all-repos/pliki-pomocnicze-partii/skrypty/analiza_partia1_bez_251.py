"""Analiza w partiach niezakwalifikowanej próby; zapisuje tylko pliki wynikowe."""
import argparse
import csv
import hashlib
import json
import random
import shutil
import sqlite3
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.ipc as ipc

csv.field_size_limit(2**31 - 1)
BASE = Path(__file__).resolve().parent
REVISION = 'ebab17454a7c236f8f26b183567f1a126f42e3f8'
FILES = ['odwolania.csv', 'odrzucone-technologie.csv', 'wspolne.csv',
         'powtorzone_zapisy_kandydaci.csv', 'wszystkie_skille.csv', 'podsumowanie.csv',
         'miary.csv', 'ranking.csv', 'analiza-sciezek.csv', 'podsumowanie-sciezek.csv',
         'miary-sciezek.csv', 'wspolne-sciezki.csv']


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def log(*args):
    print(datetime.now().strftime('%H:%M:%S'), *args, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lista', type=Path, required=True)
    parser.add_argument('--wyjscie', type=Path, required=True)
    parser.add_argument('--cache', type=Path, default=BASE.parents[1] / 'gitskills-cache/mvaccargiu___gitskills')
    parser.add_argument('--seed', required=True)
    parser.add_argument('--wznow', action='store_true', help='Wznow po zatrzymaniu na etapie indeksowania lub weryfikacji danych')
    parser.add_argument('--limit-sciezek-partii', type=int, default=2500)
    parser.add_argument('--limit-repozytoriow-partii', type=int, default=250)
    parser.add_argument('--procesy', type=int, default=3, help='Maksymalna liczba rownoleglych partii')
    args = parser.parse_args()
    if not args.wznow and args.wyjscie.exists() and (not args.wyjscie.is_dir() or any(args.wyjscie.iterdir())):
        parser.error('Katalog wyjsciowy musi byc nowy albo pusty')
    if args.wznow and not (args.wyjscie / '_robocze' / 'dane.sqlite').is_file():
        parser.error('Brak indeksu roboczego do wznowienia')
    if args.limit_sciezek_partii < 1 or args.limit_repozytoriow_partii < 1 or args.procesy < 1:
        parser.error('Limity partii musza byc dodatnie')
    with args.lista.open(encoding='utf-8-sig', newline='') as f:
        candidates = list(csv.DictReader(f))
    if not candidates or len({r['repozytorium'] for r in candidates}) != len(candidates):
        parser.error('Lista kandydatow jest pusta lub zawiera powtorzenia')
    if any(r.get('status_kwalifikacji') != 'nie sprawdzono' for r in candidates):
        parser.error('Ten tryb wymaga wylacznie kandydatow bez kwalifikacji')
    names = {r['repozytorium'] for r in candidates}
    files = sorted((args.cache / 'artifacts' / '0.0.0' / REVISION).glob('gitskills-train-*-of-00031.arrow'))
    if len(files) != 31:
        parser.error(f'Niekompletny cache artifacts: {len(files)}/31')
    args.wyjscie.mkdir(parents=True, exist_ok=True)
    output = args.wyjscie.resolve()
    work = (output / '_robocze').resolve()
    if work.parent != output or work.name != '_robocze':
        raise RuntimeError('Nieprawidlowa sciezka robocza')
    work.mkdir(exist_ok=args.wznow)
    db = sqlite3.connect(work / 'dane.sqlite')
    db.execute('PRAGMA journal_mode=WAL')
    db.execute('CREATE TABLE IF NOT EXISTS artifacts(repo TEXT NOT NULL, path TEXT NOT NULL, sha TEXT NOT NULL, PRIMARY KEY(repo,path)) WITHOUT ROWID')
    db.execute('CREATE TABLE IF NOT EXISTS contents(sha TEXT PRIMARY KEY, text TEXT NOT NULL) WITHOUT ROWID')
    db.execute('CREATE TABLE IF NOT EXISTS invalid_contents(sha TEXT PRIMARY KEY, text TEXT NOT NULL, blob_sha TEXT NOT NULL) WITHOUT ROWID')
    all_count = 0
    extracted = Counter()
    log('Przygotowanie indeksu danych dla', len(names), 'repozytoriow')
    if args.wznow:
        extracted.update(dict(db.execute('SELECT repo, count(*) FROM artifacts GROUP BY repo')))
        if sum(extracted.values()) != sum(int(r['liczba_sciezek']) for r in candidates):
            raise RuntimeError('Indeks jest niekompletny lub pochodzi z innej listy kandydatow')
        log('Wznowiono z indeksu', sum(extracted.values()), 'sciezek')
    else:
        for i, path in enumerate(files, 1):
            with pa.memory_map(str(path), 'r') as src:
                for batch in ipc.open_stream(src):
                    all_count += batch.num_rows
                    repo_col = batch.column(batch.schema.get_field_index('repo_full_name')).to_pylist()
                    mask = pa.array([n in names for n in repo_col], type=pa.bool_())
                    for r in batch.select(['repo_full_name', 'path', 'file_sha']).filter(mask).to_pylist():
                        if not r['path'] or not r['file_sha']:
                            raise RuntimeError('Brak sciezki lub hasha: ' + r['repo_full_name'])
                        db.execute('INSERT INTO artifacts VALUES (?,?,?)', (r['repo_full_name'], r['path'], r['file_sha']))
                        extracted[r['repo_full_name']] += 1
            db.commit()
            log('Indeks artifacts', f'{i}/31', 'sciezki', sum(extracted.values()))
        if all_count != 3797117:
            raise RuntimeError(f'Nieoczekiwana liczba wierszy w cache: {all_count}')
    for r in candidates:
        if extracted[r['repozytorium']] != int(r['liczba_sciezek']):
            raise RuntimeError('Niezgodna liczba sciezek: ' + r['repozytorium'])
    db.execute('CREATE INDEX IF NOT EXISTS artifacts_sha_idx ON artifacts(sha)')
    db.commit()
    hashes = {x[0] for x in db.execute('SELECT DISTINCT sha FROM artifacts')}
    missing = hashes - {x[0] for x in db.execute('SELECT sha FROM contents')}
    log('Wczytywanie i weryfikacja', len(hashes), 'roznych tresci')
    for i, path in enumerate(files if missing else [], 1):
        with pa.memory_map(str(path), 'r') as src:
            for batch in ipc.open_stream(src):
                sha_col = batch.column(batch.schema.get_field_index('file_sha')).to_pylist()
                mask = pa.array([s in missing for s in sha_col], type=pa.bool_())
                for r in batch.select(['file_sha', 'content']).filter(mask).to_pylist():
                    sha, text = r['file_sha'], r['content']
                    if text is None or sha not in missing:
                        continue
                    raw = text.encode('utf-8')
                    actual = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
                    if actual != sha:
                        previous = db.execute('SELECT blob_sha FROM invalid_contents WHERE sha=?', (sha,)).fetchone()
                        if previous and previous[0] != actual:
                            raise RuntimeError('Rozne niezgodne tresci dla jednego file_sha: ' + sha)
                        db.execute('INSERT OR IGNORE INTO invalid_contents VALUES (?,?,?)', (sha, text, actual))
                        continue
                    db.execute('INSERT INTO contents VALUES (?,?)', (sha, text))
                    missing.remove(sha)
        db.commit()
        log('Tresci', f'{i}/31', 'brakuje', len(missing))
    invalid = {row[0] for row in db.execute('SELECT sha FROM invalid_contents')}
    fallback = missing & invalid
    fallback.update(r[0] for r in db.execute(
        'SELECT c.sha FROM contents c JOIN invalid_contents i ON c.sha=i.sha WHERE c.text=i.text'))
    absent = missing - fallback
    if fallback:
        db.executemany('INSERT OR IGNORE INTO contents SELECT sha,text FROM invalid_contents WHERE sha=?', [(s,) for s in fallback])
        db.commit()
        log('Tresci bez zgodnego Git blob SHA:', len(fallback), '- beda oznaczone w pliku jakosci')
    if absent:
        with (output / 'brakujace-tresci.csv').open('w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f); w.writerow(['repozytorium', 'skill', 'file_sha'])
            for sha in sorted(absent):
                for repo, path in db.execute('SELECT repo,path FROM artifacts WHERE sha=?', (sha,)):
                    w.writerow([repo, path, sha])
        raise RuntimeError(f'Brak {len(absent)} tresci; zapisano brakujace-tresci.csv, analizy nie uznano za kompletna')
    if fallback:
        with (output / 'niezgodne-hashe-tresci.csv').open('w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f); w.writerow(['repozytorium', 'skill', 'file_sha_gitskills', 'git_blob_sha_tresci'])
            for sha in sorted(fallback):
                actual = db.execute('SELECT blob_sha FROM invalid_contents WHERE sha=?', (sha,)).fetchone()[0]
                for repo, path in db.execute('SELECT repo,path FROM artifacts WHERE sha=?', (sha,)):
                    w.writerow([repo, path, sha, actual])
    batches = []
    current, count = [], 0
    for r in candidates:
        n = int(r['liczba_sciezek'])
        if current and (count + n > args.limit_sciezek_partii or len(current) >= args.limit_repozytoriow_partii):
            batches.append(current); current = []; count = 0
        current.append(r['repozytorium']); count += n
    if current:
        batches.append(current)
    omitted = {'egohygiene/sanctuary', 'nickgallick/perlantir-fleet', 'YomMongkolphanna/SECURITY_BRAIN'}
    if sha256(args.lista) != '27b1009697b463638bef26a7251d0e0ed2b1fb20e73fc53e3f871af98fec551e' or len(batches) != 343 or set(batches[250]) != omitted:
        raise RuntimeError('Lista lub podzial partii nie odpowiadaja oczekiwanym; przerwano')
    included = [r for r in candidates if r['repozytorium'] not in omitted]
    selected_hashes = {row[0] for row in db.execute('SELECT DISTINCT sha FROM artifacts WHERE repo NOT IN (?,?,?)', tuple(sorted(omitted)))}
    selected_fallback = fallback & selected_hashes
    (output / 'pominiete-repozytoria.json').write_text(json.dumps({
        'repozytoria': sorted(omitted), 'wewnetrzna_partia': 251,
        'powod': 'Pominieto trzy repozytoria po wykryciu przez Windows Defender sygnatury w CSV podpartii; nie ustalono, ktore repozytorium spowodowalo wykrycie.',
        'uwaga': 'Pliki pomocnicze i kontrola hashy zostaly przygotowane dla calej listy, w tym tych trzech repozytoriow.'
    }, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    parts = work / 'partie'; parts.mkdir(exist_ok=args.wznow)
    inputs = work / 'wejscie-partii'; inputs.mkdir(exist_ok=True)
    pending = {}
    completed = 0
    analyser_hash = sha256(BASE / 'analiza.py')

    def collect(wait_for_one=False):
        nonlocal completed
        while pending:
            finished = [i for i, (proc, _) in pending.items() if proc.poll() is not None]
            if not finished:
                if wait_for_one:
                    time.sleep(0.25)
                    continue
                return
            for i in finished:
                proc, log_path = pending.pop(i)
                if proc.returncode:
                    raise RuntimeError(f'Blad partii {i}: ' + log_path.read_text(encoding='utf-8', errors='replace')[-5000:])
                completed += 1
                if completed % 20 == 0 or completed == len(batches):
                    log('Zakonczono partie', f'{completed}/{len(batches)}')
            return

    log('Analiza w', len(batches), 'partiach; procesy', args.procesy)
    for i, names_batch in enumerate(batches, 1):
        if i == 251:
            log('Pominieto podpartie 251:', ', '.join(sorted(omitted)))
            continue
        repo_rows = []
        used = set()
        for name in names_batch:
            occurrences = [{'path': p, 'file_sha': s} for p, s in db.execute(
                'SELECT path,sha FROM artifacts WHERE repo=? ORDER BY path', (name,))]
            used.update(x['file_sha'] for x in occurrences)
            repo_rows.append({'repository': name, 'eligibility': 'nie_sprawdzono', 'occurrences': occurrences})
        batch_output = parts / f'{i:05d}'
        if args.wznow and batch_output.exists():
            batch_meta = batch_output / 'metadane-analizy.json'
            if batch_meta.is_file():
                previous = json.loads(batch_meta.read_text(encoding='utf-8'))
                if previous.get('skrypt_sha256') == analyser_hash and all((batch_output / name).is_file() for name in FILES):
                    with (batch_output / 'wszystkie_skille.csv').open(encoding='utf-8-sig', newline='') as f:
                        actual = {(r['repozytorium'], r['skill']) for r in csv.DictReader(f)}
                    expected = {(repo['repository'], occ['path']) for repo in repo_rows for occ in repo['occurrences']}
                    if actual == expected:
                        completed += 1
                        if completed % 20 == 0:
                            log('Zachowano gotowe partie', f'{completed}/{len(batches)}')
                        continue
            if batch_output.resolve().parent != parts.resolve() or batch_output.name != f'{i:05d}':
                raise RuntimeError('Nieprawidlowa sciezka niepelnej partii')
            shutil.rmtree(batch_output)
        if len(used) > 5000:
            while pending:
                collect(True)
        while len(pending) >= args.procesy:
            collect(True)
        content = {}
        for sha in sorted(used):
            content[sha] = {'text': db.execute('SELECT text FROM contents WHERE sha=?', (sha,)).fetchone()[0]}
        data = {'source': 'mvaccargiu/gitskills', 'revision': REVISION, 'repositories': repo_rows, 'contents': content}
        batch_input = inputs / f'{i:05d}.json'
        with batch_input.open('w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
        del data, content, repo_rows
        cmd = [sys.executable, str(BASE / 'analiza.py'), '--dane', str(batch_input), '--wyjscie', str(batch_output),
               '--seed', args.seed, '--liczba-weryfikacji', '0', '--kandydaci-bez-kwalifikacji']
        log_path = inputs / f'{i:05d}.log'
        with log_path.open('w', encoding='utf-8') as log_file:
            proc = subprocess.Popen(cmd, stdout=log_file, stderr=subprocess.STDOUT)
        pending[i] = (proc, log_path)
        if len(used) > 5000:
            collect(True)
    while pending:
        collect(True)
    db.close()
    log('Scalanie plikow CSV')
    for name in FILES:
        with (output / name).open('wb') as dest:
            header = None
            for i in range(1, len(batches) + 1):
                if i == 251:
                    continue
                with (parts / f'{i:05d}' / name).open('rb') as src:
                    part_header = src.readline()
                    if header is None:
                        header = part_header
                        dest.write(header)
                    elif header != part_header:
                        raise RuntimeError('Niezgodne kolumny: ' + name)
                    shutil.copyfileobj(src, dest, length=1024 * 1024)
    with (output / 'odwolania.csv').open(encoding='utf-8-sig', newline='') as f:
        count_refs = sum(1 for _ in csv.DictReader(f))
    indexes = random.Random(args.seed).sample(range(count_refs), min(100, count_refs))
    wanted = {number: pos for pos, number in enumerate(indexes)}
    sample = [None] * len(indexes)
    with (output / 'odwolania.csv').open(encoding='utf-8-sig', newline='') as f:
        for i, row in enumerate(csv.DictReader(f)):
            if i in wanted:
                sample[wanted[i]] = row
    sample_fields = ['repozytorium','skill','linia','poczatek','nazwa','typ','zapis','kontekst','ocena','uwagi']
    with (output / 'probka-do-weryfikacji.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=sample_fields); w.writeheader()
        for row in sample:
            w.writerow({**{k: row[k] for k in sample_fields[:-2]}, 'ocena': '', 'uwagi': ''})
    metadata = {'source': 'mvaccargiu/gitskills', 'revision': REVISION,
                'status_repozytoriow': 'wylosowani_kandydaci_bez_kwalifikacji',
                'lista_sha256': sha256(args.lista), 'skrypt_partii_sha256': sha256(BASE / 'analiza.py'),
                'skrypt_glowny_sha256': sha256(Path(__file__)), 'liczba_repozytoriow': len(included),
                'liczba_repozytoriow_pominietych': len(omitted), 'pominiete_repozytoria': sorted(omitted),
                'zakres_plikow_pomocniczych_i_kontroli_hashy': 'pelna lista, rowniez pominiete repozytoria',
                'liczba_sciezek': sum(int(r['liczba_sciezek']) for r in included), 'liczba_hashy': len(selected_hashes), 'liczba_wykryc': count_refs,
                'liczba_tresci_z_niezgodnym_git_blob_sha': len(selected_fallback),
                'liczba_partii': len(batches)-1, 'seed_probki': args.seed, 'liczba_w_probce': len(sample),
                'algorytm_probki': 'random.Random(seed).sample(range(liczba_wykryc), min(100, liczba_wykryc)); kolejnosc odwolania.csv',
                'odwolania_sha256': sha256(output / 'odwolania.csv'), 'python': sys.version.split()[0], 'pyarrow': pa.__version__,
                'zakonczono_utc': datetime.now(timezone.utc).isoformat()}
    (output / 'metadane-analizy.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    if work.parent != output or work.name != '_robocze':
        raise RuntimeError('Nieprawidlowa sciezka usuniecia plikow roboczych')
    shutil.rmtree(work)
    log('KONIEC:', len(included), 'repozytoriow;', count_refs, 'wykryc;', output)


if __name__ == '__main__':
    main()

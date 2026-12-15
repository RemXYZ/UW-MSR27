"""Eksportuje wyłącznie zakwalifikowane repozytoria z lokalnego cache GitSkills."""
import argparse
import csv
import hashlib
import json
import platform
import shutil
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.ipc as ipc

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

REVISION = 'ebab17454a7c236f8f26b183567f1a126f42e3f8'
DEFAULT_CACHE = Path(__file__).resolve().parents[2] / 'gitskills-cache/mvaccargiu___gitskills'


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kwalifikacja', type=Path, required=True, help='CSV: repozytorium,status_kwalifikacji,powod')
    parser.add_argument('--cache', type=Path, default=DEFAULT_CACHE, help='Katalog mvaccargiu___gitskills')
    parser.add_argument('--wyjscie', type=Path, required=True, help='Nowy lub pusty katalog eksportu')
    args = parser.parse_args()
    with args.kwalifikacja.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if not {'repozytorium', 'status_kwalifikacji', 'powod'} <= set(reader.fieldnames or []):
            parser.error('CSV musi zawierać kolumny repozytorium,status_kwalifikacji,powod')
        decisions = list(reader)
    if not decisions:
        parser.error('Lista kwalifikacji jest pusta')
    names = [r['repozytorium'].strip() for r in decisions]
    if any(not n or '/' not in n for n in names) or len(set(names)) != len(names):
        parser.error('Nazwy repozytoriów muszą być niepuste, unikalne i mieć format właściciel/repozytorium')
    for row in decisions:
        status = row['status_kwalifikacji'].strip().casefold()
        if status not in {'tak', 'nie'}:
            parser.error('Każdy kandydat musi mieć status tak albo nie: ' + row['repozytorium'])
        if status == 'nie' and not row['powod'].strip():
            parser.error('Odrzucony kandydat wymaga powodu: ' + row['repozytorium'])
    selected = [r['repozytorium'].strip() for r in decisions if r['status_kwalifikacji'].strip().casefold() == 'tak']
    if not selected:
        parser.error('Brak zakwalifikowanych repozytoriów')
    if args.wyjscie.exists() and (not args.wyjscie.is_dir() or any(args.wyjscie.iterdir())):
        parser.error('Katalog wyjściowy musi być nowy albo pusty')
    files = sorted((args.cache / 'artifacts' / '0.0.0' / REVISION).glob('gitskills-train-*-of-00031.arrow'))
    if len(files) != 31:
        parser.error(f'Niekompletny cache artifacts: znaleziono {len(files)}/31 plików')
    selected_arrow = pa.array(selected)
    occurrences = defaultdict(list)
    total = 0
    for path in files:
        with pa.memory_map(str(path), 'r') as src:
            for batch in ipc.open_stream(src):
                total += batch.num_rows
                mask = pc.is_in(batch.column(batch.schema.get_field_index('repo_full_name')), value_set=selected_arrow)
                for item in batch.select(['repo_full_name', 'path', 'filename', 'file_sha', 'location_class']).filter(mask).to_pylist():
                    occurrences[item['repo_full_name']].append(item)
    if total != 3797117:
        raise SystemExit(f'Nieoczekiwana liczba rekordów w cache: {total}')
    for name in selected:
        rows = occurrences[name]
        if len(rows) < 2 or any(not r['path'] or not r['file_sha'] for r in rows):
            raise SystemExit(f'Brak repozytorium, mniej niż dwa artefakty albo brak ścieżki/hasha: {name}')
        if len({r['path'] for r in rows}) != len(rows):
            raise SystemExit(f'Powtórzona ścieżka artefaktu: {name}')
    hashes = sorted({r['file_sha'] for rs in occurrences.values() for r in rs})
    hash_set = pa.array(hashes)
    contents = {}
    for path in files:
        with pa.memory_map(str(path), 'r') as src:
            for batch in ipc.open_stream(src):
                mask = pc.is_in(batch.column(batch.schema.get_field_index('file_sha')), value_set=hash_set)
                for row in batch.select(['file_sha', 'content', 'name', 'description', 'content_sha_ok', 'dedup_primary']).filter(mask).to_pylist():
                    if row['content'] is None:
                        continue
                    old = contents.get(row['file_sha'])
                    if old is not None and old['content'] != row['content']:
                        raise SystemExit(f'Sprzeczne treści dla {row["file_sha"]}')
                    if old is None or row['dedup_primary'] == 1:
                        contents[row['file_sha']] = row
    missing = set(hashes) - contents.keys()
    if missing:
        raise SystemExit(f'Brak treści dla {len(missing)} hashy; nie zapisano niepełnego eksportu')
    data = {'schema_version': 1, 'source': 'mvaccargiu/gitskills', 'revision': REVISION,
            'unit': 'wystąpienie: repozytorium i ścieżka', 'repositories': [], 'contents': {}}
    for sha, row in contents.items():
        raw = row['content'].encode('utf-8')
        blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        if blob != sha:
            raise SystemExit(f'Treść nie odpowiada Git blob SHA: {sha}')
        data['contents'][sha] = {'text': row['content'], 'name': row['name'], 'description': row['description'],
                                 'sha256_utf8': hashlib.sha256(raw).hexdigest(), 'git_blob_verified': True,
                                 'source_content_sha_ok': row['content_sha_ok']}
    for name in selected:
        data['repositories'].append({'repository': name, 'eligibility': 'zakwalifikowane',
                                     'occurrences': sorted(occurrences[name], key=lambda r: r['path'])})
    args.wyjscie.mkdir(parents=True, exist_ok=True)
    target = args.wyjscie / 'dane-skilli.json'
    target.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    shutil.copyfile(args.kwalifikacja, args.wyjscie / 'kwalifikacja.csv')
    metadata = {'source': data['source'], 'revision': REVISION, 'liczba_kandydatow': len(decisions),
                'liczba_zakwalifikowanych': len(selected), 'liczba_wystapien': sum(len(occurrences[n]) for n in selected),
                'liczba_roznych_hashy': len(hashes), 'kwalifikacja_sha256': sha256(args.wyjscie / 'kwalifikacja.csv'),
                'eksport_sha256': sha256(target), 'skrypt_sha256': sha256(Path(__file__)),
                'python': platform.python_version(), 'pyarrow': pa.__version__,
                'czas_utc': datetime.now(timezone.utc).isoformat()}
    (args.wyjscie / 'metadane-eksportu.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(f'Eksport: {len(selected)} repozytoriów, {metadata["liczba_wystapien"]} wystąpień. {target}')


if __name__ == '__main__':
    main()

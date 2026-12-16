"""Tworzy i weryfikuje zestawy ZIP wyników trzech partii."""
import hashlib
import json
import zipfile
from datetime import datetime
from pathlib import Path

base = Path(__file__).resolve().parent
archives = base / 'archiwa'
separate = {'odwolania.zip': 'odwolania.csv', 'analiza-sciezek.zip': 'analiza-sciezek.csv'}
required = {'odwolania.csv', 'analiza-sciezek.csv', 'metadane-analizy.json',
            'metadane-plikow-pomocniczych.json', 'weryfikacja-spojnosci.json'}

def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

for i in range(1, 4):
    source = base / f'wyniki-partia{i}'
    dest = archives / f'partia-{i}'
    if dest.exists() and any(dest.iterdir()):
        raise SystemExit(f'Katalog nie jest pusty: {dest}')
    files = sorted(p for p in source.iterdir() if p.is_file())
    if not required <= {p.name for p in files} or any(not p.is_file() for p in source.iterdir()):
        raise SystemExit(f'Niekompletny zestaw wynikow: {source}')
    if json.loads((source / 'weryfikacja-spojnosci.json').read_text(encoding='utf-8'))['status'] != 'OK':
        raise SystemExit(f'Brak poprawnej kontroli spojnosci: {source}')
    dest.mkdir(parents=True, exist_ok=True)
    groups = {name: [source / filename] for name, filename in separate.items()}
    groups['pozostale-wyniki.zip'] = [p for p in files if p.name not in separate.values()]
    checksums = []
    for name, paths in groups.items():
        archive = dest / name
        print(datetime.now().strftime('%H:%M:%S'), 'Tworzenie', archive, flush=True)
        with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, allowZip64=True) as z:
            for path in paths:
                z.write(path, arcname=f'{source.name}/{path.name}')
        print(datetime.now().strftime('%H:%M:%S'), 'Weryfikacja', archive, flush=True)
        with zipfile.ZipFile(archive) as z:
            expected = {f'{source.name}/{p.name}': p.stat().st_size for p in paths}
            assert {x.filename: x.file_size for x in z.infolist()} == expected
            damaged = z.testzip()
            if damaged:
                raise RuntimeError(f'Uszkodzony plik w {archive}: {damaged}')
        checksums.append((sha256(archive), name))
    (dest / 'SHA256SUMS.txt').write_text(''.join(f'{digest}  {name}\n' for digest, name in checksums), encoding='utf-8')
    print(datetime.now().strftime('%H:%M:%S'), 'Gotowa i sprawdzona partia', i, flush=True)

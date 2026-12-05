"""Tworzy strony wybranych repozytoriów z zapisanej próbki, bez pobierania danych."""
import json
from pathlib import Path

base = Path(__file__).resolve().parent.parent
data = json.loads((base / 'dla-rema' / 'dane-dla-rema.json').read_text(encoding='utf-8'))
template = (base / 'skrypty' / 'widok-szablon.txt').read_text(encoding='utf-8')
out = base / 'przeglady'
out.mkdir(exist_ok=True)
for i, repo in enumerate(data['repositories'], 1):
    keys = {row['file_sha'] for row in repo['occurrences']}
    subset = {**data, 'repositories': [repo], 'contents': {key: data['contents'][key] for key in keys if key in data['contents']}}
    embedded = json.dumps(subset, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    (out / f'repo-{i:02}.html').write_text(template.replace('/*__DANE__*/', embedded), encoding='utf-8')
print(f'Utworzono {len(data["repositories"])} stron w {out}')

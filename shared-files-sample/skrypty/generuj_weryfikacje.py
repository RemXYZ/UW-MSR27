"""Generuje samodzielny widok uzgodnionych ocen aktualnej próbki."""
import csv
import hashlib
import json
from pathlib import Path

base = Path(__file__).resolve().parent.parent
sample_path = base / 'wyniki/probka-do-weryfikacji.csv'
with sample_path.open(encoding='utf-8-sig', newline='') as f:
    sample = list(csv.DictReader(f))
with (base / 'wyniki/oceny-uzgodnione.csv').open(encoding='utf-8-sig', newline='') as f:
    reviews = list(csv.DictReader(f))
data = json.loads((base.parent / 'pilot-gitskills/eksport/dane-skilli.json').read_text(encoding='utf-8'))
skills = {(repo['repository'], occ['path']): data['contents'][occ['file_sha']]['text']
          for repo in data['repositories'] for occ in repo['occurrences']}
identity = ['repozytorium', 'skill', 'linia', 'poczatek', 'nazwa', 'typ', 'zapis', 'kontekst']
if len(sample) != len(reviews):
    raise ValueError('Próbka i oceny mają różne liczby wierszy')
for index, (row, review) in enumerate(zip(sample, reviews), 1):
    if int(review['nr']) != index or any(row[k] != review[k] for k in identity):
        raise ValueError(f'Ocena {index} nie odpowiada próbce')
    text = skills[(row['repozytorium'], row['skill'])]
    lines = text.splitlines()
    start = int(row['poczatek'])
    assert lines[int(row['linia']) - 1][start:start + len(row['zapis'])] == row['zapis'], row
payload = {'sample': reviews, 'skills': {f'{r}\0{s}': skills[(r, s)] for r, s in
           {(row['repozytorium'], row['skill']) for row in sample}}}
payload['fingerprint'] = hashlib.sha256(json.dumps(
    [[row[k] for k in identity] for row in sample], ensure_ascii=False,
    separators=(',', ':')).encode('utf-8')).hexdigest()
template = (base / 'skrypty/weryfikacja-szablon.html').read_text(encoding='utf-8')
encoded = json.dumps(payload, ensure_ascii=False).replace('<', '\\u003c')
(base / 'html/weryfikacja.html').write_text(template.replace('/* DANE_PROBKI */', 'const DATA = ' + encoded + ';'), encoding='utf-8')
print(f'Wygenerowano widok: {len(sample)}; SHA-256: {payload["fingerprint"]}')

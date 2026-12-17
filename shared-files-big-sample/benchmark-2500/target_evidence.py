import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

from benchmark import BASE, SEED, open_csv


def run(output):
    groups = {}
    with open_csv(output / 'wynik/wspolni-kandydaci.csv') as stream:
        for row in csv.DictReader(stream):
            if row['porownanie'] == 'sciezka':
                groups[row['repozytorium'], row['wartosc']] = row
    keys = sorted(groups)
    sample = sorted(random.Random(SEED + '/target-audit/v1').sample(keys, min(20, len(keys))))
    sample_by_key = {key: i for i, key in enumerate(sample, 1)}
    sightings = defaultdict(dict)
    with open_csv(output / 'wynik/klasyfikacja.csv') as stream:
        for row in csv.DictReader(stream):
            key = row['repozytorium'], row['cel_w_repo']
            if row['byt'] == 'plik' and key in sample_by_key:
                sightings[key].setdefault(row['skill'], {field: row[field] for field in
                                          ('skill', 'linia', 'poczatek', 'zapis', 'kontekst')})
    with open_csv(output / 'proba-wspolnych-sciezek.csv', 'x') as stream:
        fields = ['id', 'repozytorium', 'cel', 'skill', 'linia', 'poczatek', 'zapis', 'kontekst']
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for key in sample:
            rows = sightings[key]
            assert len(rows) == int(groups[key]['liczba_skilli'])
            for row in list(rows.values())[:2]:
                writer.writerow(dict(id=sample_by_key[key], repozytorium=key[0], cel=key[1], **row))

    covered_repos = set()
    found = set()
    with open_csv(BASE / 'wyniki-50k/pliki-pomocnicze.csv') as stream:
        for row in csv.DictReader(stream):
            repo = row['repozytorium']
            covered_repos.add(repo)
            key = repo, row['sciezka_pliku']
            if key in groups:
                found.add(key)
    with open_csv(BASE / 'wyniki-50k/wszystkie_skille.csv') as stream:
        for row in csv.DictReader(stream):
            key = row['repozytorium'], row['skill']
            if key in groups:
                found.add(key)
    statuses = Counter('widoczny_w_gitskills' if key in found else
                       'brak_dopasowania_w_czesciowym_indeksie' if key[0] in covered_repos else
                       'brak_plikow_pomocniczych_repo' for key in groups)
    with open_csv(output / 'pokrycie-wspolnych-sciezek.csv', 'x') as stream:
        writer = csv.writer(stream)
        writer.writerow(['repozytorium', 'cel', 'obecny_w_eksportach_gitskills', 'repo_ma_artefakty_pomocnicze'])
        writer.writerows((*key, int(key in found), int(key[0] in covered_repos)) for key in keys)
    (output / 'pokrycie-wspolnych-sciezek.json').write_text(json.dumps(statuses, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(statuses)


if __name__ == '__main__':
    run(Path(sys.argv[1]))

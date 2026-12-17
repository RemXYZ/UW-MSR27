import csv
import json
import sys
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path, PurePosixPath

from audit import interval
from benchmark import BASE, open_csv


def metrics(by_name, denominator):
    shared = [skills for skills in by_name.values() if len(skills) >= 2]
    participating = set().union(*shared)
    ids = {skill: index for index, skill in enumerate(sorted(participating))}
    neighbours = [0] * len(ids)
    for members in shared:
        indexes = [ids[skill] for skill in members]
        mask = sum(1 << index for index in indexes)
        for index in indexes:
            neighbours[index] |= mask
    pairs = (sum(mask.bit_count() for mask in neighbours) - len(ids)) // 2
    return {'nazwy': len(by_name), 'wspolne_nazwy': len(shared), 'skille_ze_wspolna_nazwa': len(ids),
            'pary_skilli_ze_wspolna_nazwa': pairs, 'pary_skilli': denominator * (denominator - 1) // 2}


def run(output):
    with open_csv(output / 'repozytoria.csv') as stream:
        repos = {row['repozytorium']: int(row['liczba_sciezek']) for row in csv.DictReader(stream)}
    artifact_names = defaultdict(set)
    with open_csv(BASE / 'wyniki-50k/pliki-pomocnicze.csv') as stream:
        for row in csv.DictReader(stream):
            if row['repozytorium'] in repos:
                artifact_names[row['repozytorium']].add(PurePosixPath(row['sciezka_pliku']).name)
    by_repo = defaultdict(lambda: defaultdict(set))
    with open_csv(output / 'wynik/klasyfikacja.csv') as stream:
        for row in csv.DictReader(stream):
            if row['byt'] == 'plik':
                by_repo[row['repozytorium']][row['nazwa']].add(row['skill'])
    fields = ['repozytorium', 'skille', 'nazwy', 'wspolne_nazwy', 'skille_ze_wspolna_nazwa',
              'pary_skilli', 'pary_skilli_ze_wspolna_nazwa', 'odsetek_skilli', 'odsetek_nazw', 'odsetek_par',
              'status_plikow_pomocniczych', 'dopasowane_nazwy', 'dopasowane_wspolne_nazwy']
    totals = Counter()
    with open_csv(output / 'miary-badawcze.csv', 'x') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for repo, count in sorted(repos.items()):
            names = by_repo[repo]
            rows = metrics(names, count)
            totals.update(rows)
            totals['skille'] += count
            extras = {'odsetek_skilli': rows['skille_ze_wspolna_nazwa'] / count,
                      'odsetek_nazw': rows['wspolne_nazwy'] / rows['nazwy'] if rows['nazwy'] else '',
                      'odsetek_par': rows['pary_skilli_ze_wspolna_nazwa'] / rows['pary_skilli']}
            if repo in artifact_names:
                matching = artifact_names[repo] & names.keys()
                shared_matches = sum(len(names[name]) >= 2 for name in matching)
                extras.update(status_plikow_pomocniczych='obecne', dopasowane_nazwy=len(matching),
                              dopasowane_wspolne_nazwy=shared_matches)
                totals.update({'repo_z_plikami_pomocniczymi': 1, 'dopasowane_nazwy': len(matching),
                               'dopasowane_wspolne_nazwy': shared_matches})
            else:
                extras['status_plikow_pomocniczych'] = 'brak_danych'
            writer.writerow(dict(repozytorium=repo, skille=count, **rows, **extras))
    (output / 'miary-badawcze.json').write_text(json.dumps(totals, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(totals)


def target_audit(output, labels_path):
    with open_csv(labels_path) as stream:
        scored = {int(row['id']): row['ocena'] for row in csv.DictReader(stream)}
    with open_csv(output / 'proba-wspolnych-sciezek.csv') as stream:
        expected = {int(key): len(list(rows)) for key, rows in groupby(csv.DictReader(stream), lambda row: row['id'])}
    assert scored.keys() == expected.keys() and set(expected.values()) == {2}
    assert set(scored.values()) <= {'zgodne', 'niezgodne', 'niejasne'}
    counts = Counter(scored.values())
    known = counts['zgodne'] + counts['niezgodne']
    report = {'n': len(scored), 'oceny': counts, 'precyzja_tekstu': counts['zgodne'] / known,
              'precyzja_ci95_wilson': interval(counts['zgodne'], known)}
    (output / 'ocena-wspolnych-sciezek.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(report)


if __name__ == '__main__':
    output = Path(sys.argv[1])
    run(output)
    target_audit(output, Path(sys.argv[2]))

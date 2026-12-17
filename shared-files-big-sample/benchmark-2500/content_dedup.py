import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

import duckdb

from benchmark import BASE, open_csv
from research_metrics import metrics


def run(output, dataset):
    started = perf_counter()
    download = dataset / '.cache/huggingface/download'
    artifacts = sorted((dataset / 'data/artifacts').glob('part-*.parquet'))
    assert len(artifacts) == 31
    source = json.loads((BASE / 'wyniki-50k/metadane-analizy.json').read_text(encoding='utf-8-sig'))
    for artifact in artifacts:
        metadata = download / artifact.relative_to(dataset).parent / (artifact.name + '.metadata')
        assert metadata.read_text(encoding='utf-8').splitlines()[0] == source['revision']

    inventories = defaultdict(set)
    with open_csv(output / 'repozytoria.csv') as stream:
        selected = {row['repozytorium']: int(row['liczba_sciezek']) for row in csv.DictReader(stream)}
    with open_csv(BASE / 'wyniki-50k/wszystkie_skille.csv') as stream:
        for row in csv.DictReader(stream):
            if row['repozytorium'] in selected:
                inventories[row['repozytorium']].add(row['skill'])
    assert {repo: len(paths) for repo, paths in inventories.items()} == selected

    with duckdb.connect(config={'threads': 2}) as database:
        pairs = database.execute('''
            SELECT a.repo_full_name, a.path, a.file_sha
            FROM read_parquet(?) AS a
            JOIN read_csv(?, header=true, all_varchar=true) AS s
              ON a.repo_full_name = s.repozytorium
        ''', [[str(path) for path in artifacts], str(output / 'repozytoria.csv')]).fetchall()
    by_repo = defaultdict(dict)
    for repo, skill, sha in pairs:
        assert sha and (skill not in by_repo[repo] or by_repo[repo][skill] == sha)
        by_repo[repo][skill] = sha
    assert {repo: set(paths) for repo, paths in by_repo.items()} == inventories
    with open_csv(output / 'skille-z-hashami.csv', 'x') as stream:
        writer = csv.writer(stream)
        writer.writerow(['repozytorium', 'skill', 'file_sha'])
        writer.writerows((repo, path, sha) for repo, skills in sorted(by_repo.items()) for path, sha in sorted(skills.items()))

    by_name = defaultdict(lambda: defaultdict(set))
    by_path = defaultdict(lambda: defaultdict(set))
    with open_csv(output / 'wynik/klasyfikacja.csv') as stream:
        for row in csv.DictReader(stream):
            if row['byt'] == 'plik':
                repo = row['repozytorium']
                sha = by_repo[repo][row['skill']]
                by_name[repo][row['nazwa']].add(sha)
                if row['cel_w_repo']:
                    by_path[repo][row['cel_w_repo']].add(sha)

    totals = Counter()
    with open_csv(output / 'miary-po-scaleniu.csv', 'x') as stream:
        writer = csv.writer(stream)
        writer.writerow(['repozytorium', 'skille', 'nazwy', 'wspolne_nazwy', 'skille_ze_wspolna_nazwa', 'pary_skilli',
                         'pary_skilli_ze_wspolna_nazwa', 'odsetek_skilli', 'odsetek_nazw', 'odsetek_par', 'wspolne_sciezki'])
        for repo, paths in sorted(by_repo.items()):
            size = len(set(paths.values()))
            result = metrics(by_name[repo], size)
            targets = sum(len(shas) >= 2 for shas in by_path[repo].values())
            writer.writerow([repo, size, result['nazwy'], result['wspolne_nazwy'], result['skille_ze_wspolna_nazwa'],
                             result['pary_skilli'], result['pary_skilli_ze_wspolna_nazwa'],
                             result['skille_ze_wspolna_nazwa'] / size,
                             result['wspolne_nazwy'] / result['nazwy'] if result['nazwy'] else '',
                             result['pary_skilli_ze_wspolna_nazwa'] / result['pary_skilli'] if result['pary_skilli'] else '', targets])
            totals.update(result)
            totals.update(skille=size, wspolne_sciezki=targets)
    report = {'rewizja': source['revision'], 'repozytoria': len(by_repo), 'sciezki': sum(selected.values()),
              'sciezki_zgodne_z_archiwum': True, 'miary': totals, 'czas_s': perf_counter() - started}
    (output / 'miary-po-scaleniu.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(report)


if __name__ == '__main__':
    run(Path(sys.argv[1]), Path(sys.argv[2]))

import csv
import hashlib
import importlib.util
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter, process_time
from types import SimpleNamespace


BASE = Path(__file__).resolve().parent.parent
SEED = 'uw-msr27-benchmark-2500-2026-12-17'
INPUTS = ('odwolania.csv', 'odrzucone-technologie.csv')


def open_csv(path, mode='r'):
    return path.open(mode, encoding='utf-8-sig', newline='')


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def run(output):
    started = perf_counter()
    output.mkdir()
    inputs = output / 'wejscie'
    inputs.mkdir()
    source_list = BASE / 'dane/wylosowane.csv'
    with open_csv(source_list) as stream:
        candidates = csv.DictReader(stream)
        fields = candidates.fieldnames
        strata = defaultdict(list)
        for row in candidates:
            strata[row['warstwa']].append(row)
    size = sum(map(len, strata.values()))
    assert size == 50_000
    quotas = {layer: divmod(len(rows) * 2500, size) for layer, rows in strata.items()}
    remainders = 2500 - sum(quota for quota, _ in quotas.values())
    extra = sorted(quotas, key=lambda layer: (-quotas[layer][1], layer))[:remainders]
    selected = []
    for layer, rows in sorted(strata.items()):
        rows.sort(key=lambda row: (hashlib.sha256(f'{SEED}\0{row["repozytorium"]}'.encode()).digest(), row['repozytorium']))
        selected.extend(rows[:quotas[layer][0] + (layer in extra)])
    repositories = {row['repozytorium'] for row in selected}
    assert len(repositories) == 2500
    with open_csv(output / 'repozytoria.csv', 'x') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(selected)

    prep_started = perf_counter()
    input_rows = Counter()
    for name in INPUTS:
        with open_csv(BASE / 'wyniki-50k' / name) as source, open_csv(inputs / name, 'x') as destination:
            reader = csv.reader(source)
            writer = csv.writer(destination)
            header = next(reader)
            writer.writerow(header)
            index = header.index('repozytorium')
            for row in reader:
                if row[index] in repositories:
                    writer.writerow(row)
                    input_rows[name] += 1
        print(f'{name}: {input_rows[name]} wierszy w próbce', flush=True)
    prep_seconds = perf_counter() - prep_started

    classifier_path = BASE / 'klasyfikuj_kandydatow.py'
    spec = importlib.util.spec_from_file_location('uw_msr_classifier', classifier_path)
    classifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(classifier)
    settings = SimpleNamespace(dane=inputs / INPUTS[0], odrzucone=inputs / INPUTS[1],
                               repo=None, limit=None, openai_wszystkie=False)
    cached = classifier.klasyfikuj
    timings = []
    expected_hashes = None
    for index, use_cache in enumerate((True, False, False, True)):
        path = output / 'wynik' if index == 0 else output / 'porownanie'
        path.mkdir()
        cached.cache_clear()
        classifier.klasyfikuj = cached if use_cache else cached.__wrapped__
        wall, cpu = perf_counter(), process_time()
        counts = classifier.przetworz(settings, None, path)
        timings.append({'cache': use_cache, 'wall_s': perf_counter() - wall,
                        'cpu_s': process_time() - cpu, **cached.cache_info()._asdict()})
        if index == 0:
            first_result_s = perf_counter() - started
        print(timings[-1], flush=True)
        hashes = {f.name: digest(f) for f in path.iterdir()}
        if expected_hashes is None:
            expected_hashes = hashes
        assert hashes == expected_hashes and sum(counts.values()) == sum(input_rows.values())
        if index:
            for file in path.iterdir():
                file.unlink()
            path.rmdir()

    rng = random.Random(SEED + '/blind-audit/v1')
    audit = []
    per_repo = defaultdict(Counter)
    with open_csv(output / 'wynik/klasyfikacja.csv') as stream:
        rows = csv.DictReader(stream)
        blind_fields = ['id', 'repozytorium', 'skill', 'linia', 'poczatek', 'zapis', 'kontekst']
        for ordinal, row in enumerate(rows, 1):
            per_repo[row['repozytorium']][row['byt']] += 1
            sample = {key: row[key] for key in blind_fields[1:]}
            sample['id'] = ordinal
            if len(audit) < 80:
                audit.append(sample)
            else:
                slot = rng.randrange(ordinal)
                if slot < len(audit):
                    audit[slot] = sample
    by_kind = Counter()
    by_kind_repo = defaultdict(set)
    with open_csv(output / 'wynik/wspolni-kandydaci.csv') as stream:
        for row in csv.DictReader(stream):
            kind = row['porownanie']
            by_kind[kind] += 1
            by_kind_repo[kind].add(row['repozytorium'])
            per_repo[row['repozytorium']]['wspolni_' + kind] += 1
    with open_csv(output / 'repozytoria-wynik.csv', 'x') as stream:
        fields = ['repozytorium', 'warstwa', 'wzmianki', *sorted(counts), 'wspolni_nazwa', 'wspolni_sciezka']
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in selected:
            name = row['repozytorium']
            stats = per_repo[name]
            writer.writerow(dict(repozytorium=name, warstwa=row['warstwa'],
                                 wzmianki=sum(stats[kind] for kind in counts),
                                 **{field: stats[field] for field in fields[3:]}))
    with open_csv(output / 'proba-slepa.csv', 'x') as stream:
        writer = csv.DictWriter(stream, fieldnames=blind_fields)
        writer.writeheader()
        writer.writerows(sorted(audit, key=lambda row: row['id']))
    report = {'seed': SEED, 'repozytoria': len(repositories), 'lista_sha256': digest(source_list),
              'klasyfikator_sha256': digest(classifier_path), 'warstwy': Counter(row['warstwa'] for row in selected),
              'liczba_wierszy_wejscia': input_rows, 'filtracja_s': prep_seconds, 'przebiegi': timings,
              'pierwszy_wynik_s': first_result_s, 'wyniki_sha256': expected_hashes, 'klasy': counts,
              'bez_wzmianek': sum(not any(per_repo[repo][kind] for kind in counts) for repo in repositories),
              'grupy_wspolne': by_kind, 'repo_z_grupami': {k: len(v) for k, v in by_kind_repo.items()},
              'benchmark_lacznie_s': perf_counter() - started, 'wywolania_api': 0, 'koszt_api_usd': 0}
    (output / 'benchmark.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    run(parser.parse_args().output)

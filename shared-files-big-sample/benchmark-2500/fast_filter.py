import csv
import itertools
import json
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from benchmark import BASE, INPUTS, digest, open_csv


def filter_rows(source, target, slugs):
    with source.open('rb', buffering=1024 * 1024) as original, target.open('xb', buffering=1024 * 1024) as output:
        header = original.readline()
        assert header.decode('utf-8-sig').split(',', 1)[0] == 'repozytorium'
        output.write(header)
        continued = False
        keep = False
        count = 0
        for line in original:
            if not continued:
                slug = line.partition(b',')[0].strip(b'"')
                keep = slug in slugs
                count += keep
            if keep:
                output.write(line)
            # Escaped CSV quote pairs have even parity, including on multiline records.
            continued ^= bool(line.count(b'"') % 2)
        assert not continued
    return count


def benchmark(run):
    with open_csv(run / 'repozytoria.csv') as stream:
        names = {row['repozytorium'].encode('ascii') for row in csv.DictReader(stream)}
    assert all(re.fullmatch(rb'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', slug) for slug in names)
    output = {}
    with TemporaryDirectory(dir=run) as temporary:
        for name in INPUTS:
            candidate = Path(temporary) / name
            baseline = run / 'wejscie' / name
            started = perf_counter()
            count = filter_rows(BASE / 'wyniki-50k' / name, candidate, names)
            elapsed = perf_counter() - started
            byte_equal = digest(candidate) == digest(baseline)
            if not byte_equal:
                missing = object()
                with open_csv(candidate) as left, open_csv(baseline) as right:
                    assert all(a == b for a, b in itertools.zip_longest(csv.reader(left), csv.reader(right), fillvalue=missing))
            output[name] = {'seconds': elapsed, 'rows': count, 'byte_equal': byte_equal, 'csv_equal': True}
            print(name, output[name], flush=True)
    (run / 'szybka-filtracja.json').write_text(json.dumps(output, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    benchmark(Path(sys.argv[1]))

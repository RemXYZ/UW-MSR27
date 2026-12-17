import csv
import json
import sys
from collections import Counter
from math import sqrt
from pathlib import Path


def interval(successes, total):
    if not total:
        return None
    proportion = successes / total
    z = 1.959964
    denominator = 1 + z * z / total
    center = (proportion + z * z / (2 * total)) / denominator
    radius = z * sqrt(proportion * (1 - proportion) / total + z * z / (4 * total * total)) / denominator
    return [max(0, center - radius), min(1, center + radius)]


def measure(run, labels_path, corrections_path=None):
    with labels_path.open(encoding='utf-8-sig', newline='') as stream:
        labels = {int(row['id']): row['ocena'] for row in csv.DictReader(stream)}
    filename = 'ocena-jakosci.json'
    if corrections_path:
        with corrections_path.open(encoding='utf-8-sig', newline='') as stream:
            corrections = {int(row['id']): row['ocena'] for row in csv.DictReader(stream)}
        assert corrections.keys() <= labels.keys()
        labels.update(corrections)
        filename = 'ocena-jakosci-po-kontroli.json'
    with (run / 'proba-slepa.csv').open(encoding='utf-8-sig', newline='') as stream:
        expected = {int(row['id']): row for row in csv.DictReader(stream)}
    assert labels.keys() == expected.keys()
    assert set(labels.values()) <= {'plik', 'inne', 'niejasne'}
    audited = []
    with (run / 'wynik/klasyfikacja.csv').open(encoding='utf-8-sig', newline='') as stream:
        for index, row in enumerate(csv.DictReader(stream), 1):
            if index in labels:
                assert all(row[field] == value for field, value in expected[index].items() if field != 'id')
                audited.append({'id': index, 'ocena': labels[index], 'przewidywanie': row['byt'],
                                'ekstraktor_przyjal': row['zrodlo'] == 'wykrycia'})
    assert len(audited) == len(labels)
    confusion = Counter((row['ocena'], 'plik' if row['przewidywanie'] == 'plik' else 'inne') for row in audited)
    tp, fp, fn, tn = (confusion[key] for key in (('plik', 'plik'), ('inne', 'plik'), ('plik', 'inne'), ('inne', 'inne')))
    unknown_positive = confusion['niejasne', 'plik']
    unknown_negative = confusion['niejasne', 'inne']
    original_tp = sum(row['ekstraktor_przyjal'] and row['ocena'] == 'plik' for row in audited)
    original_fp = sum(row['ekstraktor_przyjal'] and row['ocena'] == 'inne' for row in audited)
    report = {'n': len(audited), 'tp': tp, 'fp': fp, 'fn': fn, 'tn': tn,
              'niejasne_przewidziane_plik': unknown_positive, 'niejasne_przewidziane_inne': unknown_negative,
              'precyzja': tp / (tp + fp), 'precyzja_ci95_wilson': interval(tp, tp + fp),
              'precyzja_z_niejasnymi_granice': [tp / (tp + fp + unknown_positive),
                                              (tp + unknown_positive) / (tp + fp + unknown_positive)],
              'czulosc': tp / (tp + fn), 'czulosc_ci95_wilson': interval(tp, tp + fn),
              'ekstraktor_precyzja': original_tp / (original_tp + original_fp),
              'ekstraktor_czulosc': original_tp / (tp + fn), 'wiersze': audited}
    (run / filename).write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print({k: v for k, v in report.items() if k != 'wiersze'})


if __name__ == '__main__':
    measure(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]) if len(sys.argv) > 3 else None)

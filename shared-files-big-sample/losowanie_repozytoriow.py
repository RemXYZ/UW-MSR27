"""Losuje kandydatów w warstwach; nie wykonuje kwalifikacji repozytoriów."""
import argparse
import csv
import hashlib
import json
import platform
import secrets
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCE = BASE.parent / 'gitskills-repos/results/skills_per_repository.csv'
REVISION = 'ebab17454a7c236f8f26b183567f1a126f42e3f8'
STRATA = [(2, 5, 26000), (6, 15, 14500), (16, 50, 6500),
          (51, 100, 1600), (101, 500, 1300), (501, None, 100)]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--zrodlo', type=Path, default=SOURCE)
    parser.add_argument('--wyjscie', type=Path, required=True, help='Nowy lub pusty katalog')
    parser.add_argument('--seed', help='Ziarno do odtworzenia; bez niego losowane jest nowe ziarno')
    args = parser.parse_args()
    if args.wyjscie.exists() and (not args.wyjscie.is_dir() or any(args.wyjscie.iterdir())):
        parser.error('Katalog wyjsciowy musi byc nowy albo pusty')
    if args.seed is not None and not args.seed:
        parser.error('Ziarno nie moze byc puste')
    seed = args.seed if args.seed is not None else secrets.token_hex(16)
    with args.zrodlo.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if not {'repo_full_name', 'n_skills'} <= set(reader.fieldnames or []):
            parser.error('Brak kolumn repo_full_name lub n_skills')
        source = list(reader)
    if not source:
        parser.error('Pusta lista wejsciowa')
    names = set()
    case_variants = defaultdict(list)
    pools = [[] for _ in STRATA]
    excluded_small = 0
    for r in source:
        name = r['repo_full_name']
        if not name or '/' not in name or name in names:
            parser.error('Nieprawidlowa lub powtorzona nazwa: ' + str(name))
        names.add(name)
        case_variants[name.casefold()].append(name)
        try:
            count = int(r['n_skills'])
        except (ValueError, TypeError):
            parser.error('Nieprawidlowa liczba artefaktow: ' + name)
        if count < 0:
            parser.error('Ujemna liczba artefaktow: ' + name)
        if count < 2:
            excluded_small += 1
            continue
        for i, (low, high, _) in enumerate(STRATA):
            if count >= low and (high is None or count <= high):
                pools[i].append((name, count))
                break
        else:
            raise RuntimeError('Repozytorium nie nalezy do zadnej warstwy: ' + name)
    selected = []
    info = []
    for (low, high, n), pool in zip(STRATA, pools):
        if len(pool) < n:
            parser.error(f'Za mala warstwa {low}-{high}: {len(pool)} < {n}')
        pool.sort(key=lambda r: (hashlib.sha256((seed+'\0'+r[0]).encode('utf-8')).digest(), r[0]))
        label = f'{low}-{high}' if high is not None else f'{low}+'
        for rank, (name, count) in enumerate(pool[:n], 1):
            selected.append({'repozytorium': name, 'liczba_sciezek': count, 'warstwa': label,
                'losowanie_pozycja': rank, 'liczba_w_warstwie': len(pool), 'liczba_losowana': n,
                'prawdopodobienstwo_doboru': format(n / len(pool), '.17g'),
                'status_kwalifikacji': 'nie sprawdzono'})
        info.append({'warstwa': label, 'minimalna_liczba_sciezek': low, 'maksymalna_liczba_sciezek': high,
                     'populacja': len(pool), 'wylosowane': n, 'prawdopodobienstwo_doboru': n / len(pool)})
    if len(selected) != 50000:
        raise RuntimeError('Niezgodna liczba wylosowanych repozytoriow')
    args.wyjscie.mkdir(parents=True, exist_ok=True)
    csv_path = args.wyjscie / 'wylosowane.csv'
    with csv_path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(selected[0])); writer.writeheader(); writer.writerows(selected)
    meta = {'dataset': 'mvaccargiu/gitskills', 'revision': REVISION,
            'lista_zrodlowa': 'gitskills-repos/results/skills_per_repository.csv',
            'sha256_listy_zrodlowej': sha256(args.zrodlo), 'repozytoriow_w_zrodle': len(source),
            'repozytoriow_ponizej_2_sciezek': excluded_small,
            'populacja_losowania': sum(len(pool) for pool in pools),
            'opis_liczby_sciezek': 'Liczba roznych sciezek artefaktow z GitSkills; nie jest to liczba zweryfikowanych skilli ani roznych tresci.',
            'seed': seed,
            'algorytm': 'W kazdej warstwie sortowanie po SHA-256 UTF-8(seed + NUL + repo_full_name), rozstrzyganie remisow po nazwie; wybor pierwszych n.',
            'warstwy': info, 'liczba_wylosowanych': len(selected), 'sha256_wylosowanych': sha256(csv_path),
            'sha256_skryptu': sha256(Path(__file__)), 'python': platform.python_version(),
            'czas_utc': datetime.now(timezone.utc).isoformat(),
            'nazwy_rozniace_sie_tylko_wielkoscia_liter': [v for v in case_variants.values() if len(v) > 1],
            'uwaga_o_nazwach': 'Dokladne nazwy repo_full_name ze zbioru sa osobnymi rekordami. Warianty wielkosci liter moga odnosic sie do tego samego repozytorium i wymagaja sprawdzenia.',
            'kwalifikacja': 'Nie przeprowadzono; lista zawiera kandydatow, nie repozytoria zakwalifikowane.',
            'pilotaz': 'Populacja nie wyklucza 20 kandydatow z pilotazu. Nie jest to decyzja o ich kwalifikacji.',
            'prawdopodobienstwa': 'n_h / N_h dla pierwotnego losowania w warstwie; kwalifikacja i ewentualne zastepstwa wymagaja osobnego zapisu.'}
    (args.wyjscie / 'losowanie.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(f'Wylosowano {len(selected)} kandydatow; seed: {seed}; wyniki: {args.wyjscie}')


if __name__ == '__main__':
    main()

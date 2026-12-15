import csv
import argparse
import json
import posixpath
import re
from collections import Counter, defaultdict
from itertools import combinations
import random
import sys
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

parser = argparse.ArgumentParser(description="Analiza zakwalifikowanych repozytoriow GitSkills")
parser.add_argument("--dane", type=Path, required=True, help="Plik dane-skilli.json z przygotuj_dane.py")
parser.add_argument("--wyjscie", type=Path, required=True, help="Nowy lub pusty katalog wynikow")
parser.add_argument("--seed", required=True, help="Ziarno losowania probki do oceny")
parser.add_argument("--liczba-weryfikacji", type=int, default=100)
parser.add_argument("--kandydaci-bez-kwalifikacji", action="store_true", help="Analizuj kandydatow bez kwalifikacji; wynik nie stanowi analizy zakwalifikowanych repozytoriow")
args = parser.parse_args()
if args.liczba_weryfikacji < 0:
    parser.error("Liczba weryfikacji nie moze byc ujemna")
if args.wyjscie.exists() and (not args.wyjscie.is_dir() or any(args.wyjscie.iterdir())):
    parser.error("Katalog wynikow musi byc nowy albo pusty")
RESULTS = args.wyjscie
with args.dane.open(encoding="utf-8") as source:
    data = json.load(source)
repos = data["repositories"]
expected_status = "nie_sprawdzono" if args.kandydaci_bez_kwalifikacji else "zakwalifikowane"
if not repos or any(r.get("eligibility") != expected_status for r in repos):
    parser.error("Status repozytoriow jest niezgodny z wybranym trybem analizy")
RESULTS.mkdir(parents=True, exist_ok=True)
# Only agreed file extensions and common extensionless names; do not match a prefix of a longer suffix.
extensions = 'md mdx txt rst pdf html htm tex json jsonl yaml yml toml ini xml csv tsv py pyi ipynb js jsx mjs cjs ts tsx java kt kts scala groovy c h cc cpp cxx hpp cs go rs php rb swift dart ex exs erl lua r sql sh bash ps1 bat css scss sass'.split()
suffix = '|'.join(sorted(extensions, key=len, reverse=True))
special = r'Dockerfile|Makefile|README|Gemfile|\.gitignore|\.env'
pattern = re.compile(r'(?<![\w/.:@-])(?:\.{0,2}/)?(?:[\w~${}<>+,.-]+/)*(?:(?:[^\W_]|\{)[\w${}+,.-]*\.(?:' + suffix + r')|(?:' + special + r'))(?![\w])(?:#[\w-]+)?', re.IGNORECASE)
fence_pattern = re.compile(r'^ {0,3}(`{3,}|~{3,})(.*)$')
import_statement = re.compile(r'^\s*(?:import\b|export\b|from\b|(?:const|let|var)\b[^;]*\brequire\s*\(|require\s*\()')

def example_import(line, start, end, in_fence):
    """Oznacza dosłowną ścieżkę w cudzysłowie w instrukcji importu bloku kodu."""
    if not in_fence or not import_statement.match(line):
        return False
    return bool(start > 0 and end < len(line) and line[start - 1] in "'\"`" and line[end] == line[start - 1])

def shared_pair_count(feature_sets):
    """Dokładna liczba par z przecięciem; identyczne zbiory są grupowane."""
    counts = Counter(frozenset(s) for s in feature_sets if s)
    groups = list(counts.items())
    masks = defaultdict(int)
    weight_masks = defaultdict(int)
    for i, (features, _) in enumerate(groups):
        weight_masks[groups[i][1]] |= 1 << i
        for feature in features:
            masks[feature] |= 1 << i
    result = sum(n * (n - 1) // 2 for _, n in groups)
    for i, (features, n) in enumerate(groups):
        related = 0
        for feature in features:
            related |= masks[feature]
        related &= ~((1 << (i + 1)) - 1)
        result += n * sum(weight * (related & mask).bit_count() for weight, mask in weight_masks.items())
    return result

rows = []
rejected_technologies = []
skills = []
for repo in repos:
    for occ in repo['occurrences']:
        name, skill = repo['repository'], occ['path']
        skills.append((name, skill))
        content = data['contents'][occ['file_sha']]['text']
        fence = None
        for number, line in enumerate(content.splitlines(), 1):
            marker = fence_pattern.match(line)
            if marker:
                token, rest = marker.groups()
                if fence is None:
                    fence = token
                    continue
                if token[0] == fence[0] and len(token) >= len(fence) and not rest.strip():
                    fence = None
                    continue
            for m in pattern.finditer(line):
                raw = m.group()
                # HTML closing tag marker is punctuation, not part of the filename.
                leading_markers = len(raw) - len(raw.lstrip('>'))
                raw = raw[leading_markers:]
                if raw.lower() in {'e.g', 'i.e'}:
                    continue
                start = m.start() + leading_markers
                prefix = line[max(0, start-100):start]
                if re.search(r'(?:https?://|www\.|[\w.+-]+@)[^\s]*$', prefix):
                    continue
                if raw.lower().endswith(('.com', '.org', '.io', '.dev', '.ai', '.net')):
                    continue
                path = raw.split('#')[0]
                basename = posixpath.basename(path.replace('\\', '/'))
                # Compare the complete spelling, not the basename of a path.
                if path.casefold() in {'node.js', 'next.js', 'react/next.js', 'mermaid.js'}:
                    rejected_technologies.append(dict(repozytorium=name, skill=skill, linia=number,
                        poczatek=start, zapis=raw, powod='nazwa_technologii' if '/' not in path else 'polaczenie_technologii',
                        kontekst=line.strip()[:500]))
                    continue
                if basename.lower().split('.')[0] == 'license':
                    continue
                context_type = 'import_w_przykladzie' if example_import(line, start, m.end(), fence is not None) else 'pozostale'
                uncertain = bool(re.search(r'[${}<>*~]', path)) or path.startswith('/')
                # Bare names and repository-root-looking paths are ambiguous without the repository tree.
                if not path.startswith(('./', '../')):
                    uncertain = True
                resolved = posixpath.normpath(posixpath.join(posixpath.dirname(skill), path)) if not path.startswith('/') else ''
                if resolved.startswith('../'):
                    uncertain = True
                if context_type == 'import_w_przykladzie':
                    uncertain = True
                    resolved = ''
                # Expand explicit comma lists in the basename; a single brace element is a placeholder.
                names = [(basename, False)]
                while True:
                    changed = False
                    expanded = []
                    for candidate, derived in names:
                        brace = re.search(r'\{([^{}]+)\}', candidate)
                        if brace and ',' in brace.group(1):
                            choices = brace.group(1).split(',')
                            if len(choices) <= 30 and all(re.fullmatch(r'[\w.-]+', c) for c in choices) and len(names) * len(choices) <= 100:
                                expanded.extend((candidate[:brace.start()] + c + candidate[brace.end():], True) for c in choices)
                                changed = True
                                continue
                        expanded.append((candidate, derived))
                    names = expanded
                    if not changed:
                        break
                for candidate, derived in names:
                    kind = 'szablon' if re.search(r'\{[^{}]+\}', candidate) else 'nazwa'
                    rows.append(dict(repozytorium=name, skill=skill, linia=number, poczatek=start, koniec=m.end(), nazwa=candidate, typ=kind, rozwiniete='tak' if derived else 'nie', zapis=raw,
                                     sciezka_wzgledem_skilla=resolved, pewnosc='wątpliwe' if uncertain else 'względne', rodzaj_kontekstu=context_type,
                                     kontekst=line.strip()[:500]))

def write(name, fields, records):
    with (RESULTS / name).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(records)

# Index once so that larger samples do not repeatedly scan all detections.
rows_by_repo = defaultdict(list)
rows_by_skill = Counter()
skills_by_repo = defaultdict(list)
for r in rows:
    rows_by_repo[r['repozytorium']].append(r)
    rows_by_skill[(r['repozytorium'], r['skill'])] += 1
for name, skill in skills:
    skills_by_repo[name].append(skill)

write('odwolania.csv', ['repozytorium','skill','linia','poczatek','koniec','nazwa','typ','rozwiniete','zapis','sciezka_wzgledem_skilla','pewnosc','rodzaj_kontekstu','kontekst'], rows)
write('odrzucone-technologie.csv', ['repozytorium','skill','linia','poczatek','zapis','powod','kontekst'], rejected_technologies)
groups = defaultdict(list)
for r in rows:
    if r['pewnosc'] == 'względne':
        groups[(r['repozytorium'], r['sciezka_wzgledem_skilla'])].append(r)
shared = []
for (repo, path), refs in sorted(groups.items()):
    unique = sorted({r['skill'] for r in refs})
    if len(unique) >= 2:
        shared.append(dict(repozytorium=repo, plik=path, liczba_skilli=len(unique), wystapienia=len(refs), skille=' | '.join(unique)))
write('wspolne.csv', ['repozytorium','plik','liczba_skilli','wystapienia','skille'], shared)
literal = defaultdict(list)
for r in rows:
    literal[(r['repozytorium'], r['nazwa'])].append(r)
repeated = []
for (repo, path), refs in sorted(literal.items()):
    unique = sorted({r['skill'] for r in refs})
    if len(unique) >= 2:
        repeated.append(dict(repozytorium=repo, zapis=path, liczba_skilli=len(unique), wystapienia=len(refs), skille=' | '.join(unique)))
write('powtorzone_zapisy_kandydaci.csv', ['repozytorium','zapis','liczba_skilli','wystapienia','skille'], repeated)
write('wszystkie_skille.csv', ['repozytorium','skill','liczba_kandydatow'], [dict(repozytorium=n,skill=s,liczba_kandydatow=rows_by_skill[(n, s)]) for n,s in skills])
summary = []
for repo in repos:
    name = repo['repository']; ss = skills_by_repo[name]; rr = rows_by_repo[name]; sh = [s for s in shared if s['repozytorium'] == name]
    summary.append(dict(repozytorium=name, skille=len(ss), skille_z_kandydatem=len({r['skill'] for r in rr}), kandydaty=len(rr), wzgledne=sum(r['pewnosc']=='względne' for r in rr), wspolne_pliki=len(sh)))
write('podsumowanie.csv', list(summary[0]), summary)
print('skills',len(skills),'candidates',len(rows),'relative',sum(r['pewnosc']=='względne' for r in rows),'shared',len(shared))


# Count names once per skill and keep identical content separate only in the first variant.
metrics = []
rankings = []
for repo in repos:
    name = repo['repository']
    occurrences = repo['occurrences']
    ref_rows = rows_by_repo[name]
    for variant in ('wystapienia', 'unikalne_tresci'):
        identity = {o['path']: (o['path'] if variant == 'wystapienia' else o['file_sha']) for o in occurrences}
        skill_names = {v: set() for v in identity.values()}
        for r in ref_rows:
            skill_names[identity[r['skill']]].add(r['nazwa'])
        name_skills = defaultdict(set)
        for skill, names in skill_names.items():
            for filename in names:
                name_skills[filename].add(skill)
        common = {n for n, ss in name_skills.items() if len(ss) >= 2}
        affected = sum(bool(ns & common) for ns in skill_names.values())
        shared_pairs = shared_pair_count(skill_names.values())
        n = len(skill_names)
        metrics.append(dict(repozytorium=name, wariant=variant, skille=n, skille_wspolna_nazwa=affected, nazwy=len(name_skills), nazwy_wspolne=len(common), pary_skilli=n*(n-1)//2, pary_wspolna_nazwa=shared_pairs))
        for filename in sorted(common, key=lambda x: (-len(name_skills[x]), x.casefold(), x)):
            rankings.append(dict(repozytorium=name, wariant=variant, nazwa=filename, liczba_skilli=len(name_skills[filename])))
write('miary.csv', ['repozytorium','wariant','skille','skille_wspolna_nazwa','nazwy','nazwy_wspolne','pary_skilli','pary_wspolna_nazwa'], metrics)
write('ranking.csv', ['repozytorium','wariant','nazwa','liczba_skilli'], rankings)

# Path analysis is conditional on an explicit ./ or ../ path. A path is only
# normalized relative to the skill's directory; existence and intent are not verified.
path_records = []
path_summary = []
path_metrics = []
path_ranking = []
for repo in repos:
    name = repo['repository']
    refs = rows_by_repo[name]
    identity_by_path = {o['path']: o['file_sha'] for o in repo['occurrences']}
    repo_records = []
    for r in refs:
        raw_path = r['zapis'].split('#')[0]
        shape = ('bezwzgledna' if raw_path.startswith('/') else 'wzgledna_jawna' if raw_path.startswith(('./', '../')) else
                 'bez_sciezki' if '/' not in raw_path and '\\' not in raw_path else 'inna_sciezka')
        if '/' not in raw_path and '\\' not in raw_path:
            category = 'bez_sciezki'
        elif r['pewnosc'] == 'względne':
            category = 'wzgledna_wyliczona'
        else:
            category = 'sciezka_nierozstrzygnieta'
        record = {**r, 'rodzaj_sciezki': shape, 'kategoria_sciezki': category,
                  'sciezka_do_porownania': r['sciezka_wzgledem_skilla'] if category == 'wzgledna_wyliczona' else ''}
        path_records.append(record)
        repo_records.append(record)
    counts = Counter(r['kategoria_sciezki'] for r in repo_records)
    path_summary.append(dict(repozytorium=name, odwolania=len(repo_records),
        bez_sciezki=counts['bez_sciezki'], bez_sciezki_rozne_nazwy=len({r['nazwa'] for r in repo_records if r['kategoria_sciezki'] == 'bez_sciezki'}),
        wzgledna_wyliczona=counts['wzgledna_wyliczona'], sciezka_nierozstrzygnieta=counts['sciezka_nierozstrzygnieta'],
        import_w_przykladzie=sum(r['rodzaj_kontekstu'] == 'import_w_przykladzie' for r in repo_records)))
    for variant in ('wystapienia', 'unikalne_tresci'):
        skill_paths = defaultdict(set)
        for r in repo_records:
            if r['kategoria_sciezki'] == 'wzgledna_wyliczona':
                ident = r['skill'] if variant == 'wystapienia' else identity_by_path[r['skill']]
                skill_paths[ident].add(r['sciezka_do_porownania'])
        path_skills = defaultdict(set)
        for ident, paths in skill_paths.items():
            for path in paths:
                path_skills[path].add(ident)
        common_paths = {path for path, sk in path_skills.items() if len(sk) >= 2}
        n = len(skill_paths)
        path_metrics.append(dict(repozytorium=name, wariant=variant, skille_z_wyliczona_sciezka=n,
            skille_wspolna_sciezka=sum(bool(paths & common_paths) for paths in skill_paths.values()),
            wyliczone_sciezki=len(path_skills), wspolne_sciezki=len(common_paths),
            pary_skilli_z_wyliczona_sciezka=n*(n-1)//2,
            pary_wspolna_sciezka=shared_pair_count(skill_paths.values())))
        for path in sorted(common_paths, key=lambda x: (-len(path_skills[x]), x.casefold(), x)):
            matching_refs = [r for r in repo_records if r['sciezka_do_porownania'] == path]
            path_ranking.append(dict(repozytorium=name, wariant=variant, sciezka=path,
                liczba_skilli=len(path_skills[path]), wystapienia_odwolan=len(matching_refs),
                skille=' | '.join(sorted({r['skill'] for r in matching_refs}))))
write('analiza-sciezek.csv', ['repozytorium','skill','linia','nazwa','zapis','rodzaj_sciezki','rodzaj_kontekstu','kategoria_sciezki','sciezka_do_porownania','kontekst'],
      [{k:r[k] for k in ('repozytorium','skill','linia','nazwa','zapis','rodzaj_sciezki','rodzaj_kontekstu','kategoria_sciezki','sciezka_do_porownania','kontekst')} for r in path_records])
write('podsumowanie-sciezek.csv', ['repozytorium','odwolania','bez_sciezki','bez_sciezki_rozne_nazwy','wzgledna_wyliczona','sciezka_nierozstrzygnieta','import_w_przykladzie'], path_summary)
write('miary-sciezek.csv', ['repozytorium','wariant','skille_z_wyliczona_sciezka','skille_wspolna_sciezka','wyliczone_sciezki','wspolne_sciezki','pary_skilli_z_wyliczona_sciezka','pary_wspolna_sciezka'], path_metrics)
write('wspolne-sciezki.csv', ['repozytorium','wariant','sciezka','liczba_skilli','wystapienia_odwolan','skille'], path_ranking)
# A seeded sample of occurrences; expanded members and copied skills remain separate.
sample = random.Random(args.seed).sample(rows, min(args.liczba_weryfikacji, len(rows)))
write('probka-do-weryfikacji.csv', ['repozytorium','skill','linia','poczatek','nazwa','typ','zapis','kontekst','ocena','uwagi'], [dict(**{k:r[k] for k in ('repozytorium','skill','linia','poczatek','nazwa','typ','zapis','kontekst')}, ocena='', uwagi='') for r in sample])

import hashlib
import platform
from datetime import datetime, timezone

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

metadata = {'dataset': data.get('source'), 'revision': data.get('revision'),
    'status_repozytoriow': expected_status,
    'dane_sha256': digest(args.dane), 'skrypt_sha256': digest(Path(__file__)),
    'populacja': 'odwolania.csv', 'populacja_sha256': digest(RESULTS / 'odwolania.csv'),
    'liczba_kandydatow': len(rows), 'seed': args.seed,
    'liczba_wylosowanych': len(sample), 'liczba_zadana': args.liczba_weryfikacji,
    'algorytm': 'random.Random(seed).sample(rows, min(liczba, len(rows))); kolejnosc odwolania.csv',
    'jednostka': 'wykryte wystapienie po rozwinieciu list; kopie skilli liczone osobno',
    'python': platform.python_version(), 'czas_utc': datetime.now(timezone.utc).isoformat()}
(RESULTS / 'metadane-analizy.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

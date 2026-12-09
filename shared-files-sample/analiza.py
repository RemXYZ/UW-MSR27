import csv
import json
import posixpath
import re
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
data = json.loads((BASE.parent / 'pilot-gitskills/dla-rema/dane-dla-rema.json').read_text(encoding='utf-8'))
repos = data['repositories'][:20]
# Only agreed file extensions and common extensionless names; do not match a prefix of a longer suffix.
extensions = 'md mdx txt rst pdf html htm tex json jsonl yaml yml toml ini xml csv tsv py pyi ipynb js jsx mjs cjs ts tsx java kt kts scala groovy c h cc cpp cxx hpp cs go rs php rb swift dart ex exs erl lua r sql sh bash ps1 bat css scss sass'.split()
suffix = '|'.join(sorted(extensions, key=len, reverse=True))
special = r'Dockerfile|Makefile|README|Gemfile|\.gitignore|\.env'
pattern = re.compile(r'(?<![\w/.:@-])(?:\.{0,2}/)?(?:[\w~${}<>+,.-]+/)*(?:(?:[^\W_]|\{)[\w${}+,.-]*\.(?:' + suffix + r')|(?:' + special + r'))(?![\w])(?:#[\w-]+)?', re.IGNORECASE)
rows = []
skills = []
for repo in repos:
    for occ in repo['occurrences']:
        name, skill = repo['repository'], occ['path']
        skills.append((name, skill))
        content = data['contents'][occ['file_sha']]['text']
        for number, line in enumerate(content.splitlines(), 1):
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
                if basename.lower().split('.')[0] == 'license':
                    continue
                uncertain = bool(re.search(r'[${}<>*~]', path)) or path.startswith('/')
                # Bare names and repository-root-looking paths are ambiguous without the repository tree.
                if not path.startswith(('./', '../')):
                    uncertain = True
                resolved = posixpath.normpath(posixpath.join(posixpath.dirname(skill), path)) if not path.startswith('/') else ''
                if resolved.startswith('../'):
                    uncertain = True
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
                                     sciezka_wzgledem_skilla=resolved, pewnosc='wątpliwe' if uncertain else 'względne',
                                     kontekst=line.strip()[:500]))

def write(name, fields, records):
    with (BASE / name).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(records)

write('odwolania.csv', ['repozytorium','skill','linia','poczatek','koniec','nazwa','typ','rozwiniete','zapis','sciezka_wzgledem_skilla','pewnosc','kontekst'], rows)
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
write('wszystkie_skille.csv', ['repozytorium','skill','liczba_kandydatow'], [dict(repozytorium=n,skill=s,liczba_kandydatow=sum(r['repozytorium']==n and r['skill']==s for r in rows)) for n,s in skills])
summary = []
for repo in repos:
    name = repo['repository']; ss = [s for n,s in skills if n == name]; rr = [r for r in rows if r['repozytorium'] == name]; sh = [s for s in shared if s['repozytorium'] == name]
    summary.append(dict(repozytorium=name, skille=len(ss), skille_z_kandydatem=len({r['skill'] for r in rr}), kandydaty=len(rr), wzgledne=sum(r['pewnosc']=='względne' for r in rr), wspolne_pliki=len(sh)))
write('podsumowanie.csv', list(summary[0]), summary)
print('skills',len(skills),'candidates',len(rows),'relative',sum(r['pewnosc']=='względne' for r in rows),'shared',len(shared))
for s in shared: print(s)

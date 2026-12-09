"""Generuje lokalny przegląd kandydatów z istniejącego eksportu i CSV."""
import csv
import html
import json
import posixpath
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

base = Path(__file__).resolve().parent
out = base / 'html'
pages = out / 'przyklady'
pages.mkdir(parents=True, exist_ok=True)
data = json.loads((base.parent / 'pilot-gitskills/dla-rema/dane-dla-rema.json').read_text(encoding='utf-8'))
siblings = json.loads((base / 'pliki-pomocnicze.json').read_text(encoding='utf-8'))['repos']
with (base / 'odwolania.csv').open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
with (base / 'powtorzone_zapisy_kandydaci.csv').open(encoding='utf-8-sig', newline='') as f:
    repeated = list(csv.DictReader(f))
esc = html.escape
def filename(raw):
    return posixpath.basename(raw.split('#')[0])
style = '''*{box-sizing:border-box}body{margin:0;background:#f4f6fb;color:#17243a;font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}main{max-width:1600px;margin:auto;padding:30px 32px 55px}h1{font-size:clamp(27px,3vw,38px);line-height:1.15;letter-spacing:-.03em}.eyebrow{font-size:12px;letter-spacing:.12em;text-transform:uppercase;font-weight:700;color:#4b46bd}.muted,.note{color:#607087}.note{font-size:13px}a{color:#4540a7}.tablewrap,.card,.toolbar{background:white;border:1px solid #dce4ee;border-radius:14px}.tablewrap{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:650px}th,td{text-align:left;vertical-align:top;padding:15px;border-bottom:1px solid #e6ebf2}thead th{background:#eeeffb}.toolbar{padding:14px 18px;margin:18px 0}.card{margin:18px 0;overflow:hidden}.cardhead{padding:14px 18px}.path,code{overflow-wrap:anywhere}.grid{display:grid;grid-template-columns:minmax(260px,1fr) minmax(0,1.4fr);border-top:1px solid #dce4ee}.refs{padding:14px 18px;max-height:65vh;overflow:auto}.refs ul{padding-left:20px}.refs li{margin:5px 0;overflow-wrap:anywhere}.source{height:65vh;overflow:auto;background:#fbfcfe;border-left:1px solid #dce4ee;padding:10px 0;font:13px/1.6 ui-monospace,Consolas,monospace}.line{display:flex;min-width:max-content;padding-right:24px}.line:target{background:#fff0bc;outline:2px solid #e1b54a}.hit{background:#f1f0ff}.num{flex:0 0 52px;text-align:right;padding-right:16px;color:#8796a8;text-decoration:none}.code{white-space:pre}.badge{background:#eeeffb;color:#4540a7;border-radius:5px;padding:1px 5px;font-size:12px}.empty{color:#8894a5}@media(max-width:850px){main{padding:22px 14px}.grid{grid-template-columns:1fr}.refs{max-height:40vh}.source{height:50vh;border-left:0;border-top:1px solid #dce4ee}}'''
style += '.line:target,.hit{background:transparent;outline:0}.hit .num{color:#4540a7;font-weight:700;background:#eeeffb}.line:target .num{background:#ffe5a0;color:#503b00}mark{background:#fff0bc;color:inherit;border-radius:2px}'
style += '.badge-match{background:#d9f3e7;color:#176447}'
def page(title, body):
    return '<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+esc(title)+'</title><style>'+style+'</style></head><body><main>'+body+'</main></body></html>'

index = []
for i, repo in enumerate(data['repositories'][:20], 1):
    name = repo['repository']
    aux = siblings[name]
    aux_files = aux['files']
    covered = len(aux['representatives'])
    total = len(repo['occurrences'])
    aux_count = str(len(aux_files)) if covered else 'brak danych'
    rr = [r for r in rows if r['repozytorium'] == name]
    by_name = defaultdict(list)
    for r in rr:
        by_name[r['nazwa']].append(r)
    reps = {key for key, refs in by_name.items() if len({r['skill'] for r in refs}) >= 2}
    distinct = set(by_name)
    aux_names = {posixpath.basename(f['path']) for f in aux_files}
    matching = sum(1 for r in rr if r['nazwa'] in aux_names and r['typ'] != 'szablon')
    matching_shared = len(aux_names & reps)
    unique_skills = len({o['file_sha'] for o in repo['occurrences']})
    matching_display = str(matching) if covered else 'brak danych'
    shared_display = str(matching_shared) if covered else 'brak danych'
    index.append(f'<tr><td><a href="przyklady/repo-{i:02}.html">{esc(name)}</a></td><td>{total}</td><td>{unique_skills}</td><td>{aux_count}</td><td>{matching_display}</td><td>{shared_display}</td><td>{len(distinct)}</td><td>{len(rr)}</td><td>{len(reps)}</td></tr>')
    cards = []
    groups = defaultdict(list)
    for occ in repo['occurrences']:
        groups[occ['file_sha'] or ('missing:' + occ['path'])].append(occ)
    for j, group in enumerate(groups.values(), 1):
        occ = group[0]
        path = occ['path']
        refs = [r for r in rr if r['skill'] == path]
        grouped = defaultdict(set)
        for r in refs:
            grouped[r['nazwa']].add(int(r['linia']))
        items = []
        for raw, nums in sorted(grouped.items(), key=lambda x: x[0].lower()):
            links = ', '.join(f'<a href="#s{j}-l{n}">{n}</a>' for n in sorted(nums))
            badge = ' <span class="badge">w innych skillach</span>' if raw in reps else ''
            if raw in aux_names:
                badge += ' <span class="badge badge-match">w plikach pomocniczych</span>'
            same = [r for r in refs if r['nazwa'] == raw]
            if any(r['typ'] == 'szablon' for r in same):
                badge += ' <span class="badge">szablon</span>'
            origins = sorted({r['zapis'] for r in same if r['rozwiniete'] == 'tak'})
            origin = '<br><span class="note">Rozwinięte z: ' + ', '.join('<code>'+esc(s)+'</code>' for s in origins) + '</span>' if origins else ''
            items.append(f'<li><code>{esc(raw)}</code>{badge}{origin}<br><span class="note">Linie: {links}</span></li>')
        text = data['contents'][occ['file_sha']]['text']
        hits = {int(r['linia']) for r in refs}
        source = []
        for n, line in enumerate(text.splitlines(), 1):
            cls = 'line hit' if n in hits else 'line'
            spans = sorted({(int(r['poczatek']), int(r['koniec'])) for r in refs if int(r['linia']) == n})
            parts, cursor = [], 0
            for start, end in spans:
                parts.append(esc(line[cursor:start]))
                parts.append('<mark>' + esc(line[start:end]) + '</mark>')
                cursor = end
            parts.append(esc(line[cursor:]))
            source.append(f'<div class="{cls}" id="s{j}-l{n}"><a class="num" href="#s{j}-l{n}">{n}</a><span class="code">{"".join(parts)}</span></div>')
        content = '<ul>'+''.join(items)+'</ul>' if items else '<p class="empty">Nie wykryto kandydatów.</p>'
        paths = '<br>'.join(esc(item['path']) for item in group)
        cards.append(f'<section class="card" id="skill-{j}"><div class="cardhead"><h2>{j}. {esc(path)}</h2><p class="note">Liczba kopii: {len(group)} · {len(grouped)} różnych nazw · {len(refs)} wystąpień odwołań w treści</p><p class="note">Ścieżki:<br>{paths}</p></div><div class="grid"><div class="refs">{content}</div><div class="source" aria-label="Treść skilla z numerami linii">{"".join(source)}</div></div></section>')
    files_html = '<ul>' + ''.join('<li><code>' + esc(f['path']) + '</code>' + (' <span class="badge badge-match">w skillach</span>' if posixpath.basename(f['path']) in distinct else '') + '<br><span class="note">Przy skillu: ' + esc(', '.join(f['skills'])) + '</span></li>' for f in aux_files) + '</ul>' if aux_files else ''
    aux_html = f'<section class="toolbar"><h2>Pliki pomocnicze w GitSkills: {aux_count}</h2><p>Dane dotyczą {covered} z {total} skilli na podstawie datasetu GitSkills.</p>{files_html}</section>'
    body = f'<p><a href="../index.html">← Lista repozytoriów</a> · <a href="../../../pilot-gitskills/przeglady/repo-{i:02}.html">Poprzedni widok treści</a></p><div class="eyebrow">GitSkills · przegląd kandydatów</div><h1>{esc(name)}</h1>'+aux_html+f'<div class="toolbar">Po lewej są znalezione nazwy i numery linii, po prawej treść skilla. Kliknij numer, aby przejść do linii.</div>'+''.join(cards)
    (pages / f'repo-{i:02}.html').write_text(page(name, body), encoding='utf-8')
body = '<div class="eyebrow">GitSkills · pierwsze 10 repozytoriów</div><h1>Odwołania do plików w skillach</h1><p class="muted">Wybierz repozytorium, aby porównać wykryte nazwy z treścią skilli i numerami linii.</p><div class="toolbar">Grupujemy po nazwie pliku, bez katalogu, osobno w każdym repozytorium. Listy w nawiasach są rozwijane: każdy element liczymy jako osobne wystąpienie. Szablony liczymy osobno. Powtórzenie oznacza taką samą nazwę w co najmniej dwóch ścieżkach skilli. Ta sama nazwa może oznaczać różne pliki; przykłady też mogą być fałszywymi trafieniami. Identyczne treści pod różnymi ścieżkami liczą się osobno.</div><div class="tablewrap"><table><thead><tr><th>Repozytorium</th><th>Skille</th><th>Nazwy</th><th>Szablony</th><th>Wystąpienia po rozwinięciu</th><th>Nazwy w ≥ 2 skillach</th><th>Szablony w ≥ 2 skillach</th></tr></thead><tbody>'+''.join(index)+'</tbody></table></div><p class="note">Źródło: pilot-gitskills/dane-dla-rema.json. Liczby odnoszą się do kandydatów, a nie potwierdzonych plików. <a href="../RAPORT.md">Opis analizy</a></p>'
body = '<div class="eyebrow">GitSkills · pierwsze 10 repozytoriów</div><h1>Odwołania do plików w skillach</h1><p class="muted">Wybierz repozytorium, aby porównać wykryte nazwy z treścią skilli i numerami linii.</p><div class="tablewrap"><table><thead><tr><th>Repozytorium</th><th>Liczba skilli</th><th>Liczba unikalnych skilli</th><th>Pliki pomocnicze GitSkills</th><th>Łącznie odwołań do plików pomocniczych</th><th>Plik pomocniczy w ≥ 2 skillach</th><th>Nazwy plików występujące w skillach</th><th>Łącznie odwołań do występujących nazw</th><th>Nazwa pliku w ≥ 2 skillach</th></tr></thead><tbody>'+''.join(index)+'</tbody></table></div><p class="note"><a href="../RAPORT.md">Opis analizy</a></p>'
body = body.replace('pierwsze 10 repozytoriów', '20 repozytoriów z próbki')
(out / 'index.html').write_text(page('Odwołania do plików', body), encoding='utf-8')
print('Utworzono indeks i', len(index), 'stron repozytoriów w', out)

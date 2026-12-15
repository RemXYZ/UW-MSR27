"""Generuje lokalny przegląd kandydatów z istniejącego eksportu i CSV."""
import argparse
import csv
import hashlib
import html
import json
import posixpath
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

parser = argparse.ArgumentParser(description="Generuje lokalny widok wynikow")
parser.add_argument("--dane", type=Path, required=True)
parser.add_argument("--wyniki", type=Path, required=True)
parser.add_argument("--wyjscie", type=Path, required=True, help="Nowy lub pusty katalog HTML")
args = parser.parse_args()
if args.wyjscie.exists() and (not args.wyjscie.is_dir() or any(args.wyjscie.iterdir())):
    parser.error("Katalog HTML musi byc nowy albo pusty")
results = args.wyniki
out = args.wyjscie
pages = out / 'przyklady'
data = json.loads(args.dane.read_text(encoding='utf-8'))
if not data.get('repositories') or any(r.get('eligibility') != 'zakwalifikowane' for r in data['repositories']):
    parser.error('Eksport musi zawierac wylacznie zakwalifikowane repozytoria')
metadata = json.loads((results / 'metadane-analizy.json').read_text(encoding='utf-8'))
if metadata['dane_sha256'] != hashlib.sha256(args.dane.read_bytes()).hexdigest():
    parser.error('Wyniki analizy pochodza z innego pliku danych')
sibling_path = results / 'pliki-pomocnicze.json'
if sibling_path.exists():
    sibling_data = json.loads(sibling_path.read_text(encoding='utf-8'))
    if sibling_data['revision'] != data['revision']:
        parser.error('Wersja danych plikow pomocniczych jest niezgodna')
    siblings = sibling_data['repos']
    if set(siblings) != {r['repository'] for r in data['repositories']}:
        parser.error('Lista repozytoriow plikow pomocniczych jest niezgodna')
else:
    siblings = {r['repository']: {'files': [], 'representatives': []} for r in data['repositories']}
pages.mkdir(parents=True, exist_ok=True)
with (results / 'odwolania.csv').open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
with (results / 'powtorzone_zapisy_kandydaci.csv').open(encoding='utf-8-sig', newline='') as f:
    repeated = list(csv.DictReader(f))
with (results / 'miary.csv').open(encoding='utf-8-sig', newline='') as f:
    metrics = {(r['repozytorium'], r['wariant']): r for r in csv.DictReader(f)}
with (results / 'ranking.csv').open(encoding='utf-8-sig', newline='') as f:
    rankings = list(csv.DictReader(f))
with (results / 'analiza-sciezek.csv').open(encoding='utf-8-sig', newline='') as f:
    path_refs = list(csv.DictReader(f))
with (results / 'podsumowanie-sciezek.csv').open(encoding='utf-8-sig', newline='') as f:
    path_summaries = {r['repozytorium']: r for r in csv.DictReader(f)}
with (results / 'miary-sciezek.csv').open(encoding='utf-8-sig', newline='') as f:
    path_metrics = {(r['repozytorium'], r['wariant']): r for r in csv.DictReader(f)}
with (results / 'wspolne-sciezki.csv').open(encoding='utf-8-sig', newline='') as f:
    path_rankings = list(csv.DictReader(f))
esc = html.escape
def pct(a, b):
    a, b = int(a), int(b)
    return f'{100*a/b:.1f}% ({a}/{b})' if b else '— (0/0)'
def metric_cells(m):
    return ''.join('<td>'+pct(m[a], m[b])+'</td>' for a,b in [('skille_wspolna_nazwa','skille'), ('nazwy_wspolne','nazwy'), ('pary_wspolna_nazwa','pary_skilli')])
def filename(raw):
    return posixpath.basename(raw.split('#')[0])
style = '''*{box-sizing:border-box}body{margin:0;background:#f4f6fb;color:#17243a;font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}main{max-width:1600px;margin:auto;padding:30px 32px 55px}h1{font-size:clamp(27px,3vw,38px);line-height:1.15;letter-spacing:-.03em}.eyebrow{font-size:12px;letter-spacing:.12em;text-transform:uppercase;font-weight:700;color:#4b46bd}.muted,.note{color:#607087}.note{font-size:13px}a{color:#4540a7}.tablewrap,.card,.toolbar{background:white;border:1px solid #dce4ee;border-radius:14px}.tablewrap{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:650px}th,td{text-align:left;vertical-align:top;padding:15px;border-bottom:1px solid #e6ebf2}thead th{background:#eeeffb}.toolbar{padding:14px 18px;margin:18px 0}.card{margin:18px 0;overflow:hidden}.cardhead{padding:14px 18px}.path,code{overflow-wrap:anywhere}.grid{display:grid;grid-template-columns:minmax(260px,1fr) minmax(0,1.4fr);border-top:1px solid #dce4ee}.refs{padding:14px 18px;max-height:65vh;overflow:auto}.refs ul{padding-left:20px}.refs li{margin:5px 0;overflow-wrap:anywhere}.source{height:65vh;overflow:auto;background:#fbfcfe;border-left:1px solid #dce4ee;padding:10px 0;font:13px/1.6 ui-monospace,Consolas,monospace}.line{display:flex;min-width:max-content;padding-right:24px}.line:target{background:#fff0bc;outline:2px solid #e1b54a}.hit{background:#f1f0ff}.num{flex:0 0 52px;text-align:right;padding-right:16px;color:#8796a8;text-decoration:none}.code{white-space:pre}.badge{background:#eeeffb;color:#4540a7;border-radius:5px;padding:1px 5px;font-size:12px}.empty{color:#8894a5}@media(max-width:850px){main{padding:22px 14px}.grid{grid-template-columns:1fr}.refs{max-height:40vh}.source{height:50vh;border-left:0;border-top:1px solid #dce4ee}}'''
style += '.line:target,.hit{background:transparent;outline:0}.hit .num{color:#4540a7;font-weight:700;background:#eeeffb}.line:target .num{background:#ffe5a0;color:#503b00}mark{background:#fff0bc;color:inherit;border-radius:2px}'
style += '.overview{display:grid;grid-template-columns:1fr 1fr;gap:18px;align-items:start}.overview .toolbar{margin:0;max-height:420px;overflow:auto}@media(max-width:850px){.overview{grid-template-columns:1fr}}'
style += '.badge-match{background:#d9f3e7;color:#176447}'
def page(title, body):
    return '<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+esc(title)+'</title><style>'+style+'</style></head><body><main>'+body+'</main></body></html>'

index = []
for i, repo in enumerate(data['repositories'], 1):
    name = repo['repository']
    aux = siblings[name]
    aux_files = aux['files']
    covered = len(aux['representatives'])
    total = len(repo['occurrences'])
    aux_count = str(len(aux_files)) if covered else 'brak danych'
    rr = [r for r in rows if r['repozytorium'] == name]
    path_summary = path_summaries[name]
    repo_path_refs = [r for r in path_refs if r['repozytorium'] == name]
    by_name = defaultdict(list)
    for r in rr:
        by_name[r['nazwa']].append(r)
    reps = {key for key, refs in by_name.items() if len({r['skill'] for r in refs}) >= 2}
    skill_hashes = {occ['path']: occ['file_sha'] for occ in repo['occurrences']}
    reps_distinct = {key for key, refs in by_name.items() if len({skill_hashes[r['skill']] for r in refs}) >= 2}
    distinct = set(by_name)
    aux_names = {posixpath.basename(f['path']) for f in aux_files}
    matching = sum(1 for r in rr if r['nazwa'] in aux_names and r['typ'] != 'szablon')
    matching_shared = len(aux_names & reps)
    unique_skills = len({o['file_sha'] for o in repo['occurrences']})
    matching_display = str(matching) if covered else 'brak danych'
    shared_display = str(matching_shared) if covered else 'brak danych'
    for row_number, (variant, label) in enumerate([('wystapienia', 'Wszystkie wystąpienia'), ('unikalne_tresci', 'Zredukowane kopie')]):
        m = metrics[(name, variant)]
        repo_cell = f'<th scope="rowgroup" rowspan="2">{esc(name)}</th>' if row_number == 0 else ''
        link_cell = f'<td rowspan="2"><a href="przyklady/repo-{i:02}.html">Otwórz analizę</a></td>' if row_number == 0 else ''
        aux_cell = f'<td rowspan="2">{aux_count} ({covered}/{total})</td>' if row_number == 0 else ''
        no_path_cell = f'<td rowspan="2">{path_summary["bez_sciezki_rozne_nazwy"]} nazw<br><span class="note">{path_summary["bez_sciezki"]} odwołań</span></td>' if row_number == 0 else ''
        path_metric = path_metrics[(name, variant)]
        index.append(f'<tr>{repo_cell}<td>{label}</td>{link_cell}<td>{m["skille"]}</td>'+metric_cells(m)+no_path_cell+f'<td>{path_metric["wspolne_sciezki"]}</td>'+aux_cell+'</tr>')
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
            badge = ' <span class="badge">w innych skillach</span>' if raw in reps_distinct else ''
            if raw in aux_names:
                badge += ' <span class="badge badge-match">w plikach pomocniczych</span>'
            same = [r for r in refs if r['nazwa'] == raw]
            if any(r['rodzaj_kontekstu'] == 'import_w_przykladzie' for r in same):
                badge += ' <span class="badge">także import w przykładzie</span>'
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
    rank_rows = [r for r in rankings if r['repozytorium'] == name]
    rank_html = ''
    for variant, label in [('wystapienia', 'Wszystkie wystąpienia'), ('unikalne_tresci', 'Zredukowane kopie')]:
        rranks = [r for r in rank_rows if r['wariant'] == variant]
        rank_html += '<h3>'+label+'</h3>' + ('<ol>'+''.join('<li><code>'+esc(r['nazwa'])+'</code> — '+r['liczba_skilli']+' skilli</li>' for r in rranks)+'</ol>' if rranks else '<p>Brak wspólnych nazw.</p>')
    rank_panel = '<section class="toolbar"><h2>Najczęstsze wspólne nazwy</h2><p class="note">Liczba różnych skilli, w których wykryto nazwę. Nazwa nie potwierdza wspólnego pliku; szablony są uwzględnione.</p>'+rank_html+'</section>'
    path_body = ''
    for variant, label in [('wystapienia', 'Wszystkie wystąpienia'), ('unikalne_tresci', 'Zredukowane kopie')]:
        pm = path_metrics[(name, variant)]
        ranks = [r for r in path_rankings if r['repozytorium'] == name and r['wariant'] == variant]
        path_list = '<ul>'+''.join('<li><code>'+esc(r['sciezka'])+'</code> — '+r['liczba_skilli']+' skilli<br><span class="note">Ścieżki skilli: '+esc(r['skille'])+'</span></li>' for r in ranks)+'</ul>' if ranks else '<p>Brak wspólnych wyliczonych ścieżek.</p>'
        path_body += f'<h3>{label}</h3><p>Skille z wyliczoną ścieżką: {pm["skille_z_wyliczona_sciezka"]}. Różne wyliczone ścieżki: {pm["wyliczone_sciezki"]}. Wspólne ścieżki: {pm["wspolne_sciezki"]}.</p><p>Skille ze wspólną ścieżką: {pct(pm["skille_wspolna_sciezka"], pm["skille_z_wyliczona_sciezka"])} · Wspólne wyliczone ścieżki: {pct(pm["wspolne_sciezki"], pm["wyliczone_sciezki"])} · Pary skilli ze wspólną ścieżką: {pct(pm["pary_wspolna_sciezka"], pm["pary_skilli_z_wyliczona_sciezka"])}</p>'+path_list
    no_path_names = sorted({r['nazwa'] for r in repo_path_refs if r['kategoria_sciezki'] == 'bez_sciezki'}, key=str.casefold)
    ambiguous_paths = sorted({r['zapis'] for r in repo_path_refs if r['kategoria_sciezki'] == 'sciezka_nierozstrzygnieta'}, key=str.casefold)
    example_imports = [r for r in repo_path_refs if r['rodzaj_kontekstu'] == 'import_w_przykladzie']
    def details(label, items):
        return '<details><summary>'+label+' ('+str(len(items))+')</summary><ul>'+''.join('<li><code>'+esc(item)+'</code></li>' for item in items)+'</ul></details>'
    import_items = [r['zapis'] + ' — ' + r['skill'] + ':' + r['linia'] for r in example_imports]
    path_panel = f'<section class="toolbar"><h2>Analiza ścieżek</h2><p>Wśród {path_summary["odwolania"]} wykrytych odwołań: {path_summary["bez_sciezki"]} podaje samą nazwę ({path_summary["bez_sciezki_rozne_nazwy"]} różnych nazw), {path_summary["wzgledna_wyliczona"]} ma wyliczoną ścieżkę względną, a {path_summary["sciezka_nierozstrzygnieta"]} zawiera ścieżkę nierozstrzygniętą. Osobno oznaczono {path_summary["import_w_przykladzie"]} importów w przykładach kodu; nakładają się one na te kategorie.</p><p class="note">Importy w przykładach nie są rozstrzygane względem skilla ani wliczane do miar ścieżek; liczby wspólnych nazw nadal je obejmują. Wykrywanie importów jest heurystyczne. Pozostałe jawne ścieżki ./ lub ../ wyliczamy względem katalogu skilla, bez sprawdzania istnienia pliku i rzeczywistej podstawy ścieżki. Identyczne treści w różnych katalogach mogą dać różne ścieżki. Procenty dotyczą tylko skilli z co najmniej jedną wyliczoną ścieżką.</p>'+details('Importy w przykładach (wystąpienia)', import_items)+details('Nazwy bez ścieżki', no_path_names)+details('Nierozstrzygnięte zapisy ze ścieżką', ambiguous_paths)+path_body+'</section>'
    body = f'<p><a href="../index.html">← Lista repozytoriów</a></p><div class="eyebrow">GitSkills · przegląd wyników</div><h1>{esc(name)}</h1><div class="overview">'+rank_panel+aux_html+'</div>'+path_panel+f'<div class="toolbar">Po lewej są znalezione nazwy i numery linii, po prawej treść skilla. Kliknij numer, aby przejść do linii. Etykieta „w innych skillach” oznacza, że nazwa występuje w co najmniej dwóch skillach o różnej treści; identyczne kopie liczą się jako jeden skill.</div>'+''.join(cards)
    (pages / f'repo-{i:02}.html').write_text(page(name, body), encoding='utf-8')
body = '''<div class="eyebrow">GitSkills · zakwalifikowane repozytoria</div>
<h1>Odwołania do plików w skillach</h1>
<p class="muted">Otwórz analizę repozytorium, aby przejrzeć ranking nazw, pliki pomocnicze i treści skilli.</p>
<div class="toolbar"><h2>Jak czytać tabelę?</h2>
<p>Każde repozytorium ma dwa wiersze. W wariancie <strong>Wszystkie wystąpienia</strong> każdy skill pod osobną ścieżką liczymy osobno. W wariancie <strong>Zredukowane kopie</strong> identyczne treści skilli w tym samym repozytorium liczymy tylko raz.</p>
<p><strong>Miara A.</strong> Jaki odsetek skilli wymienia przynajmniej jedną nazwę występującą także w innym skillu?</p>
<p><strong>Miara B.</strong> Jaki odsetek różnych wykrytych nazw występuje w co najmniej dwóch skillach?</p>
<p><strong>Miara C.</strong> Jaki odsetek wszystkich możliwych par skilli ma przynajmniej jedną wspólną nazwę?</p>
<p>Każdą nazwę liczymy najwyżej raz na skill. Uwzględniamy także szablony. Wspólna nazwa wskazuje kandydata na wspólny plik, ale nie potwierdza, że chodzi o ten sam plik.</p>
<p>Przy każdej metryce podajemy procent oraz liczbę przypadków w liczniku i mianowniku. Kolumna „Bez ścieżki” pokazuje liczbę różnych nazw i odwołań, w których podano samą nazwę, dla wszystkich wystąpień skilli. „Wspólne ścieżki” to liczba wyliczonych ścieżek występujących w co najmniej dwóch skillach danego wariantu; szczegóły i ograniczenia są w analizie repozytorium.</p></div>
<div class="tablewrap"><table><thead><tr><th scope="col">Repozytorium</th><th scope="col">Wariant</th><th scope="col">Analiza</th><th scope="col">Liczba skilli</th><th scope="col">Miara A</th><th scope="col">Miara B</th><th scope="col">Miara C</th><th scope="col">Bez ścieżki</th><th scope="col">Wspólne ścieżki</th><th scope="col">Pliki pomocnicze (pokrycie skilli)</th></tr></thead><tbody>'''+''.join(index)+'''</tbody></table></div>
<p class="note">Liczba plików pomocniczych i pokrycie danych artifact_siblings odnoszą się do wszystkich wystąpień skilli w repozytorium. Brak danych nie jest zerem.</p>'''
(out / 'index.html').write_text(page('Odwołania do plików', body), encoding='utf-8')
print('Utworzono indeks i', len(data['repositories']), 'stron repozytoriów w', out)

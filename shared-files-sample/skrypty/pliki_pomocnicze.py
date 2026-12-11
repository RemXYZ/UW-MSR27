"""Wyodrębnia lokalne wpisy artifact_siblings dla 20 repozytoriów z GitSkills."""
import json
import posixpath
from collections import defaultdict
from pathlib import Path
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.ipc as ipc

base = Path(__file__).resolve().parent.parent
source = json.loads((base.parent / 'pilot-gitskills/eksport/dane-skilli.json').read_text(encoding='utf-8'))
repos = source['repositories'][:20]
names = [r['repository'] for r in repos]
cache = base.parent.parent / 'gitskills-cache/mvaccargiu___gitskills'
revision = source['revision']
selected = pa.array(names)
result = {name: {'files': {}, 'representatives': [], 'non_representatives': [], 'other_entries': []} for name in names}
def batches(config, expected):
    paths = sorted((cache / config / '0.0.0' / revision).glob('*.arrow'))
    if len(paths) != expected:
        raise SystemExit(f'{config}: oczekiwano {expected} plików, znaleziono {len(paths)}')
    for path in paths:
        with pa.memory_map(str(path), 'r') as f:
            for batch in ipc.open_stream(f):
                col = batch.column(batch.schema.get_field_index('repo_full_name'))
                yield batch.filter(pc.is_in(col, value_set=selected))

for batch in batches('artifacts', 31):
    for r in batch.select(['repo_full_name', 'path', 'dedup_primary', 'sibling_count']).to_pylist():
        key = 'representatives' if r['dedup_primary'] == 1 else 'non_representatives'
        result[r['repo_full_name']][key].append({'path': r['path'], 'sibling_count': r['sibling_count']})

for batch in batches('artifact_siblings', 45):
    for r in batch.select(['repo_full_name', 'artifact_path', 'entry_name', 'entry_type', 'skipped_reason']).to_pylist():
        target = result[r['repo_full_name']]
        if r['entry_type'] != 'file' or not r['entry_name']:
            target['other_entries'].append(r)
            continue
        if posixpath.basename(r['entry_name']).lower().split('.')[0] == 'license':
            continue
        path = posixpath.normpath(posixpath.join(posixpath.dirname(r['artifact_path']), r['entry_name']))
        if path == r['artifact_path']:
            continue
        target['files'].setdefault(path, []).append(r['artifact_path'])

for repo in repos:
    item = result[repo['repository']]
    item['files'] = [{'path': path, 'skills': sorted(set(skills))} for path, skills in sorted(item['files'].items())]
    item['representatives'].sort(key=lambda x: x['path'])
    item['non_representatives'].sort(key=lambda x: x['path'])
    assert len(item['representatives']) + len(item['non_representatives']) == len(repo['occurrences'])
(base / 'wyniki' / 'pliki-pomocnicze.json').write_text(json.dumps({'revision': revision, 'repos': result}, ensure_ascii=False, indent=2), encoding='utf-8')
for name, item in result.items():
    print(name, len(item['files']), 'representatives', len(item['representatives']), 'nonrepresentatives', len(item['non_representatives']), 'other', len(item['other_entries']))

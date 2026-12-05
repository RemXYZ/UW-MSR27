# Pilotaż GitSkills — dane i przegląd

**Seed i materiały do odtworzenia badania:** `WAZNE-LOSOWANIE-I-FIGSHARE.md`.

Stan: wyodrębniono dane 20 wylosowanych kandydatów z pełnej tabeli GitSkills.
Repozytoria nie zostały jeszcze ocenione według kryteriów kwalifikacji Stencla.

- `index.html` — lista repozytoriów z odnośnikami do przeglądów w folderze `przeglady/`.
- `lista_repozytoriow.csv` — liczby wystąpień i różnych treści na repozytorium.
- `paczka-dla-rema.zip` — dane i instrukcja integracji ze SkillOps.
- `dane-dla-rema.json` — format wymiany, nie gotowy manifest SkillOps.
- `przygotuj_probke.py` — odtworzenie eksportu z tabeli artifacts w cache.
- `generuj_przeglady.py` — odtworzenie stron przeglądu z zapisanego JSON.

Eksport obejmuje 488 wystąpień i 382 różne hashe łącznie we wszystkich
repozytoriach. Wszystkie treści są dostępne i zgodne z Git blob SHA.
Ta sama treść może występować w różnych repozytoriach; porównywać należy
skille w tym samym repozytorium. Liczby obejmują cały zakres tabeli artifacts,
również pliki o nazwach innych niż dokładnie SKILL.md. Nie pobrano plików
pomocniczych.

`index.html` prezentuje listę, `wylosowane.csv` jest tabelą, a `losowanie.json`
zapisuje źródło, hash listy, seed, algorytm i liczebności warstw. Skrypt
`losowanie.py` odtwarza losowanie z `UW-MSR27/gitskills-repos/results/skills_per_repository.csv`.

Ważne: liczebności są oparte na liczbie ścieżek artefaktów w GitSkills,
nie na liczbie różnych treści. Repozytoria nie zostały jeszcze ocenione według
kryteriów kwalifikacji. Jest to losowanie kandydatów, nie weryfikowana próba
ostateczna. Jeżeli kwalifikacja wyeliminuje repozytorium, kandydatów zapasowych
należy brać w dalszej kolejności tego samego deterministycznego rankingu,
zapisując wszystkie decyzje.

SkillOps ma na sztywno trzy biblioteki i wymaga dostosowania do nowych
repozytoriów oraz importu danych ze snapshotu GitSkills.

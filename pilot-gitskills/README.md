# Pilotaż GitSkills — dane i przegląd

**Seed i materiały do odtworzenia badania:** `WAZNE-LOSOWANIE-I-FIGSHARE.md`.

Wstępne decyzje o kwalifikacji 20 kandydatów oraz przypadki do uzgodnienia opisano w `KWALIFIKACJA.md`; komplet uzasadnień znajduje się w `dane/kwalifikacja.csv`.

Stan: wyodrębniono dane 20 wylosowanych kandydatów z pełnej tabeli GitSkills.

- `index.html` — lista repozytoriów z odnośnikami do przeglądów w folderze `przeglady/`.
- `dane/` — lista repozytoriów, komentarze i informacje o losowaniu.
- `eksport/` — dane skilli i ich opis.
- `skrypty/` — kod losowania, przygotowania danych i tworzenia przeglądów.

Eksport obejmuje 488 wystąpień i 382 różne hashe łącznie we wszystkich
repozytoriach. Wszystkie treści są dostępne i zgodne z Git blob SHA.
Ta sama treść może występować w różnych repozytoriach; porównywać należy
skille w tym samym repozytorium. Liczby obejmują cały zakres tabeli artifacts,
również pliki o nazwach innych niż dokładnie SKILL.md. Nie pobrano plików
pomocniczych.

Ważne: liczebności są oparte na liczbie ścieżek artefaktów w GitSkills,
nie na liczbie różnych treści.

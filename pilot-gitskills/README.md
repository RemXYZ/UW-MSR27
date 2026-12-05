# Pilotaż GitSkills — dane i przegląd

**Seed i materiały do odtworzenia badania:** `WAZNE-LOSOWANIE-I-FIGSHARE.md`.

Stan: wyodrębniono dane 20 wylosowanych kandydatów z pełnej tabeli GitSkills.

- `index.html` — lista repozytoriów z odnośnikami do przeglądów w folderze `przeglady/`.
- `lista_repozytoriow.csv` — liczby wystąpień i różnych treści na repozytorium.
- `dla-rema/` — dane dla Rema i ich opis.
- `skrypty/` — kod losowania, przygotowania danych i tworzenia przeglądów.

Eksport obejmuje 488 wystąpień i 382 różne hashe łącznie we wszystkich
repozytoriach. Wszystkie treści są dostępne i zgodne z Git blob SHA.
Ta sama treść może występować w różnych repozytoriach; porównywać należy
skille w tym samym repozytorium. Liczby obejmują cały zakres tabeli artifacts,
również pliki o nazwach innych niż dokładnie SKILL.md. Nie pobrano plików
pomocniczych.

Ważne: liczebności są oparte na liczbie ścieżek artefaktów w GitSkills,
nie na liczbie różnych treści.

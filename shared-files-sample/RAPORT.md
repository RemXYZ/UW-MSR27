# Odwołania do plików: pilotaż 20 repozytoriów

Analiza obejmuje 20 repozytoriów z `pilot-gitskills/lista_repozytoriow.csv`, oraz plików pomocniczych tych repozytorów z datasetu GitSkills. Jednostką jest repozytorium i ścieżka; identyczne skille pod różnymi ścieżkami liczą się osobno.

W pierwszym etapie w treściach skilli zostały znalezione odwołania do plików. Wyszukiwanie odbywało się po ustalonej liście rozszerzeń (np. .json, .cpp) i kilku popularnych nazwach plików (np. README). Nazwy zostawały następnie przycięte w celu zostawienia jedynie nazwy pliku, ścieżka i inne symbole wynikające z redakcji tekstu usuwane. Występowały również zapisy listowe, np. `{decode,trace_parser,trace_analysis,flamegraph,format,panel_layout}.js`. Te mające więcej niż 2 elementy rozbiłam. Pojedynczy element w nawiasach w nazwie, np. `{entity}.service.ts`, jest traktowany jako szablon.

Pliki pomocnicze wyodrębniono dodatkowo z pełnej tabeli `artifact_siblings` GitSkills. W widoku HTML podano liczbę i listę odrębnych ścieżek plików przy reprezentatywnych skillach oraz liczbę skilli objętych tymi danymi. Są to dane o plikach zaobserwowanych przez GitSkills, a nie pełny spis repozytorium.

Co znajduje się w artifact_siblings:

```text
repo/
├── src/
│   └── main.py                  ← poza zakresem artifact_siblings
└── skills/
    └── analyze/
        ├── SKILL.md
        ├── references/
        │   └── guide.md         ← może być w artifact_siblings
        └── scripts/
            └── check.py         ← może być w artifact_siblings
```

Skill może odwoływać się do `src/main.py`, którego nie ma w tabeli `artifact_siblings`, chociaż plik znajduje się w repozytorium. Tabela obejmuje pliki przy reprezentatywnych skillach i w podfolderach ich katalogów, z ograniczeniami zbierania, a nie pełne drzewa repozytoriów. Aby zweryfikować pełną listę plików, trzeba sprawdzić same repozytoria.

W tabeli liczba unikalnych skilli oznacza liczbę różnych hashy treści. Dopasowanie odwołania do pliku pomocniczego opiera się wyłącznie na identycznej nazwie pliku w tym samym repozytorium, bez porównania ścieżek; dopasowanie nie potwierdza, że chodzi o ten sam plik. Liczba odwołań zlicza wystąpienia kandydatów po rozwinięciu list, także wielokrotne w jednym skillu. Kolumna „plik pomocniczy w ≥ 2 skillach” liczy różne nazwy plików pomocniczych, które występują w co najmniej dwóch ścieżkach skilli. Liczba plików pomocniczych liczy ścieżki, więc kilka plików o tej samej nazwie może dać jeden dopasowany wynik. Występujące nazwy obejmują również szablony. Przy braku reprezentatywnych skilli wynik dopasowania jest oznaczony jako brak danych.

## Wstępne wyniki

W 20 repozytoriach przeanalizowano 488 wystąpień skilli, odpowiadających 382 różnym treściom w obrębie repozytoriów. Skrypt wykrył 3806 wystąpień kandydatów na nazwy plików, w tym 35 wystąpień szablonów.

W 19 repozytoriach wystąpiła co najmniej jedna nazwa wykryta w dwóch lub więcej skillach. Łącznie takich par repozytorium–nazwa było 361. Wynik obejmuje szablony i identyczne kopie skilli pod różnymi ścieżkami; powtórzenie nazwy nie dowodzi odwołania do tego samego pliku.

W tabeli `artifact_siblings` znaleziono 525 różnych ścieżek plików pomocniczych dla tych repozytoriów; dla dwóch repozytoriów żaden skill nie był reprezentantem, więc oznaczono brak danych. Są to wyniki automatyczne do wstępnej oceny, wymagające dalszej weryfikacji.

## Pliki do wstępnego przeglądu

- `html/index.html` i folder `html/przyklady/` — strona z zestawieniem repozytoriów i widokami skilli.
- `analiza.py` — wykrywanie nazw i przygotowanie wyników analizy.
- `pliki_pomocnicze.py` — wyodrębnienie plików pomocniczych z lokalnego cache GitSkills.
- `generuj_html.py` — generowanie stron na podstawie przygotowanych danych.

Do obejrzenia gotowej strony wystarczy folder `html` oraz ten opis. Uruchomienie skryptów wymaga dodatkowo danych wejściowych i lokalnego cache opisanych w `README.md`; odnośniki do wcześniejszych widoków skilli na stronie wymagają również folderu `pilot-gitskills/przeglady/`.

# Benchmark klasyfikacji wzmianek w 2500 repozytoriach

## Czas, koszt i jakość

Pierwszy kompletny wynik klasyfikatora regułowego objął 412 800 wierszy i powstał w **4 min 25 s**. Filtrowanie trwało 185,30 s, a pierwsza klasyfikacja 78,67 s. Cztery przebiegi porównawcze łącznie z przygotowaniem, kontrolą plików i próbkowaniem zajęły 14 min 59 s. Późniejsze obliczenie wariantu po scaleniu identycznych treści zajęło kolejne 44,14 s. Opłaty API wyniosły **0 USD** przy zerowej liczbie wywołań. Luna nie brała udziału w tym pomiarze.

| Wariant klasyfikacji | Czas ścienny w dwóch próbach | Czas CPU w dwóch próbach |
|---|---:|---:|
| Cache 16 384 wpisów | 78,67 s i 150,48 s | 76,41 s i 138,70 s |
| Bez cache | 265,89 s i 193,67 s | 167,36 s i 170,17 s |

W obu próbach cache pominął 126 960 obliczeń z 412 800 (30,8%). Wszystkie cztery przebiegi dały identyczne pliki wynikowe. Część kontroli plików odbyła się równolegle, a obserwowany czas ścienny różnił się między próbami, dlatego pokazano oba pomiary. Osobny test filtrowania strumieniowego obniżył czas przygotowania z 185,30 s do 45,81 s. Wejścia zostały porównane bajt w bajt. Filtr nadaje się do kolejnego przebiegu tych samych eksportów, a gotową próbę można od razu wykorzystać ponownie. DuckDB wystarczył do przypisania hashy. Import całości do bazy serwerowej nie był potrzebny.

W ślepej próbie 80 wierszy dwa przypadki pozostały nierozstrzygnięte. Precyzja klasy `plik` wyniosła **95,2%** (59/62, 95% przedział Wilsona 86,7–98,3%), a czułość **85,5%** (59/69). Na tych samych pierwotnych etykietach klasyfikowanie każdego trafienia z `odwolania.csv` jako pliku miało 89,6% precyzji i 100% czułości. Czułość dotyczy wyłącznie wzmianek już obecnych w dwóch eksportach i nie mierzy tego, co tekstowy ekstraktor pominął.

Kontrola po odsłonięciu przewidywań skorygowała siedem etykiet: pięć etykiet linków, jeden jawny szablon i jedną obciętą nazwę. Precyzja pozostała 95,2%, a czułość w tym wtórnym przeliczeniu wyniosła 95,2% (59/62). Wniosek o czułości wymaga drugiej niezależnie ocenionej próby. Konkretny błąd klasyfikatora to zaliczanie ustalonego celu z prefiksem zmiennej środowiskowej do wzorców, np. `$PLUGIN_ROOT/scripts/repo-scan.py`. Drugie miejsce do poprawy to zachowanie okna wokół rzeczywistej pozycji wzmianki. W obecnym eksporcie pierwsze 500 znaków linii czasami nie zawiera wykrytego zapisu.

Po przebiegu sprawdzono 2500 repozytoriów, 412 800 rekordów, sumy SHA-256 obu CSV, zgodność liczności grup i zgodność z enumeracją par skilli dla 25 repozytoriów w obu wariantach.

[Surowe czasy i liczniki](przebieg-01/benchmark.json) · [Test szybszej filtracji](przebieg-01/szybka-filtracja.json) · [Ocena ślepa](przebieg-01/ocena-jakosci.json) · [Ocena po kontroli](przebieg-01/ocena-jakosci-po-kontroli.json)

## Wynik badawczy

| Miara sumowana w obrębie próbki | Wszystkie wystąpienia skilli | Po scaleniu identycznych treści |
|---|---:|---:|
| Skille | 58 637 | 53 715 |
| Skille z przynajmniej jedną wspólną nazwą | 25 163 (42,9%) | 21 232 (39,5%) |
| Pary repozytorium–nazwa | 107 426 | 107 426 |
| Pary repozytorium–wspólna nazwa | 24 650 (22,9%) | 17 783 (16,6%) |
| Pary skilli w repozytorium | 114 633 370 | 113 345 897 |
| Pary skilli z przynajmniej jedną wspólną nazwą | 1 159 368 (1,01%) | 1 032 601 (0,91%) |
| Pary repozytorium–wspólna wyliczona ścieżka | 854 | 840 |

Przed ponowną klasyfikacją z archiwalnych miar tej samej kohorty wynikało 26 572 wspólnych nazw na poziomie wystąpień i 19 233 po scaleniu. Odpowiednie stare liczby dla ścieżek wynosiły 891 i 837. Stare i nowe reguły wyznaczania ścieżek różnią się, więc te liczby opisują zmianę grupowania, a ocena jakości wynika z audytu.

Dla 1296 repozytoriów dostępny był co najmniej jeden wpis pliku pomocniczego. W 3999 parach repozytorium–wspólna nazwa znaleziono tę samą nazwę w eksporcie plików pomocniczych. Wśród 854 wyliczonych wspólnych ścieżek 394 wystąpiły dokładnie w indeksie skilli lub plików pomocniczych. Dla 326 nie znaleziono dopasowania w częściowym indeksie, a dla 134 repozytorium nie miało wpisów o plikach pomocniczych. Audyt 20 losowych grup potwierdził zgodność odczytanej ścieżki w dwóch sprawdzonych wzmiankach we wszystkich 20 grupach (95% przedział Wilsona 83,9–100%).

[Miary dla każdego repozytorium](przebieg-01/miary-badawcze.csv) · [Miary po scaleniu](przebieg-01/miary-po-scaleniu.csv) · [Pokrycie ścieżek](przebieg-01/pokrycie-wspolnych-sciezek.csv)

## Metoda

Próba pochodzi z 50 000 kandydatów GitSkills oczekujących na kwalifikację. Dobór zachowuje proporcje sześciu warstw według liczby ścieżek artefaktów w istniejącej próbie 50k. W obrębie warstwy repozytoria są porządkowane według SHA-256 ziarna i pełnej nazwy repozytorium. Dopasowanie nazw repozytoriów zachowuje wielkość liter. Analiza korzysta z dwóch gotowych eksportów z treści skilli. Przebieg nie wymaga pobierania `SKILL.md`.

Zachowano wszystkie wystąpienia. Klucz cache obejmuje zapis, nazwę, kontekst, pozycję, typ i właściwości odtworzone z wierszy CSV. Rozwiązanie ścieżki pozostaje zależne od konkretnego skilla. Cztery przebiegi korzystają z identycznego odfiltrowanego wejścia i tego samego klasyfikatora. Cache jest czyszczony przed każdą próbą. Kohorta jest filtrowana raz, a liczniki i SHA-256 obu plików wyjściowych muszą zgadzać się między próbami.

Osiemdziesiąt wierszy wylosowano prostą próbą z całego połączonego wejścia. Asystent dokonał pojedynczej oceny na zapisie i kontekście przed odczytem przewidywań. Etykieta `plik` oznacza wzmiankę o pojedynczym pliku, również w przykładzie. Etykiety linków z osobno zapisanym celem, wielowariantowe szablony, technologie oraz obcięte fragmenty wyrażeń są zaliczane do `inne`. Pozycje nierozstrzygnięte wyłączono z podstawowych oszacowań i uwzględniono w granicach precyzji. Przedział Wilsona dotyczy wierszy z rozstrzygniętą oceną w badanej kohorcie. Ocena jest wstępna, a próba nie wystarcza do osobnej oceny każdej klasy ani do wnioskowania o całej populacji GitSkills. Przykładowe ścieżki plików w fixture’ach są wzmiankami nawet bez potwierdzonego pliku w repozytorium.

Eksport plików pomocniczych oraz lista skilli służą do wykazania, dla których wspólnych celów mamy potwierdzenie ścieżki w metadanych GitSkills. `artifact_siblings` ma częściowe pokrycie. Brak dopasowania pozostawia istnienie celu nierozstrzygnięte. Osobna próba ocenia, czy tekst dwóch skilli uzasadnia wskazanie tego samego celu.

Miary badawcze liczą trzy odsetki w każdym repozytorium: skilli z co najmniej jedną wspólną nazwą, wspólnych różnych nazw oraz par skilli ze wspólną nazwą. Pokrycie nazw plików pomocniczych porównano po nazwie bazowej w tym samym repozytorium i pozostawiono puste pola przy braku danych. Dane z tej samej rewizji GitSkills pozwoliły drugi raz policzyć miary po scaleniu identycznych treści według Git blob SHA w obrębie repozytorium. Do obliczeń użyto zapytania DuckDB do trzech kolumn lokalnego Parquet. Lista repozytorium–ścieżka musiała dokładnie zgadzać się z inwentarzem z archiwum. Liczniki dotyczą wskazań z tekstu i obejmują także przykładowe odwołania oraz spisy plików.

## Odtworzenie

Z katalogu głównego `UW-MSR27`, w PowerShellu, podstaw świeży katalog wyników oraz ścieżkę do lokalnego cache GitSkills. Krok scalania wymaga pakietu Python `duckdb`. W `przebieg-01` są miary, dobór próby i wyniki audytu. Pełne CSV z kontekstami oraz indeks hashy powstają podczas odtwarzania.

```powershell
$bench = 'shared-files-big-sample/benchmark-2500'
$run = "$bench/przebieg-02"
$cacheGitSkills = 'D:/projekty/gitSkills_prod'
python -B "$bench/benchmark.py" $run
python -B "$bench/audit.py" $run "$bench/etykiety-slepe.csv"
python -B "$bench/audit.py" $run "$bench/etykiety-slepe.csv" "$bench/etykiety-korekty.csv"
python -B "$bench/target_evidence.py" $run
python -B "$bench/research_metrics.py" $run "$bench/etykiety-wspolnych-sciezek.csv"
python -B "$bench/content_dedup.py" $run $cacheGitSkills
python -B "$bench/fast_filter.py" $run
```

Koszt oznacza bezpośrednio naliczone użycie API. Czas CPU i czas ścienny są mierzone osobno. Zużycie energii, stawka pracy i koszt infrastruktury nie były mierzone.

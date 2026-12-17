# Analiza większej próby repozytoriów GitSkills

Populacja losowania obejmuje **160 773 repozytoria z co najmniej dwiema ścieżkami artefaktów** w danych GitSkills. Wylosowane 50 000 repozytoriów stanowi **31,10%** tej populacji. Ścieżki artefaktów są podstawą podziału na warstwy; nie oznacza to jeszcze, że repozytoria spełniają kryteria kwalifikacji do badania.

| Liczba ścieżek artefaktów | Repozytoria w populacji | Udział w populacji | Wylosowane repozytoria | Udział w próbie 50 tys. | Wylosowany udział warstwy |
|---|---:|---:|---:|---:|---:|
| 2–5 | 86 086 | 53,55% | 26 000 | 52,00% | 30,20% |
| 6–15 | 46 491 | 28,92% | 14 500 | 29,00% | 31,19% |
| 16–50 | 20 866 | 12,98% | 6 500 | 13,00% | 31,15% |
| 51–100 | 3 954 | 2,46% | 1 600 | 3,20% | 40,47% |
| 101–500 | 2 719 | 1,69% | 1 300 | 2,60% | 47,81% |
| 501+ | 657 | 0,41% | 100 | 0,20% | 15,22% |
| **Razem** | **160 773** | **100%** | **50 000** | **100%** | **31,10%** |

Udziały zaokrąglono do dwóch miejsc po przecinku. Szczegóły losowania znajdują się w `dane/losowanie.json`.

## Wylosowani kandydaci

W `dane/wylosowane.csv` zapisano 50 000 kandydatów w sześciu warstwach: 2–5 (26 000), 6–15 (14 500), 16–50 (6 500), 51–100 (1 600), 101–500 (1 300) i 501+ (100) ścieżek artefaktów. Jest to losowanie kandydatów; dla żadnego nie przeprowadzono w tym kroku kwalifikacji. Populacja obejmuje także kandydatów z pilotażu, z których pięciu znalazło się w wylosowanej próbie.

Metoda, seed, wielkości populacji, prawdopodobieństwa, wersja GitSkills i hashe plików są w `dane/losowanie.json`. Aby odtworzyć listę w innym, nowym lub pustym katalogu, uruchom:

```powershell
..\.venv-gitskills\Scripts\python.exe .\shared-files-big-sample\losowanie_repozytoriow.py --wyjscie .\shared-files-big-sample\odtworzenie --seed 155bf1778c79fedde3af4a2ce93fa5e2
```

## Przebieg na niezakwalifikowanych kandydatach

Skrypt `analiza_kandydatow.py` przeprowadza analizę repozytoriów, przetwarza dane partiami, zapisuje pliki CSV i metadane bez generowania HTML. `pliki_pomocnicze_kandydatow.py` osobno zapisuje ścieżki plików pomocniczych oraz pokrycie danych dla tej samej listy.

Wykonany przebieg znajduje się w `wyniki-50k/`: obejmuje 50 000 repozytoriów, 956 835 skilli i 8 573 489 wykrytych odwołań do plików. `miary.csv` i `miary-sciezek.csv` przedstawiają wyniki porównywania wszystkich znalezionych nazw plików oraz wyniki tylko dla plików, które występowały jako ścieżka względna. W obu są po dwa wiersze na repozytorium - wariant analizy po wszystkich skillach oraz po scaleniu identycznych. Zapisano również 100 nieocenionych wykryć do ręcznej kontroli; ziarno i szczegóły w `wyniki-50k/metadane-analizy.json`. W `wyniki-50k/niezgodne-hashe-tresci.csv` wskazano 12 wystąpień w 8 repozytoriach, w których dostępny tekst nie odpowiada Git blob SHA ze zbioru; wyniki dla nich należy interpretować ostrożnie. Pliki pomocnicze zapisano osobno; 6 226 repozytoriów nie ma dostępnych plików pomocniczych w GitSkills. Pliki `odwolania.csv` i `analiza-sciezek.csv` mają odpowiednio około 2,7 GB i 2,3 GB i są listą wykrytych odwołań z dodatkowymi informacjami.

W repozytorium zapisano podsumowania, metadane i próbkę do weryfikacji. Pełne wyniki przygotowano osobno w trzech archiwach: `odwolania.zip`, `analiza-sciezek.zip` i `pozostale-wyniki.zip`; ich sumy kontrolne znajdują się w `archiwa/SHA256SUMS.txt`. Archiwa są dostępne w [folderze na Dysku Google](https://drive.google.com/drive/folders/1vzeCf79rgSHUJoDoddWq_sXqeqve77BP?usp=drive_link). Po rozpakowaniu pliki trafiają do katalogu `wyniki-50k/`.

Podstawowe liczby dla całego przebiegu:

| Wynik | Liczba |
|---|---:|
| Kandydaci | 50 000 |
| Skille | 956 835 |
| Unikalne skille | 598 225 |
| Wykryte odwołania po filtrowaniu | 8 573 489 |
| Odwołania podające samą nazwę | 4 167 198 |
| Odwołania z wyliczoną ścieżką względną | 403 625 |
| Odwołania ze ścieżką nierozstrzygniętą | 4 002 666 |
| Wykryte importy w przykładach | 19 057 |
| Odrzucone wystąpienia nazw technologii | 167 286 |
| Ścieżki plików pomocniczych w dostępnych danych | 1 329 659 |

Trzy kategorie odwołań sumują się do liczby wykryć. Liczba importów nakłada się na te kategorie; wykrywanie importów jest heurystyczne. Dane o plikach pomocniczych obejmują tylko reprezentatywne skille dostępne w `artifact_siblings`, nie pełne drzewa repozytoriów.

Sumy miar z poszczególnych repozytoriów przedstawiają się następująco:

| Miara | Wszystkie wystąpienia skilli | Unikalne treści w repozytorium |
|---|---:|---:|
| Repozytoria z co najmniej jedną wspólną nazwą | 33 536 | 31 902 |
| Skille z co najmniej jedną nazwą występującą w innym skillu | 544 832 | 442 723 |
| Pary repozytorium–wspólna nazwa | 560 913 | 405 526 |
| Repozytoria z co najmniej jedną wspólną wyliczoną ścieżką | 3 370 | 3 297 |
| Pary repozytorium–wspólna wyliczona ścieżka | 20 990 | 20 368 |

Są to wyniki automatyczne dla niezakwalifikowanych kandydatów. Ta sama nazwa lub ścieżka w różnych repozytoriach jest liczona osobno. Zgodność nazwy ani wyliczonej ścieżki nie potwierdza, że skille korzystają z tego samego pliku; dane wymagają weryfikacji.

Jeżeli skrypt główny zatrzymał się po zbudowaniu indeksu, opcja `--wznow` pozwala wznowić z zachowaniem tych samych argumentów. Katalogu roboczego nie należy zmieniać ani usuwać przed zakończeniem.

Analiza używa tych samych reguł co aktualny pilotaż `shared-files-sample`: miar A/B/C dla wszystkich wystąpień i dla różnych treści, osobnych miar wyliczonych ścieżek, filtrów technologii i heurystycznego oznaczania importów w blokach przykładowego kodu. Szczegóły definicji i ograniczeń są w `../shared-files-sample/RAPORT.md`.

## Klasyfikacja wyodrębnionych kandydatów

[Benchmark 2500 repozytoriów](benchmark-2500/README.md) zawiera pomiary czasu, wyniki audytu jakości oraz miary przed scaleniem identycznych treści skilli i po nim.

Z katalogu `shared-files-big-sample` uruchom na zapisanej próbce:

```powershell
python .\klasyfikuj_kandydatow.py --dane .\wyniki-50k\probka-do-weryfikacji.csv --odrzucone .\wyniki-50k\odrzucone-technologie.csv --limit 100 --wyjscie .\klasyfikacja-probki
```

`--limit` wybiera pierwsze N pasujących rekordów **z każdego** pliku. Pierwsze 100 odrzuceń jest próbką techniczną, a próbka do weryfikacji została wylosowana w poprzednim etapie. Do analizy powtórzeń wybierz `odwolania.csv` i ogranicz oba wejścia do wybranych repozytoriów przez powtarzalne `--repo właściciel/repozytorium`. Pomiń limit, aby uwzględnić wszystkie zapisane wzmianki w wybranych repozytoriach. Filtr skanuje pliki wejściowe w kolejności zapisu.

- `klasyfikacja.csv` zawiera typ bytu, rolę, regułę decyzji i ewentualny cel w repozytorium dla każdego wiersza wejściowego. Wyniki są heurystyczne i korzystają z zapisanej linii. Braki w ekstrakcji i konteksty poza zapisaną linią wymagają sięgnięcia do treści skilla.
- `wspolni-kandydaci.csv` pokazuje wartości znalezione w co najmniej dwóch ścieżkach skilli w repozytorium. Zgodność nazwy zachowuje wielkość liter. Zgodność ścieżki używa celów względnych linków Markdown lub jawnie wskazanej bazy operacji. Jest przesłanką syntaktyczną, a istnienie pliku w rewizji wymaga osobnego sprawdzenia. Liczniki odczytu i zapisu opisują instrukcje. Jeden skill może wejść do obu liczników.

Klasyfikator przechowuje ograniczony cache ocen powtarzających się kontekstów. Zestawienie powtórzeń przechowuje indeks w pamięci, więc przebieg należy zacząć od próbki repozytoriów. Liczniki odnoszą się do ścieżek skilli, a scalanie identycznych treści wymaga dodatkowego kroku.

### Ocena z OpenAI

Zainstaluj pakiet przez `python -m pip install openai` i udostępnij klucz przez zmienną środowiskową `OPENAI_API_KEY`. Poniższe polecenie wysyła do API zapis kandydata, zapisaną linię i pozycję wzmianki dla przypadków oznaczonych przez reguły jako niejasne. Wstaw identyfikator dostępnego modelu z obsługą [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs).

```powershell
python .\klasyfikuj_kandydatow.py --dane .\wyniki-50k\probka-do-weryfikacji.csv --model-openai MODEL --wyjscie .\klasyfikacja-openai
```

Opcja `--openai-wszystkie` pozwala porównać obie metody na tych samych wierszach. CSV zachowuje oceny reguł, wynik klasyfikacji, model i stan odpowiedzi. Identyczne wejścia są buforowane w obrębie uruchomienia. Zestawienie powtórzeń korzysta z końcowej oceny typu i roli. Cel ścieżki nadal wynika z reguł składniowych.

Niezależna sesja `review` wykonała testy przez `python -B -`, ładując CLI przez `runpy.run_path` z podstawionym modułem `openai`. Potwierdziła wybór przypadków do oceny, cache, zachowanie reguł przy niekompletnej odpowiedzi i możliwość ponowienia przebiegu w tym samym katalogu po błędzie API. Jakość odpowiedzi i dostęp do modelu wymagają próby z rzeczywistym API.

### Weryfikacja przebiegu

Powyższe polecenie przetworzyło 200 wierszy. Na pierwszych 3000 wykryciach poniższe polecenie dało 249 grup wspólnych nazw i jedną grupę wspólnej ścieżki.

```powershell
python .\klasyfikuj_kandydatow.py --dane .\wyniki-50k\odwolania.csv --limit 3000 --wyjscie .\klasyfikacja-pierwsze-3000
```

W niezależnej sesji `review` uruchomił klasyfikator na przygotowanym CSV i sprawdził deduplikację w obrębie skilla oraz izolację repozytoriów. Ponowna kontrola objęła pierwsze dwa rekordy z `odwolania.csv` (etykieta i cel linku `gallery.html`), zakaz edycji `Do not edit config.json.`, tytuł w linku `Read [data](data.csv "Sample data").` oraz oddzielne polecenia w `Run setup.mjs from the repository root, then edit ./config.json.`. Cel linku został wyliczony, zakaz rozpoznany, a katalog bazowy pierwszego polecenia nie został przypisany drugiemu. Po poprawkach przegląd nie wykazał usterek blokujących w zakresie próbki. Wydajność pełnego przebiegu pozostaje niezweryfikowana.

## Przygotowanie listy

Skopiuj `kwalifikacja-szablon.csv` jako własny plik CSV w UTF-8 i wypełnij po jednym wierszu na kandydata. Obowiązkowe są kolumny:

- `repozytorium` — pełna nazwa `właściciel/repozytorium`, bez duplikatów;
- `status_kwalifikacji` — `tak` albo `nie`; brak decyzji zatrzymuje eksport;
- `powod` — wymagany dla odrzuconych, może zawierać również uzasadnienie przyjęcia.

Dodatkowe kolumny, np. warstwa, pozycja losowania i prawdopodobieństwo doboru, zostaną zachowane w kopii listy. To badacz odpowiada za ich poprawność i dokumentację doboru. Do eksportu trafią wyłącznie repozytoria ze statusem `tak`. Eksport sprawdza, czy są w GitSkills co najmniej dwa artefakty na różnych ścieżkach; nie zastępuje to oceny, czy są to skille wspierające własny projekt. GitSkills `artifacts` może zawierać także artefakty o nazwach innych niż dokładnie `SKILL.md`.

## Wymagania i uruchomienie

Potrzebny jest Python 3 oraz `pyarrow` (sprawdzono na Pythonie 3.12 i pyarrow 26), pełny lokalny cache GitSkills `mvaccargiu/gitskills` w wersji `ebab17454a7c236f8f26b183567f1a126f42e3f8`: 31 fragmentów `artifacts`, a do opcjonalnego kroku z plikami pomocniczymi także 45 fragmentów `artifact_siblings`. Domyślnie cache jest odczytywany z `msr/gitskills-cache/mvaccargiu___gitskills`; można podać inną ścieżkę przez `--cache`.

Z katalogu głównego repozytorium, z listą pod nazwą `kwalifikacja.csv` i po wcześniejszym utworzeniu jej zgodnie z protokołem:

```powershell
$py = "..\.venv-gitskills\Scripts\python.exe"
& $py .\shared-files-big-sample\przygotuj_dane.py --kwalifikacja .\kwalifikacja.csv --wyjscie .\shared-files-big-sample\eksport
& $py .\shared-files-big-sample\analiza.py --dane .\shared-files-big-sample\eksport\dane-skilli.json --wyjscie .\shared-files-big-sample\wyniki --seed "WPISZ-ZIARNO-OCENY"
& $py .\shared-files-big-sample\pliki_pomocnicze.py --dane .\shared-files-big-sample\eksport\dane-skilli.json --wyjscie .\shared-files-big-sample\wyniki\pliki-pomocnicze.json
& $py .\shared-files-big-sample\generuj_html.py --dane .\shared-files-big-sample\eksport\dane-skilli.json --wyniki .\shared-files-big-sample\wyniki --wyjscie .\shared-files-big-sample\html
```

Zastąp `WPISZ-ZIARNO-OCENY` własnym, zapisanym ziarnem. Domyślna próbka do oceny to 100 wierszy; liczebność można zmienić opcją `--liczba-weryfikacji`. Gdy wykryć jest mniej, losowane są wszystkie. Nie oceniaj tej próbki jako wyników starego pilotażu: jest losowana z wykryć nowego przebiegu. Krok z plikami pomocniczymi jest opcjonalny; bez niego HTML pokaże brak danych, a nie zero plików. Otwórz `shared-files-big-sample/html/index.html`.

Eksport, analiza i HTML wymagają **nowych lub pustych katalogów wyjściowych**. Skrypt plików pomocniczych wymaga nieistniejącego pliku wyjściowego. Dla kolejnego przebiegu wskaż inne katalogi; nie wymażą wcześniejszych wyników i ocen. Jeśli skrypt przerwie się po rozpoczęciu zapisu, użyj nowego katalogu. Zależnie od liczby skilli, wykryć i rozmiaru repozytoriów przebieg może wymagać dużo pamięci i czasu; zwłaszcza liczenie par skilli rośnie kwadratowo z liczbą skilli w repozytorium.

## Wyniki i odtwarzanie

- `eksport/kwalifikacja.csv` — pełna kopia decyzji; `dane-skilli.json` — wybrane wystąpienia i treści; `metadane-eksportu.json` — wersje i hashe. Skrypt weryfikuje Git blob SHA każdej treści i zatrzymuje się przy brakach lub niezgodnościach.
- `wyniki/odwolania.csv`, `odrzucone-technologie.csv`, `analiza-sciezek.csv` — wykrycia, odrzucone nazwy technologii i konteksty importów.
- `wyniki/miary.csv`, `ranking.csv`, `podsumowanie-sciezek.csv`, `miary-sciezek.csv`, `wspolne-sciezki.csv` — wyniki per repozytorium; mianowniki zerowe oznaczają brak wartości.
- `wyniki/probka-do-weryfikacji.csv` — wylosowane wykrycia z pustymi kolumnami oceny. Próbka mierzy jakość wykrytych trafień, nie liczbę przeoczonych odwołań. Oceny i reguły ich interpretacji należy zachować razem z wynikami.
- `wyniki/metadane-analizy.json` — seed, rozmiar i algorytm próby wykryć, hashe populacji, eksportu i skryptu, wersja Pythona. Repozytoria losuje się oddzielnie: zachowaj także protokół doboru, seed repozytoriów, listę wejściową lub sposób jej odtworzenia, prawdopodobieństwa, decyzje i powody odrzuceń.

Do odtworzenia zachowaj skrypty, pełny CSV kwalifikacji, metadane, eksport, wyniki i oceny oraz informacje o źródłowej wersji GitSkills. GitSkills `artifact_siblings` obejmuje tylko dane o reprezentatywnych skillach, nie kompletne drzewa repozytoriów; brak pokrycia jest oznaczany jako brak danych. W repozytoriach ze szczególnie dużą liczbą skilli warto najpierw sprawdzić czas i zużycie pamięci na małym przebiegu.

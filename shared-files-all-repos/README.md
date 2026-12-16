# Powtarzalność odwołań do plików w GitSkills

**Pytanie badawcze (RQ):** W jakim stopniu skille w tym samym repozytorium odwołują się do tych samych nazw plików lub wyliczonych ścieżek?

Analiza obejmuje repozytoria z co najmniej dwiema ścieżkami artefaktów w GitSkills, w wersji `ebab17454a7c236f8f26b183567f1a126f42e3f8`. Z 160 773 repozytoriów tej populacji przeanalizowano **160 769**. Wyniki łączą wcześniejszą próbę 50 000 repozytoriów z trzema rozłącznymi partiami pozostałego zbioru. Repozytoria z mniej niż dwiema ścieżkami artefaktów nie należą do tej populacji.

| Wynik | Liczba |
|---|---:|
| Przeanalizowane repozytoria | 160 769 |
| Wystąpienia skilli (ścieżki artefaktów) | 3 672 040 |
| Różne treści skilli w obrębie repozytoriów | 3 002 398 |
| Wykryte odwołania do plików | 32 374 465 |
| Repozytoria z co najmniej jedną wspólną nazwą | 106 653 |
| Repozytoria z co najmniej jedną wspólną wyliczoną ścieżką | 10 369 |

Liczby repozytoriów z powtórzeniami w tabeli dotyczą wszystkich wystąpień skilli. Po scaleniu identycznych treści w obrębie każdego repozytorium wspólną nazwę wykryto w **101 326** repozytoriach, a wspólną wyliczoną ścieżkę w **10 156**. Liczba różnych treści jest sumą liczebności w poszczególnych repozytoriach, a nie globalną liczbą unikalnych treści.

Są to automatyczne wyniki dla niezakwalifikowanych kandydatów. Zgodność nazwy ani wyliczonej ścieżki nie potwierdza, że skille korzystają z tego samego pliku; wykrycia wymagają weryfikacji. Ścieżki wyliczano tylko dla odpowiednich jawnych odwołań względnych; szczegóły reguł i ograniczeń znajdują się w [raporcie pilotażu](../shared-files-sample/RAPORT.md).

## Pominięte repozytoria

Cztery repozytoria pominięto w analizie odwołań po tym, jak Windows Defender wykrył sygnatury w plikach roboczych:

- `YomMongkolphanna/SECURITY_BRAIN`
- `egohygiene/sanctuary`
- `nickgallick/perlantir-fleet`
- `firebitsbr/Writeups-claudeskills`

Pierwsze trzy należały do tej samej podpartii; nie ustalono, które z nich spowodowało wykrycie. Pliki pomocnicze dla pierwszej i drugiej partii obejmują również te pominięte repozytoria. Dla 40 treści, sumując cztery przebiegi, dostępny tekst nie odpowiadał Git blob SHA ze zbioru; szczegóły zapisano w plikach `niezgodne-hashe-tresci.csv` poszczególnych przebiegów.

## Wyniki

Archiwa próby 50 tys. oraz trzech dodatkowych partii są dostępne w [folderze na Dysku Google](https://drive.google.com/drive/folders/1vzeCf79rgSHUJoDoddWq_sXqeqve77BP?usp=drive_link). Dla każdej partii przygotowano osobne archiwa odwołań, analizy ścieżek i pozostałych wyników, wraz z sumami SHA-256. Wyniki próby 50 tys. opisuje [jej README](../shared-files-big-sample/README.md).

Zestawienie w tym katalogu można odtworzyć skryptem `summary.py`, korzystając z lokalnych plików wynikowych czterech przebiegów. Zapisuje on sumy do `podsumowanie.json` i sprawdza m.in. rozłączność repozytoriów oraz zgodność liczby wykryć.

Listy partii, metadane, sumy archiwów, skrypty i dzienniki przebiegów znajdują się w [plikach pomocniczych partii](pliki-pomocnicze-partii/README.md).

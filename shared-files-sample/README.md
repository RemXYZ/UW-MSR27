# Odwołania do plików w 20 repozytoriach

Otwórz `html/index.html`, aby przejrzeć statystyki i treści skilli. Definicje kolumn, reguły wykrywania i ograniczenia danych opisuje `RAPORT.md`.

Oceny 100 wykrytych przykładów z próbki można przejrzeć w `html/weryfikacja.html`. Oceny są na podstawie ręcznej weryfikacji oraz AI. Widok jest tylko do odczytu i pokazuje pełne treści skilli, zaznaczone wykrycia i podsumowanie kategorii. Dane ocen znajdują się w `wyniki/oceny-uzgodnione.csv`, a informacje o losowaniu w `wyniki/losowanie-wykryc.json`. Widok generuje `python .\shared-files-sample\skrypty\generuj_weryfikacje.py` na podstawie próbki, ocen i eksportu skilli.

## Odtworzenie wyników

Z katalogu głównego repozytorium, korzystając z Pythona:

```powershell
python .\shared-files-sample\skrypty\analiza.py
python .\shared-files-sample\skrypty\pliki_pomocnicze.py
python .\shared-files-sample\skrypty\generuj_html.py
python .\shared-files-sample\skrypty\generuj_weryfikacje.py
```

Skrypty są w `skrypty/`, dane wynikowe w `wyniki/`, a strony przeglądu w `html/`. Pierwszy skrypt wczytuje `pilot-gitskills/eksport/dane-skilli.json` i zapisuje wyniki CSV. Drugi wymaga `pyarrow` oraz pełnego lokalnego cache tabel `artifacts` i `artifact_siblings` w `msr/gitskills-cache`; zapisuje `wyniki/pliki-pomocnicze.json`. Trzeci generuje indeks oraz strony repozytoriów, a czwarty widok uzgodnionych ocen. Skrypty nadpisują wyniki, ale analiza nie nadpisuje istniejącej próbki. Opcja `--nowa-probka` świadomie ją zastępuje; uzgodnione oceny dotyczą tylko zapisanej próbki i nie wolno ich przypisywać innemu losowaniu.

Tabela i etykiety porównują nazwy plików w obrębie repozytorium. To dopasowanie kandydatów po nazwie, nie dowód, że odwołanie wskazuje dany plik.

W widoku repozytorium skille o tym samym `file_sha` mają jedną kartę, liczbę wystąpień i wszystkie ścieżki. Tabela i ranking pokazują oba warianty; tag „w innych skillach” oznacza występowanie nazwy w co najmniej dwóch skillach o różnej treści.

Osobna dodatkowa analiza ścieżek znajduje się na stronie repozytorium oraz w plikach `wyniki/analiza-sciezek.csv`, `wyniki/podsumowanie-sciezek.csv`, `wyniki/miary-sciezek.csv` i `wyniki/wspolne-sciezki.csv`. Porównuje wyłącznie jawne ścieżki względne wyliczone względem katalogu skilla.

Wykryte importy w blokach przykładowego kodu mają osobną etykietę. Są analizowane pod kątem dopasowania nazw, ale nie pod kątem ścieżek. Wykrywanie jest heurystyczne; reguły i ograniczenia opisuje `RAPORT.md`. Wcześniejsza próbka 100 ocen powstała przed tymi zmianami oraz filtrem `Mermaid.js`. Zachowana populacja jej losowania to `wyniki/populacja-losowania-wykryc.csv`.

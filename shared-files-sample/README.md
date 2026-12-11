# Odwołania do plików w 20 repozytoriach

Otwórz `html/index.html`, aby przejrzeć statystyki i treści skilli. Definicje kolumn, reguły wykrywania i ograniczenia danych opisuje `RAPORT.md`.

## Odtworzenie wyników

Z katalogu głównego repozytorium, korzystając z Pythona:

```powershell
python .\shared-files-sample\skrypty\analiza.py
python .\shared-files-sample\skrypty\pliki_pomocnicze.py
python .\shared-files-sample\skrypty\generuj_html.py
```

Skrypty są w `skrypty/`, dane wynikowe w `wyniki/`, a strony przeglądu w `html/`. Pierwszy skrypt wczytuje `pilot-gitskills/eksport/dane-skilli.json` i zapisuje wyniki CSV. Drugi wymaga `pyarrow` oraz pełnego lokalnego cache tabel `artifacts` i `artifact_siblings` w `msr/gitskills-cache`; zapisuje `wyniki/pliki-pomocnicze.json`. Trzeci czyta te wyniki i generuje indeks oraz strony repozytoriów. Jeśli dane źródłowe i CSV/JSON się nie zmieniły, do samej regeneracji HTML wystarczy trzeci skrypt. Skrypty nadpisują wyniki, ale nie nadpisują istniejącej próbki do ręcznej oceny.

Tabela i etykiety porównują nazwy plików w obrębie repozytorium. To dopasowanie kandydatów po nazwie, nie dowód, że odwołanie wskazuje dany plik. Dane GitSkills o plikach pomocniczych dotyczą tylko reprezentatywnych skilli; brak danych nie jest zerem.

W widoku repozytorium skille o tym samym `file_sha` mają jedną kartę, liczbę wystąpień i wszystkie ścieżki. Tabela i ranking pokazują oba warianty; tag „w innych skillach” oznacza występowanie nazwy w co najmniej dwóch skillach o różnej treści.

Osobna analiza ścieżek znajduje się na stronie repozytorium oraz w plikach `wyniki/analiza-sciezek.csv`, `wyniki/podsumowanie-sciezek.csv`, `wyniki/miary-sciezek.csv` i `wyniki/wspolne-sciezki.csv`. Porównuje wyłącznie jawne ścieżki względne wyliczone względem katalogu skilla. Reszta pozostaje nierozstrzygnięta, a liczba nazw bez ścieżki nie oznacza liczby różnych plików.

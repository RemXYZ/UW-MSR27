# Odwołania do plików w 20 repozytoriach

Otwórz `html/index.html`, aby przejrzeć statystyki i treści skilli. Definicje kolumn, reguły wykrywania i ograniczenia danych opisuje `RAPORT.md`.

## Odtworzenie wyników

Z katalogu `msr`, korzystając z istniejącego środowiska `.venv-gitskills`:

```powershell
& .\.venv-gitskills\Scripts\python.exe .\UW-MSR27\shared-files-sample\analiza.py
& .\.venv-gitskills\Scripts\python.exe .\UW-MSR27\shared-files-sample\pliki_pomocnicze.py
& .\.venv-gitskills\Scripts\python.exe .\UW-MSR27\shared-files-sample\generuj_html.py
```

Pierwszy skrypt wczytuje `pilot-gitskills/dla-rema/dane-dla-rema.json` i zapisuje wyniki CSV. Drugi wymaga `pyarrow` oraz pełnego lokalnego cache tabel `artifacts` i `artifact_siblings` w `msr/gitskills-cache`; zapisuje `pliki-pomocnicze.json`. Trzeci czyta te wyniki i generuje indeks oraz strony repozytoriów. Jeśli dane źródłowe i CSV/JSON się nie zmieniły, do samej regeneracji HTML wystarczy trzeci skrypt. Skrypty nadpisują wyniki w tym folderze.

Tabela i etykiety porównują nazwy plików w obrębie repozytorium. To dopasowanie kandydatów po nazwie, nie dowód, że odwołanie wskazuje dany plik. Dane GitSkills o plikach pomocniczych dotyczą tylko reprezentatywnych skilli; brak danych nie jest zerem.

W widoku repozytorium skille o tym samym `file_sha` mają jedną kartę, liczbę wystąpień i wszystkie ścieżki. Liczby w tabeli i tag „w innych skillach” nadal uwzględniają osobne wystąpienia pod różnymi ścieżkami, także kopie o identycznej treści.

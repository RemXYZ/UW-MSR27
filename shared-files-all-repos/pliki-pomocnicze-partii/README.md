# Pliki pomocnicze trzech partii

- `listy/` — listy kandydatów w trzech partiach i opis podziału z sumami kontrolnymi.
- `metadane/` — metadane wyników i plików pomocniczych, kontrole spójności, niezgodne hashe treści oraz wykazy pominiętych repozytoriów.
- `archiwa/` — sumy SHA-256 ZIP-ów poszczególnych partii. Same ZIP-y są na Dysku wskazanym w [README analizy](../README.md).
- `skrypty/` — kopie skryptów użytych do podziału, analizy po pominięciu podpartii, kontroli wyników i tworzenia archiwów.
- `dzienniki/` — zachowane dzienniki przebiegów, w tym błędów i wznowień.

Skrypty w `skrypty/` zachowują oryginalną treść i sumy kontrolne; zakładają położenie w katalogu `shared-files-big-sample`, obok oryginalnych skryptów i danych tej analizy. Przed uruchomieniem kopii należy odtworzyć taki układ katalogów. Część skryptów wymaga istniejących danych roboczych lub pustych katalogów wyjściowych, zgodnie z ich kodem i [opisem przebiegu](../../shared-files-big-sample/README.md).

Wyniki analiz odwołań pierwszej i drugiej partii pomijają odpowiednio trzy i jedno repozytorium wskazane w metadanych. Pliki pomocnicze tych partii obejmują całe pierwotne listy. Trzecia partia nie ma pominiętych repozytoriów.

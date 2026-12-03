# Analiza próbki GitSkills

Materiały do wstępnej analizy skilli z próbki GitSkills dostarczonej przez organizatorów MSR Mining Challenge 2027.

- [Tabela kategorii i par skilli](index.html) — robocze przykłady par z tego samego repozytorium, podzielone według celu skilli oraz podobieństwa ich tekstu i struktury. Każdy przykład otwiera pełną treść dwóch plików z numerami linii i możliwością podświetlenia identycznych linii. Klasyfikacje są propozycją do ręcznej oceny, a nie wynikiem automatycznego wykrywania redundancji.
- [Wykresy próbki](wykresy.html) — liczba wystąpień oraz liczba różnych treści skilli w repozytoriach, udział nadmiarowych kopii w repozytorium, a także obecność metadanych `name` i `description`.
- `przyklady/` — 24 strony porównujące pary skilli. Trzy strony nie są obecnie podlinkowane w tabeli po wyczyszczeniu komórki „niepewny cel / różny szablon”.
- `dane/` — wykresy SVG i zestawienia CSV potrzebne do wyświetlenia i sprawdzenia wyników.

## Jak liczone są wyniki

Wystąpienie skilla to plik pod konkretną ścieżką w repozytorium. Różne treści rozpoznajemy po `file_sha`. Duplikaty w repozytorium liczymy jako **liczbę wystąpień minus liczbę różnych treści**: trzy identyczne pliki to dwie nadmiarowe kopie. Porównanie hashy rozpoznaje identyczne pliki, nie parafrazy ani podobne instrukcje. Trzeci wykres obejmuje tylko repozytoria z co najmniej dwoma wystąpieniami w próbce.

W analizie metadanych pierwsza grupa obejmuje wszystkie wystąpienia skilli w próbce, a druga — jedną kopię każdej różnej treści w całej próbce, również jeśli pojawia się ona w różnych repozytoriach. Obecność pól oznacza niepuste wartości `name` i `description` zapisane w GitSkills; nie jest oceną ich jakości.

## Ograniczenia próbki

Próbka została dobrana według hashy treści, a następnie uwzględniono wystąpienia wybranych treści. **Nie zawiera ona koniecznie wszystkich skilli z danego repozytorium** i nie jest losową próbą repozytoriów. Wykresy i liczby opisują tylko skille obecne w próbce — nie należy ich traktować jako pełnego obrazu każdego repozytorium ani całego GitSkills.
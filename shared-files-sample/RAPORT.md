# Odwołania do plików: pilotaż 20 repozytoriów

Badamy 488 wystąpień skilli, odpowiadających 382 różnym treściom w obrębie repozytoriów. Repozytoria są wylosowanymi kandydatami i nie zostały jeszcze zakwalifikowane według uzgodnionych kryteriów.

Ekstraktor szuka nazw plików według listy rozszerzeń i wybranych nazw bez rozszerzeń, pomija adresy internetowe oraz rozwija listy w nawiasach. Samodzielne zapisy `Node.js` i `Next.js`, niezależnie od wielkości liter, są odrzucane jako nazwy technologii; jawne ścieżki, np. `./Node.js`, pozostają kandydatami. Ta reguła może pominąć rzeczywisty plik podany bez ścieżki. Wykryte szablony są uwzględnione w miarach. Zapis, kontekst i numer linii zachowujemy w `wyniki/odwolania.csv`.

## Gdzie znaleźć wyniki

**W głównej tabeli `html/index.html`**, osobno dla każdego repozytorium, znajdują się:

- metryki A, B i C dotyczące wspólnych **nazw** — dla wszystkich wystąpień oraz po zredukowaniu identycznych kopii;
- liczba różnych nazw podanych bez ścieżki oraz liczba takich odwołań — dla wszystkich wystąpień;
- liczba wspólnych wyliczonych **ścieżek** — dla obu wariantów;
- liczba plików pomocniczych i pokrycie danych `artifact_siblings`.

**Na stronie danego repozytorium**, po kliknięciu „Otwórz analizę”, znajdują się:

- ranking wspólnych nazw dla obu wariantów oraz lista plików pomocniczych;
- w sekcji „Analiza ścieżek” liczby odwołań bez ścieżki, z wyliczoną ścieżką i ze ścieżką nierozstrzygniętą, a także listy nazw bez ścieżki i nierozstrzygniętych zapisów;
- w tej samej sekcji trzy miary współwystępowania **wyliczonych ścieżek** oraz lista wspólnych wyliczonych ścieżek i skilli, które je wymieniają, osobno dla obu wariantów;
- treści skilli i wykryte w nich nazwy z numerami linii.

**W plikach CSV** zapisano dane do dalszej analizy i sprawdzania wyników. `wyniki/odwolania.csv` oraz `wyniki/analiza-sciezek.csv` zawierają poszczególne wykrycia z kontekstem; `wyniki/miary.csv` i `wyniki/ranking.csv` dotyczą nazw, a `wyniki/podsumowanie-sciezek.csv`, `wyniki/miary-sciezek.csv` i `wyniki/wspolne-sciezki.csv` — analizy ścieżek. Szczegółowa lista wszystkich wykryć z kontekstem nie jest osobną tabelą w indeksie. Próbka z ocenami w `wyniki/probka-do-weryfikacji.csv` jest lokalna, nie jest dołączona do repozytorium ani wyświetlana w indeksie.

## Miary i ranking

W `wyniki/miary.csv` i tabeli indeksu każde repozytorium ma dwa wiersze: wszystkie wystąpienia (ścieżki) oraz różne treści według `file_sha` w tym repozytorium. Dla każdej jednostki dana nazwa jest liczona tylko raz. Podane są liczniki i mianowniki trzech miar:

- skille mające przynajmniej jedną nazwę w innym skillu / wszystkie skille, także bez trafień;
- nazwy wykryte w co najmniej dwóch skillach / wszystkie różne wykryte nazwy;
- pary skilli z przynajmniej jedną wspólną nazwą / wszystkie możliwe pary skilli.

Mianownik zero oznacza brak wartości, nie 0%. `wyniki/ranking.csv` i widok repozytorium przedstawiają wspólne nazwy według liczby skilli, osobno dla obu wariantów. Nazwy porównujemy dokładnie, z uwzględnieniem wielkości liter, po usunięciu katalogu. Zgodność nazwy nie dowodzi odwołania do tego samego pliku ani redundancji instrukcji.

Przed filtrowaniem liczby par repozytorium–wspólna nazwa wynosiły 361 i 261, odpowiednio dla wystąpień i unikalnych treści. Po filtrowaniu jest to 355 i 255; pozostało 3757 wystąpień kandydatów po rozwinięciu list. Są to wyniki automatyczne, wymagające weryfikacji.

## Ręczna weryfikacja

`wyniki/probka-do-weryfikacji.csv` to 100 losowych wierszy z wykrytych wystąpień po filtrowaniu; ziarno `msr-shared-files-review-2026-12-11`, `random.Random(...).sample` w Pythonie, kolejność danych jak w `wyniki/odwolania.csv`. Rozwinięte elementy list są osobnymi kandydatami, a kopie skilli mogą pojawić się więcej niż raz. Wstępny przegląd kontekstu wykonany przez asystenta oznaczył 96 trafień jako nazwy plików lub ich przykłady, a 4 jako błędne: trzy niepełne nazwy z dłuższym rozszerzeniem oraz wywołanie metody `format.html`. Oceny są zapisane w polach `ocena` i `uwagi` i warto je niezależnie sprawdzić. Obecność przykładowej nazwy traktowano jako poprawne wykrycie nazwy, bez potwierdzania istnienia pliku. Przegląd pozwoli ocenić trafność próby wykryć, ale nie wykrywa przeoczonych odwołań. Skrypt nie nadpisuje istniejącej próbki, by zachować oceny; po zmianie ekstraktora należy ją świadomie zarchiwizować i wylosować ponownie.

## Pliki pomocnicze

`artifact_siblings` obejmuje wybrane pliki przy reprezentatywnych skillach, nie pełne drzewa repozytoriów. Zestawienie pokazuje liczbę ścieżek i pokrycie wystąpień skilli; brak danych różni się od zera. Dopasowanie do nazwy pliku pomocniczego jest oparte tylko na nazwie. `wyniki/wspolne.csv` zawiera dodatkowo kandydatów o zgodnych wyliczonych ścieżkach względnych, bez sprawdzenia istnienia lub sposobu interpretacji ścieżki w repozytorium.

## Osobna analiza ścieżek

Każde wykryte odwołanie klasyfikujemy w `wyniki/analiza-sciezek.csv` do jednej z trzech kategorii: sama nazwa bez katalogu; jawna ścieżka względna rozpoczynająca się od `./` albo `../`, którą można znormalizować względem katalogu skilla bez wyjścia poza repozytorium; lub pozostała, nierozstrzygnięta ścieżka, w tym zapisy takie jak `docs/plik.md` oraz ścieżki zawierające szablony. Nie ustalamy, czy plik istnieje ani czy ścieżkę należy interpretować względem katalogu skilla. Liczby opisują wykryte odwołania, nie faktyczną liczbę plików. Po rozwinięciu list każdy element jest osobnym odwołaniem.

`wyniki/podsumowanie-sciezek.csv` zawiera trzy liczby dla wszystkich wystąpień oraz liczbę różnych nazw bez ścieżki, osobno w każdym repozytorium. Kategorie dotyczą zapisów: ta sama nazwa może występować zarówno ze ścieżką, jak i bez niej. W pilotażu wśród 3757 odwołań 2146 podaje samą nazwę, 122 ma wyliczoną ścieżkę względną, a 1489 ma ścieżkę nierozstrzygniętą.

`wyniki/miary-sciezek.csv` zawiera analogiczne trzy miary współwystępowania dla każdej jednostki i obu wariantów. Liczymy wyłącznie skille z co najmniej jedną wyliczoną ścieżką, różne wyliczone ścieżki oraz pary takich skilli; jest to analiza dostępnej części danych, a nie odsetek wszystkich skilli lub wszystkich rzeczywistych plików. `wyniki/wspolne-sciezki.csv` podaje wspólne ścieżki, liczbę skilli i ich ścieżki. Identyczne treści mogą znajdować się w różnych katalogach: w wariancie po scaleniu ich ścieżki docelowe stanowią sumę ścieżek wyliczonych dla poszczególnych kopii. W próbie znaleziono po 7 par repozytorium–wspólna wyliczona ścieżka w każdym z wariantów. Są to kandydaci do weryfikacji, nie potwierdzone wspólne pliki.

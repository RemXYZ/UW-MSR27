# Odwołania do plików: pilotaż 20 repozytoriów

Badamy 488 wystąpień skilli, odpowiadających 382 różnym treściom w obrębie repozytoriów. Repozytoria są wylosowanymi kandydatami; celem kwalifikacji jest wybór projektów zgodnie z przyjętymi kryteriami, w tym rozróżnienie projektów od bibliotek skilli. AI przygotowało wstępną kwalifikację pilotażu: 5 propozycji przyjęcia, 8 odrzucenia i 7 przypadków niejasnych. Ta kwalifikacja nie została jeszcze zweryfikowana i nie stanowi ostatecznej decyzji. Szczegóły znajdują się w `../pilot-gitskills/KWALIFIKACJA.md` i `../pilot-gitskills/dane/kwalifikacja.csv`.

Ekstraktor szuka nazw plików według listy rozszerzeń i wybranych nazw bez rozszerzeń, pomija adresy internetowe oraz rozwija listy w nawiasach. Samodzielne zapisy `Node.js`, `Next.js`, `React/Next.js` i `Mermaid.js` są odrzucane jako nazwy technologii, niezależnie od wielkości liter. Porównywany jest cały zapis, dlatego jawne ścieżki, takie jak `./Mermaid.js`, `/scripts/Mermaid.js` czy `scripts/Mermaid.js`, pozostają kandydatami na odwołania do plików. Jest to reguła przybliżona: może odrzucić rzeczywisty plik podany bez ścieżki, a zapis technologii ze ścieżką może pozostać w wynikach. Odrzucone wystąpienia wraz z kontekstem i powodem odrzucenia znajdują się w `wyniki/odrzucone-technologie.csv`. Zapis, kontekst i numer linii wykrytych odwołań zachowujemy w `wyniki/odwolania.csv`.

## Miary i ranking

W `miary.csv` i tabeli indeksu każde repozytorium ma dwa wiersze: wszystkie wystąpienia (ścieżki) oraz różne treści według `file_sha` w tym repozytorium. Dla każdej jednostki dana nazwa jest liczona tylko raz. Podane są liczniki i mianowniki trzech miar:

- skille mające przynajmniej jedną nazwę w innym skillu / wszystkie skille, także bez trafień;
- nazwy wykryte w co najmniej dwóch skillach / wszystkie różne wykryte nazwy;
- pary skilli z przynajmniej jedną wspólną nazwą / wszystkie możliwe pary skilli.

Mianownik zero oznacza brak wartości, nie 0%. `ranking.csv` i widok repozytorium przedstawiają wspólne nazwy według liczby skilli, osobno dla obu wariantów. Nazwy porównujemy dokładnie, z uwzględnieniem wielkości liter, po usunięciu katalogu. Zgodność nazwy nie dowodzi odwołania do tego samego pliku ani redundancji instrukcji.

Po filtrowaniu nazw technologii liczba par repozytorium–wspólna nazwa wynosi 353 dla wszystkich wystąpień skilli i 253 dla unikalnych treści; pozostało 3745 wystąpień kandydatów po rozwinięciu list. Są to wyniki automatyczne, wymagające weryfikacji. Miary nazw uwzględniają także wykryte importy w przykładach.

## Weryfikacja instrukcji i przykładów

W ocenie próbki rozróżniamy instrukcje używania pliku od nazw pojawiających się tylko w przykładach. Za instrukcję przyjęłyśmy sytuację, w której skill może w jakimś wariancie plik użyć, utworzyć, zmienić, sprawdzić, wykonać lub usunąć. Przykładowy kod, struktury i wykazy plików przekazujące wiedzę oznaczałyśmy jako przykłady; błędne trafienia oznaczono osobno.

W próbce 100 wykryć uzgodniono 63 instrukcje, 35 przykładów i 2 błędne trafienia. Oceny są dostępne w `wyniki/oceny-uzgodnione.csv` i `html/weryfikacja.html`. AI widziało oceny człowieka przed swoją oceną, więc nie jest to niezależny pomiar zgodności. Próbkę wylosowano przed dodaniem filtra `Mermaid.js` i oznaczania importów.

## Pliki pomocnicze

`artifact_siblings` obejmuje wybrane pliki przy reprezentatywnych skillach, nie pełne drzewa repozytoriów. Zestawienie pokazuje liczbę ścieżek i pokrycie wystąpień skilli; brak danych różni się od zera. Dopasowanie do nazwy pliku pomocniczego jest oparte tylko na nazwie. `wspolne.csv` zawiera dodatkowo kandydatów o zgodnych wyliczonych ścieżkach względnych, bez sprawdzenia istnienia lub sposobu interpretacji ścieżki w repozytorium.

## Osobna analiza ścieżek

Każde wykryte odwołanie klasyfikujemy w `analiza-sciezek.csv` do jednej z trzech kategorii: sama nazwa bez katalogu; jawna ścieżka względna rozpoczynająca się od `./` albo `../`, którą można znormalizować względem katalogu skilla bez wyjścia poza repozytorium; lub pozostała, nierozstrzygnięta ścieżka, w tym zapisy takie jak `docs/plik.md` oraz ścieżki zawierające szablony. Nie ustalamy, czy plik istnieje ani czy ścieżkę należy interpretować względem katalogu skilla. Liczby opisują wykryte odwołania, nie faktyczną liczbę plików. Po rozwinięciu list każdy element jest osobnym odwołaniem.

Importy w przykładach oznaczamy heurystycznie: rozpoznajemy ścieżki w cudzysłowach w liniach `import`, `export` i `from` oraz w rozpoznanych wywołaniach `require`, w blokach kodu Markdown. Reguła może przeoczyć importy lub oznaczyć fragment, który nie jest jedynie przykładem. Tak oznaczonych ścieżek nie wyliczamy względem katalogu skilla i nie uwzględniamy w miarach ścieżek; pozostają w analizie nazw.

`podsumowanie-sciezek.csv` zawiera trzy liczby dla wszystkich wystąpień, liczbę różnych nazw bez ścieżki oraz liczbę wykrytych importów w przykładach, osobno w każdym repozytorium. Kategorie dotyczą zapisów: ta sama nazwa może występować zarówno ze ścieżką, jak i bez niej. W pilotażu wśród 3745 odwołań 2138 podaje samą nazwę, 67 ma wyliczoną ścieżkę względną, a 1540 ma ścieżkę nierozstrzygniętą. Wykryto też 58 importów w przykładach; ta liczba nakłada się na kategorie ścieżek.

`miary-sciezek.csv` zawiera analogiczne trzy miary współwystępowania dla każdej jednostki i obu wariantów. Liczymy wyłącznie skille z co najmniej jedną wyliczoną ścieżką, różne wyliczone ścieżki oraz pary takich skilli; jest to analiza dostępnej części danych, a nie odsetek wszystkich skilli lub wszystkich rzeczywistych plików. `wspolne-sciezki.csv` podaje wspólne ścieżki, liczbę skilli i ich ścieżki. Identyczne treści mogą znajdować się w różnych katalogach: w wariancie po scaleniu ich ścieżki docelowe stanowią sumę ścieżek wyliczonych dla poszczególnych kopii. W próbie znaleziono po jednej parze repozytorium–wspólna wyliczona ścieżka w każdym z wariantów. Są to kandydaci do weryfikacji, nie potwierdzone wspólne pliki.

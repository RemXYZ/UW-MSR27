# Przegląd odwołań do plików w próbce GitSkills 50k

## Zakres i stan danych

Przegląd dotyczy istniejącego przebiegu na 50 000 kandydatach do kwalifikacji. Trzy archiwa sprawdzono według [SHA256SUMS.txt](archiwa/SHA256SUMS.txt) i rozpakowano do `wyniki-50k/` (19 plików, łącznie 5,54 GB). Pliki już dostępne miały identyczne bajty. SHA-256 rozpakowanego `odwolania.csv` zgadza się z `odwolania_sha256` w metadanych. Podstawą oceny były linie zapisane przez ekstraktor, kod reguł i istniejące dowody kwalifikacji pilotażu. Przykłady dobrano do przeglądu przypadków, więc częstości błędów wymagają osobnego losowania.

Analiza źródłowa daje 560 913 par repozytorium–powtórzona nazwa dla wystąpień i 405 526 dla różnych treści. Po ograniczeniu do wyliczonych ścieżek liczby to 20 990 i 20 368. To wartości wyjściowe z przebiegu automatycznego. Ranking zawiera m.in. poniższą liczbę par repozytorium–nazwa po zsumowaniu wariantów pisowni w obrębie każdej etykiety. Jedno repozytorium może wnieść kilka wariantów pisowni.

| Nazwa w rankingu | Wystąpienia | Różne treści |
|---|---:|---:|
| `SKILL.md` | 9 063 | 8 567 |
| `node.js` | 191 | 150 |
| `next.js` | 184 | 137 |
| `p5.js` | 110 | 52 |
| `HttpResponse.json` | 30 | 24 |

W strumieniowym odczycie `odrzucone-technologie.csv` naliczono 69 644 wystąpienia dokładnego zapisu `Node.js` po pominięciu wielkości liter. W `odwolania.csv` pozostało 1 636 wystąpień zapisów z ukośnikiem i basename `node.js`, a także 776 wystąpień dokładnego zapisu `HttpResponse.json`. To liczby do priorytetyzacji przeglądu. Jednostką jest wiersz CSV, z zachowaniem kopii skilli i rozwinięć wykonanych przez ekstraktor.

## Ocena reguł

| Dowód | Co zmienić w regule |
|---|---|
| Wiersz danych 23 w `probka-do-weryfikacji.csv` zawiera `HttpResponse.json({…})`. To wywołanie metody. | Rozpoznawać składnię wywołań, zwłaszcza w kodzie. Zapisać typ „symbol kodu”. |
| Wiersz 32 ma `using p5.js` w opisie pracy z grafiką. To biblioteka. Bieżący filtr dopasowuje cztery pełne zapisy i przepuszcza np. `React/Node.js`. | Traktować nazwy technologii i skróty stosu technologicznego jako wskazówki do oceny kontekstu. Zachować ścieżki, cel linku i argumenty poleceń, także gdy basename wygląda jak technologia. |
| Wiersz 20 ma `├── package.json`. To wzmianka o pliku w spisie. Wiersz 18 mówi, że skill zapisuje `production/review-mode.txt`, a wiersz 24 poleca odczytać `wiki/index.md`. | Zapisywać rolę wzmianki. W miarze ogólnej uwzględniać wzmianki o plikach. W mierze operacji używać wyłącznie dowodu odczytu, wykonania, zapisu lub innej jawnej zależności. |
| Wiersze 1 i 4 mają nazwę również w etykiecie linku. Wiersz 19 pokazuje `abis.json.gz`, a test aktualnej reguły zwraca `abis.json`. | Parsować link przed zwykłym tekstem i brać jego cel. Dopasowywać cały token przed oceną rozszerzenia, aby nie obcinać końcówki złożonej. |
| Test bieżącego wzorca daje `config.yaml` dla `docs\config.yaml`, `file.py` dla `scripts/my file.py` i pomija `workstreams/*.md`. | Rozpoznać ścieżkę z kontekstu składni, np. z linku, cudzysłowu lub składni systemu. Globy i szablony zapisywać jako wzorce. Przy identyfikacji pliku własnego uwzględnić zakres systemowy i repozytorium. |

Numery wierszy w tej tabeli liczą rekordy od 1 po nagłówku. Ostatnie testy wykonano na definicji wyrażenia regularnego z [analiza.py](analiza.py), z odczytem definicji przez AST. Linia `Run ./build.sh from the repository root` również pasuje do wzorca. Obecny krok normalizacji wylicza ją względem katalogu skilla, więc jawna baza komendy może dać inny plik.

## Sprawdzone konteksty z pełnego pliku próby

| Repozytorium i linie skilli | Ocena wzmianki i powiązania |
|---|---|
| `demark-pro/skills`, `skills/effector-ecosystem/SKILL.md:51` i `skills/effector-fsd/SKILL.md:23` | `SSR/Next.js` i `Effector/Farfetched/React/Next.js` opisują technologie. To dwa trafienia w dwóch skillach, które składają się na jedną pozycję `Next.js` w rankingu w obu wariantach. Po ocenie kontekstu ta pozycja wypada z powtórzonych nazw plików. |
| `johnzablocki/agent-configs`, `test-runner/SKILL.md:31` i `talent-factory/dotfiles`, `agents/claude/skills/professional-commit-workflow/SKILL.md:29,53` | `React/Node.js` w kontekście Jesta oraz narzędzi npm, ESLint i Prettier oznacza stos technologiczny. |
| `flourine95/cosplay`, `.kiro/skills/context7-mcp/SKILL.md:38` | `/vercel/next.js` jest przykładowym identyfikatorem biblioteki Context7. Sama obecność ukośników daje tu mylny sygnał ścieżki. |
| `patricio0312rev/skillset`, `templates/foundation/monorepo-setup/SKILL.md:417,424` | W zapisie `"./next": "./next.js"` wyrażenie `./next.js` jest celem pliku w przykładowej konfiguracji. Nagłówek przykładu wskazuje `packages/eslint-config/package.json`, więc ścieżka w przykładzie odnosi się do katalogu pakietu. Ekstraktor rozwiązał ją względem katalogu skilla. Zestawienie z technologicznymi wzmiankami `Next.js` pokazuje ryzyko globalnej klasyfikacji po basename. |
| `HuynhLy230296/cursor-agent`, `.cursor/skills/create-ticket/SKILL.md:483` i `.cursor/skills/verify-ui/SKILL.md:54` | Cel obu linków to `.cursor/terminology-reference.md`. Pierwszy skill poleca udokumentować tłumaczenie, drugi sprawdzić istniejące wpisy. To wspólny cel dokumentu i para ról zapis–odczyt. W każdej z tych linii ekstraktor osobno wykrył etykietę i cel tego samego linku. |
| `j0hanz/agent-cast-plugin`, `skills/agentcast-audit/SKILL.md:12` i `skills/agentcast-debug/SKILL.md:13` | Linki prowadzą do `skills/agentcast-mcp/SKILL.md`, ścieżki odnotowanej również w `wszystkie_skille.csv`. To wspólny cel i wzmianki wskazujące powiązany skill. Dwie cytowane linie nie dają dowodu zapisu. |

Dowody można odszukać po repozytorium, polach `skill` i `linia` w `odwolania.csv`. Przykładowa weryfikacja dwóch wystąpień tworzących pierwszą pozycję tabeli, z katalogu głównego repozytorium:

```powershell
rg -ai '^demark-pro/skills,[^,]*,[0-9]+,[0-9]+,[0-9]+,Next\.js,' shared-files-big-sample/wyniki-50k/odwolania.csv
rg '^demark-pro/skills,.*Next\.js' shared-files-big-sample/wyniki-50k/ranking.csv
```

## Proponowana jednostka klasyfikacji

1. **Wzmianka.** Zapisać typ bytu `plik`, `wzorzec_pliku`, `technologia`, `symbol_kodu`, `inny` lub `niejasne`. Zachować oryginalny zapis, nazwę pliku, repozytorium, ścieżkę skilla, linię i uzasadnienie. Rolę oznaczać osobno, np. spis, przykład, odczyt, wykonanie, zapis, deklarowana zależność lub brak rozstrzygnięcia. Wzmianka o zapisie opisuje treść instrukcji.
2. **Powtórzona nazwa.** Zliczać tę samą dokładną nazwę tylko raz na skill, po ocenie kontekstów. Do zgodności nazwy wymagane są dwie jednostki danego wariantu z co najmniej jedną wzmianką o pliku. Zachować wielkość liter. Dwa trafienia w tej samej linii lub dwie kopie tej samej treści mają różne znaczenie w obu wariantach.
3. **Tożsamość zasobu.** Rozróżnić zgodną nazwę z nieznanym celem, zgodną ścieżkę rozstrzygniętą w tym samym zakresie, różne rozstrzygnięte cele i plik potwierdzony w odpowiedniej rewizji. Rozstrzygnięcie powinno uwzględniać bazę wykonania lub dokumentu. Wpis w `artifact_siblings` jest dodatkową przesłanką przy podanym pokryciu. Zachować odrębne stany dla braku danych i braku dopasowania w dostępnej części.

Ocena raz jest uzasadniona dla identycznej treści i tej samej pozycji wzmianki. W praktyce można użyć klucza z rzeczywistego hasha tekstu, linii oraz zakresu znaków, z kontrolą zgłoszonych 12 niezgodności Git blob SHA. Przy scalonych treściach nadal trzeba rozwiązać ścieżkę osobno dla każdego położenia kopii. Dla różnych treści ten sam basename może oznaczać plik, technologię albo symbol. Każda ocena grupy nazw powinna zachować wkład poszczególnych skilli.

## Rodzaj repozytorium

Proponowana klasyfikacja jest niezależna od liczby wspólnych nazw. Pierwsza etykieta opisuje repozytorium, druga związek badanych skilli z jego zawartością. Na pierwszej osi przydatne są projekt, biblioteka skilli lub szablonów, repozytorium mieszane, benchmark lub materiały edukacyjne oraz przypadek nierozstrzygnięty. Na drugiej osi rozróżniamy rozwój własnego projektu, użycie jego produktu, pracę w projektach zewnętrznych oraz przypadek nierozstrzygnięty. Źródła dowodowe to README, drzewo, manifesty i treści co najmniej dwóch skilli. Przypisać rewizję i pewność dowodów.

Poniższe pięć repozytoriów znajduje się zarazem w próbce 50k i w [kwalifikacji pilotażu](../pilot-gitskills/dane/kwalifikacja.csv). Etykiety opierają się na zapisanych tam dowodach. Kody i warunki kwalifikacji pozostają do uzgodnienia.

| Repozytorium | Ocena robocza | Dowód i ograniczenie |
|---|---|---|
| `SebastianWebdev/procwire-rust` | Projekt, rozwój własnego projektu | Klient Rust, skille API oraz protokołu. Oba sprawdzone bloby są zgodne z GitSkills. |
| `Cuncis/wedding-invitation` | Projekt, skille analizują własną aplikację | Aplikacja Laravel. Dwie ścieżki i jedna treść, istotne przy wyborze kryterium kwalifikacji. |
| `chattocorp/chatto` | Projekt, rozwój własnego projektu | Aplikacja czatu, skille inwentaryzacji architektury i przeglądu wydań. Przykładowy skill architektury zmieniał się. |
| `frankxai/claude-code-oracle-skills` | Biblioteka skilli i wtyczek, użycie zewnętrzne | README przedstawia marketplace Oracle i wzmiankuje przeniesienie projektu. |
| `ansible-community/ai-forge` | Mieszane | Marketplace Ansible i co najmniej dwa skille do obsługi PR własnego repozytorium. |

Dodatkowo w samej próbce 50k `ydchen0806/skill-economy-benchmark` jest silnym kandydatem do kategorii **benchmark**. W `wszystkie_skille.csv` współwystępują skille główne `.claude/skills/skillsbench/SKILL.md` oraz skille osadzone w `dataset/<zadanie>/environment/skills/` i `tasks-no-skills/<zadanie>/environment/skills/`. To uzasadnia osobne oznaczenie skilli środowisk testowych. Etykieta projektu wymaga jeszcze potwierdzenia na podstawie README i drzewa rewizji.

## Kolejny przebieg na próbce

- Zachować trzy miary A/B/C z pilotażu i oba warianty skilli. Podawać surowe liczniki i mianowniki. Zestawić wyniki dla wspólnej nazwy pliku, zgodnego celu ścieżki oraz przypadków z jawnym zapisem w co najmniej jednym skillu. W grupie zapisu odróżnić zapis–zapis od zapis–odczyt i od zapisu ze wzmianką o nieznanej roli.
- Zacząć od kandydatów z `ranking.csv` i dołączyć konteksty z `odwolania.csv` oraz `odrzucone-technologie.csv`. Dla miary B potrzebne są również pojedyncze nazwy w repozytorium, bo wchodzą do mianownika. W pierwszej kolejności użyć jasnych sygnałów składniowych i zgodności z dostępnymi ścieżkami. AI ocenia przypadki wieloznaczne na fragmencie zawierającym nagłówek i sąsiednie linie, jeśli dostępna jest treść źródłowa. Zapisać wersję reguł i cache ocen identycznych wzmianek.
- Przegląd trafności wykonać osobno na losowych wykryciach i odrzuconych zapisach, z nadpróbkowaniem przypadków wieloznacznych i wagami przy szacowaniu populacji. Do oceny przeoczeń trzeba wylosować pełne skille i oznaczyć w nich wzmianki niezależnie od ekstraktora. Do oceny trafności powiązań wylosować również faktyczne grupy repozytorium–nazwa z co najmniej dwiema jednostkami i przejrzeć po obu stronach dowody na cel. Rozbieżności ocen rozstrzygać przed skalowaniem.

Rekomendowany wynik główny to powtórzona nazwa po potwierdzeniu, że w różnych skillach mowa o pliku. Wspólny cel ścieżki i jawna operacja to dwa dodatkowe wyniki. Przed kolejnym przebiegiem trzeba uzgodnić traktowanie repozytoriów mieszanych i skilli do użytkowania własnego produktu. Proponowany punkt wyjścia to raportowanie tych grup osobno, z wynikiem głównym dla skilli wspierających rozwój własnego projektu.

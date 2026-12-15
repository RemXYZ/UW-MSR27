# Wstępna kwalifikacja 20 repozytoriów pilotażu

Wyniki są w `dane/kwalifikacja.csv`: dla każdego kandydata podano decyzję, powód, przykładowe ścieżki skilli z GitSkills, sprawdzony commit GitHub oraz ograniczenia. To wstępna kwalifikacja wykonana przez asystenta AI, do przeglądu i uzgodnienia przez badaczkę — nie należy jej traktować jako niezależnej podwójnej oceny.

## Zasady

Przyjmujemy repozytoria zawierające własny projekt oraz co najmniej dwa wystąpienia skilli wspierających pracę nad nim. Identyczne treści w różnych ścieżkach zachowujemy, zgodnie z obecnym opisem metodologii. Odrzucamy katalogi skilli i biblioteki szablonów dla innych projektów; w niejasnych przypadkach nie wymuszamy decyzji. Brak README lub obecnej dostępności GitHub sam w sobie nie jest podstawą odrzucenia. Ocena celu repozytorium i związku skilli z projektem nie polega na porównywaniu wyników redundancji, ale przegląd nie był zaślepiony: wcześniej dostępne były materiały pilotażu i wyniki analizy.

## Wyniki

| Decyzja | Liczba | Repozytoria |
|---|---:|---|
| Wstępnie przyjąć | 5 | GinoCanessa/dotnet-fhir-packages; Ikki-Group/erp; SebastianWebdev/procwire-rust; Cuncis/wedding-invitation; chattocorp/chatto |
| Wstępnie odrzucić | 8 | pensarai/skills; PulsarMoney/pulsar-skills; frankxai/claude-code-oracle-skills; nimbalyst/skills; weisberg/dotclaude; jaksa76/agentize; Kaakati/rails-enterprise-dev; lbouriez/Squad-Templates |
| Niejasne | 7 | zhaoyan42/pets-shop; dial9-rs/dial9; SuuTTT/autosota-lite; pachca/openapi; utexasscott/claude-assistant; ansible-community/ai-forge; cano721/ai-harness |

## Co wymaga decyzji metodologicznej

- **Identyczne kopie:** `Cuncis/wedding-invitation` ma dwa wystąpienia pod różnymi ścieżkami, ale tylko jedną treść. Wstępne przyjęcie stosuje zasadę zachowania kopii. Jeżeli „co najmniej dwa skille” ma oznaczać dwie różne treści lub funkcje, należy je zmienić.
- **Katalog z własnymi skillami developerskimi:** `ansible-community/ai-forge` przede wszystkim udostępnia skille innym, ale ma też co najmniej dwa skille związane z PR tego repozytorium. `jaksa76/agentize` również ma elementy do pracy nad własnym repozytorium; jego wstępne odrzucenie wymaga potwierdzenia reguły dla projektów mieszanych. `cano721/ai-harness` łączy własny produkt z dużymi pakietami skilli dla innych projektów.
- **Skille użytkowania produktu:** `dial9-rs/dial9` i `pachca/openapi` mają własny produkt, lecz badane skille służą przede wszystkim korzystaniu z niego. Warto ustalić, czy „wspierają własny projekt” oznacza także użytkowanie produktu, czy wyłącznie pracę nad jego rozwojem.
- **Niedostępność lub brak dowodów:** `SuuTTT/autosota-lite` zwracał błąd 404 w API GitHub; `zhaoyan42/pets-shop` i `Ikki-Group/erp` nie miały głównego README.md. Brak dostępu nie dowodzi, że projekt nie istnieje.

# Próbka GitSkills dla SkillOps

Dane w dane-dla-rema.json pochodzą ze snapshotu GitSkills ebab17454a7c236f8f26b183567f1a126f42e3f8.
repositories zawiera każde wylosowane repozytorium i wszystkie jego wystąpienia (repozytorium, path, file_sha).
contents jest słownikiem file_sha -> oryginalny tekst i metadane. Połączenie wykonuje się po file_sha;
identyczne pliki pod różnymi ścieżkami pozostają osobnymi wystąpieniami. Porównywać skille tylko w tym samym repozytorium.

To format wymiany, nie jest bezpośrednio gotowym manifestem SkillOps. Obecny SkillOps ogranicza
library do trzech stałych nazw i wymaga commitów repozytoriów upstream; danych GitSkills nie wolno
przedstawiać jako snapshotu konkretnego commitu GitHub. Trzeba dodać importer danych GitSkills i
dynamiczne biblioteki: jedno repozytorium = jedna biblioteka. Zachować ścieżki, hashe i wystąpienia.
Nie pobierano plików pomocniczych ani repozytoriów GitHub. Liczby ścieżek obejmują cały
zakres artifacts, nie tylko dokładnie SKILL.md. Repozytoria nie zostały jeszcze zakwalifikowane
według reguł Stencla. Puste treści lub wątpliwości co do oryginalnych bajtów są oznaczone w JSON.

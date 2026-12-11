# Losowanie pilotażu — co zachować

**Ziarno (seed): `msr-pilot-2026-12-05`**

Zbiór: `mvaccargiu/gitskills`, wersja
`ebab17454a7c236f8f26b183567f1a126f42e3f8`.
Repozytoria losowano w warstwach według liczby ścieżek artefaktów,
nie według liczby różnych treści. Warstwy i liczby kandydatów:
2–5: 5; 6–15: 5; 16–30: 5; 31–50: 3; 51–100: 2.

Algorytm: w każdej warstwie uporządkowano repozytoria rosnąco według
SHA-256 ciągu UTF-8 `seed + znak NUL + repo_full_name`, a następnie wybrano
pierwsze wymagane repozytoria. Szczegóły, liczebności warstw oraz SHA-256
wejściowej listy są w `dane/losowanie.json`. Pełna lista wylosowanych kandydatów
jest w `dane/wylosowane.csv` i `dane/lista_repozytoriow.csv`.

Do odtworzenia wyniku nie wystarcza sam seed. W przyszłej paczce badawczej
zachowaj też:

- `dane/losowanie.json`, `skrypty/losowanie.py`, `dane/wylosowane.csv` i listę repozytoriów;
- wejściowe `skills_per_repository.csv`, którego hash zapisano w `dane/losowanie.json`,
  albo sposób odtworzenia tej listy z przypiętej wersji GitSkills;
- kod przygotowania danych, wersje zależności i instrukcję uruchomienia;
- decyzje o kwalifikacji i odrzuceniach, powody oraz kolejność zastępczych kandydatów;
- ewentualne inne seedy użyte później, np. przy losowaniu par do ręcznej oceny.

Obecna lista to kandydaci: kwalifikacja według uzgodnionych kryteriów jest do
wykonania. Szczegóły losowania znajdują się w `dane/losowanie.json`.
Przed umieszczeniem paczki na Figshare trzeba przygotować anonimową wersję.

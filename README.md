# **EN - English version**

### **Main Research Question**

**RQ:** To what extent does semantic instruction redundancy occur among skills within the same repository?

### **Supporting Research Questions**

- **RQ1:** What proportion of instructions within a repository are redundant?
- **RQ2:** To what extent do individual skills within the same repository share semantically equivalent instructions?
- **RQ3 (optional):** What is the relationship between skill metadata similarity (`name + description`) and instruction redundancy?
- **RQ4 (optional):** What is the relationship between functional skill redundancy and instruction redundancy?

### **Research Hypotheses**

- **H1:** Semantic instruction redundancy is prevalent in repositories containing multiple skills.
- **H2:** Skills share semantically equivalent instructions despite differences in their wording.
- **H3 (optional):** Skill metadata similarity positively correlates with instruction redundancy.
- **H4 (optional):** Functional skill redundancy positively correlates with instruction redundancy.

### **Methodology**

1. Select repositories from the GitSkills dataset containing at least two skills.
2. Extract atomic instructions while preserving their source skill and repository identifiers.
3. Identify semantically equivalent instructions within the same repository.
4. Calculate the proportion of redundant instructions.
5. Quantify the extent to which instructions are shared across skills.
6. Calculate the semantic similarity of name + description and examine its correlation with instruction redundancy.
7. Assess functional redundancy on a representative sample of skill pairs and examine its relationship with instruction redundancy.
8. Manually evaluate a sample of extracted instructions and redundancy detection results.


### **Ad 1. Repository selection**

- Target repositories with at least two skills supporting their own project. Exclude skill catalogs and non-operational examples; retain identical skills and impose no star threshold or upper skill-count limit.
- After a 20–30-repository pilot, fix eligibility rules and sample sizes. Randomly draw candidates within skill-count strata (2–5, 6–15, 16–50, >50); inspect README and directory structure without using redundancy scores, and analyze all eligible sampled repositories.
- Record dataset/repository versions, the random seed, sampling probabilities and exclusion reasons. Estimate redundancy per repository and use sampling weights when combining strata.


# **PL - Wersja polska**

### **Główne pytanie badawcze**

**RQ:** W jakim stopniu występuje redundancja semantyczna instrukcji w skillach należących do tego samego repozytorium?

### **Pomocnicze pytania badawcze**

- **RQ1:** Jaki odsetek instrukcji w obrębie repozytorium jest redundantny?
- **RQ2:** W jakim stopniu poszczególne skille w obrębie repozytorium współdzielą semantycznie równoważne instrukcje?
- **RQ3 (opcjonalne):** Jaka jest zależność między podobieństwem metadanych (`name + description`) skilli a redundancją ich instrukcji?
- **RQ4 (opcjonalne, na próbce):** Jaka jest zależność między redundancją funkcjonalną skilli a redundancją ich instrukcji?

### **Hipotezy badawcze**

- **H1:** Semantyczna redundancja instrukcji jest powszechna w repozytoriach zawierających wiele skilli.
- **H2:** Skille współdzielą semantycznie równoważne instrukcje pomimo różnic w ich sformułowaniu.
- **H3 (opcjonalna):** Podobieństwo metadanych skilli dodatnio koreluje z redundancją ich instrukcji.
- **H4 (opcjonalna):** Redundancja funkcjonalna skilli dodatnio koreluje z redundancją ich instrukcji.

### **Metodologia**

1. Wybór repozytoriów ze zbioru GitSkills zawierających co najmniej dwa skille.
2. Wyodrębnienie atomowych instrukcji z zachowaniem identyfikatorów źródłowych skilli i repozytoriów.
3. Identyfikacja semantycznie równoważnych instrukcji w obrębie tego samego repozytorium.
4. Obliczenie odsetka redundantnych instrukcji.
5. Określenie stopnia współdzielenia instrukcji między skillami.
6. Obliczenie podobieństwa semantycznego name + description i sprawdzenie jego korelacji z redundancją instrukcji.
7. Ocena redundancji funkcjonalnej na reprezentatywnej próbce par skilli i zbadanie jej związku z redundancją instrukcji.
8. Ręczna ocena próbki wyodrębnionych instrukcji oraz wyników wykrywania redundancji.

### **Ad 1. Dobór repozytoriów**

- Badamy repozytoria z co najmniej dwoma skillami wspierającymi własny projekt. Wykluczamy katalogi skilli i przykłady nieprzeznaczone do pracy nad projektem; zachowujemy identyczne skille i nie stosujemy progów liczby gwiazdek ani górnego limitu liczby skilli.
- Po pilotażu 20–30 repozytoriów ustalamy kryteria kwalifikacji i liczebności prób. Losujemy kandydatów w warstwach według liczby skilli (2–5, 6–15, 16–50, >50); sprawdzamy README i strukturę katalogów bez znajomości wyników redundancji, a następnie analizujemy wszystkie kwalifikujące się repozytoria z próby.
- Zapisujemy wersje danych i repozytoriów, ziarno losowania, prawdopodobieństwa doboru oraz powody wyłączeń. Redundancję szacujemy osobno dla każdego repozytorium, a przy łączeniu warstw uwzględniamy wagi doboru.

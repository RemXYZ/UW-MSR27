# Ranking prac do replikacji na GitSkills — MSR Challenge 2027

Ranking uwzględnia wartość naukową i wykonalność projektu studenckiego.

1. **[What Keeps Agent Skills from Being Reusable? Evidence from 138K SKILL.md Files](https://arxiv.org/abs/2608.08453v1)**  
   Najlepszy wybór: analiza statyczna dobrze pasuje do GitSkills, a replikacja może sprawdzić, czy wykrywane „defekty” rzeczywiście utrudniają użycie skilli. Warto zweryfikować dyskusyjne reguły i ich częstość; kod analizy trzeba uzyskać lub odtworzyć.

2. **[Latent Reuse in Agent Skills: Multi-modal Clone Detection at Ecosystem Scale](https://arxiv.org/abs/2603.22447v2)**  
   Warto sprawdzić, czy skuteczność detektora SkillReuse utrzymuje się na rzeczywistych parach z GitSkills. Dostępny kod ułatwia start, ale potrzebny jest ręcznie oznaczony benchmark oraz ograniczenie kosztu porównywania par.

3. **[From Registry to Repository: How AI Agent Skills Are Written, Adapted, and Maintained](https://arxiv.org/abs/2607.00911v2)**  
   Dobrze pasuje do badań kopiowania i adaptacji, szczególnie analizy wrażliwości wyników na dobór repozytoriów i identyfikację kopii. Pełna replikacja wymaga dodatkowego pobrania historycznych wersji plików, a podobne badania na GitSkills już istnieją.

4. **[Agent Skills: A Data-Driven Analysis of Claude Skills for Extending Large Language Model Functionality](https://arxiv.org/abs/2602.08004v1)**  
   Łatwo powtórzyć analizę długości, kategorii i redundancji, lecz sam przyrost skali daje ograniczoną nowość. GitSkills nie zawiera liczników instalacji potrzebnych do odtworzenia głównego wyniku o podaży i popycie.

5. **[How Well Do Agentic Skills Work in the Wild: Benchmarking LLM Skill Usage in Realistic Settings](https://arxiv.org/abs/2604.04323v1)**  
   Naukowo atrakcyjny eksperyment nad wyszukiwaniem skilli i skutecznością agentów, ale GitSkills dostarcza tylko korpus wejściowy. Potrzebne są dodatkowe benchmarki, środowiska wykonawcze i liczne uruchomienia modeli, więc jest to największy i najdroższy projekt.

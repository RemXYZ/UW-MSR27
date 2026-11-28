# Related work and project contributions

These five papers provide context for the GitSkills experiments in UW-MSR27 and the separate SkillOps prototype.

| Publication | Connection to the work |
| --- | --- |
| Huang et al. (2026), **SkillFusion: Towards Reliable Multi-Skill Composition for LLM Agents** | The SkillOps pilot used the 15 skill names listed in Appendix H to assemble its own pinned sample. SkillOps also implemented a candidate filter using instruction type, scope, and a fallback for uncertain cases. [arXiv](https://arxiv.org/abs/2610.15481) |
| Li et al. (2026), **Organizing, Orchestrating, and Benchmarking Agent Skills at Ecosystem Scale** (AgentSkillOS) | The capability tree motivated hierarchical instruction grouping. SkillOps implemented agglomerative clustering of instruction embeddings and searches across clusters for candidate pairs. Integration with the AgentSkillOS retrieval code is a proposed follow-up. [arXiv](https://arxiv.org/abs/2603.02176) · [Code](https://github.com/ynulihao/AgentSkillOS) |
| Dantanarayana et al. (2026), **SIGIL: Skill Compilation for Reliable and Efficient Agent Execution** | SIGIL informed the SkillOps intermediate representation, which records instruction types, recognized conditions, and source locations for static analysis and review. [arXiv](https://arxiv.org/abs/2607.27309) |
| Yan et al. (2026), **One Skill Too Many: How Co-Installed Skills Conflict in Coding Agents** | The paper provides context for assessing conflicts at runtime. SkillOps compares instructions statically, so whether a co-installed skill displaces or interferes with another skill during execution remains an open evaluation question. [arXiv](https://arxiv.org/abs/2610.11647) |
| Zhu et al. (2026), **Latent Reuse in Agent Skills: Multi-modal Clone Detection at Ecosystem Scale** (SkillReuse) | The paper provides a comparison point for the UW-MSR27 clone-screening experiment. The experiment uses MinHash and locality-sensitive hashing on full files and bodies, then checks Jaccard similarity and shorter-text coverage. [arXiv](https://arxiv.org/abs/2603.22447) · [Archived PDF](2603.22447v2.pdf) |

## What was built in UW-MSR27

- **Repository-level analysis.** Aggregated 3,797,117 GitSkills occurrences across 282,200 repositories and published the notebook, tables, and distribution plots. [Repository analysis](../gitskills-repos/README.md)
- **Clone screening.** Analyzed 13,000 distinct skill texts and retained 11,249 pairs at the configured similarity thresholds. A manual review of 40 pairs identified 14 probable modified copies and 26 pairs sharing a template or fragment while serving different tasks. The retained pairs are candidates for review. [MinHash and LSH experiment](../gitskills-lsh/README.md)
- **Semantic exploration.** Built an interactive review board for 1,000 skills and compared two preprocessing variants using MiniLM embeddings, k-means, and PCA. The domain labels are preliminary AI assessments. [Review board](../gitskills-semantic-board/README.md) · [Embedding comparison](../gitskills-pca-1000/README.md)

## What was built in the separate SkillOps prototype

SkillOps extracts source-linked instructions from `SKILL.md` with Google LangExtract and a local Ollama model. A custom adapter maps the extracted spans back to the original Markdown. The prototype groups instructions, proposes likely redundancies or conflicts using rules and natural language inference, and presents the source evidence for human review. The five publications above informed design choices and evaluation questions. [LangExtract source](https://github.com/google/langextract)

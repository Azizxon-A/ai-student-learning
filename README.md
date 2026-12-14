# Tutor or Shortcut? How AI Tools Affect Student Learning

**Mini Project #2 · AI course · Ajou University in Tashkent · Team CrewX**

![Title slide](figures/title_slide-01.png)

## Team

| Name | Student ID |
|---|---|
| Aziz Abduraxmanov | 202390246 |
| Nodir Rustamov | 202390234 |
| Ahmed Helmi | 202390237 |

## Research question

How does the way students use generative AI (as a **tutor** or as a **shortcut**) relate to their learning, confidence and dependence on AI?

## Key findings from the evidence

- AI use among students is almost universal: in UK surveys it grew from 66% (2024) to 92% (2025) and 95% (2026) (HEPI).
- Students mostly use AI to explain concepts (81%) and summarise sources (69%), and 47% often notice AI "hallucinating" (YouGov, 2025).
- **Practice is not learning:** students who practised with plain ChatGPT scored 48% higher in practice but 17% lower on the exam without AI. A tutor-style AI that gave hints instead of answers caused no learning loss (Bastani et al., 2025).
- A well-designed AI tutor roughly doubled learning gains compared with an active-learning class (Kestin et al., 2025).

![Practice vs exam](figures/practice_vs_exam-05.png)

**Conclusion:** the question is not *whether* students use AI, but *how*. Used as a tutor, AI supports learning; used as a shortcut, it can harm it.

## Repository structure

```
presentation/   slides (.pptx and .pdf), speaker notes inside the .pptx
report/         written report (.docx and .pdf)
analysis/       analyze_survey.py: Python script for analysing a student survey (Google Forms CSV)
figures/        charts and slide previews used in this README
```

## Running the analysis script

```bash
pip install pandas numpy scipy matplotlib
python analysis/analyze_survey.py responses.csv
```

The script reads a Google Forms CSV export and writes `results/summary.txt` and six charts: descriptive statistics, a binomial test, a Mann–Whitney U test, Spearman correlations and Cronbach's alpha.

## References

- Bastani, H., et al. (2025). Generative AI without guardrails can harm learning: Evidence from high school mathematics. *PNAS*, 122(26), e2422633122.
- Digital Education Council (2024). *Global AI Student Survey 2024*.
- Freeman, J. (2025). *Student Generative AI Survey 2025* (HEPI Policy Note 61).
- Kestin, G., et al. (2025). AI tutoring outperforms in-class active learning. *Scientific Reports*, 15, 17458.
- Kosmyna, N., et al. (2025). Your brain on ChatGPT. arXiv:2506.08872.
- Stephenson, R., & Armstrong, C. (2026). *Student Generative AI Survey 2026* (HEPI Report 199).
- YouGov (2025). How are UK students really using AI?

## Use of generative AI

Claude (Anthropic) helped draft the slide text, the report and the analysis script. The team reviewed all content and checked every cited figure against its original source.

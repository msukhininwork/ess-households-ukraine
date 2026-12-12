# Who lives with whom in Ukraine: ESS 2022 vs 2024

Bonus task (Sociology, KSE): "Back to the ESS snapshots". In February 2022 (ESS Round 10) 14% of adults in Ukraine lived alone,
21% in couples without children, 33% in couples with children, 10% were single parents and 19% lived with parents.
What does the next snapshot, ESS Round 11 (2024), show?

| File | What it is |
|---|---|
| `MY_FORECAST.md` | My own forecast, written and committed first, not edited afterwards |
| `analysis.py` | Household types, loneliness, R10 vs R11, by gender and age, figures |
| `results/` | Tables (CSV) and figures (PNG) |
| `AI_log.md` | AI-use log |

## Data
European Social Survey, Ukraine (ess.sikt.no, free registration). Note: the integrated ESS Round 10 file (ESS10e03_3) contains no Ukrainian respondents, so the February 2022 figures are taken from the lecture slide, and ESS Round 6 (2012) serves as the earlier snapshot computed with the same method. Microdata are not in this repository
(ESS conditions of use). Put the files in `data/` and run:

```bash
pip install -r requirements.txt
python analysis.py --data data/<ESS6 file> data/<ESS11 file>
```

## Method
- **Household type** of each respondent from the household grid (`hhmmb`, `rshipa2`…: 1 partner, 2 son/daughter, 3 parent),
  in this order: lives alone; couple with children; couple without children; single parent; with parents; other.
  "Children" are sons or daughters of any age (`--child-max-age 17` gives the under-18 version).
- **Loneliness**: `fltlnl`, felt lonely in the past week at least some / most of the time.
- Weighted shares (`anweight`), 95% intervals from the Kish effective sample size (clustering ignored, so slightly too narrow).

## Limitations
- The ESS samples people living in government-controlled Ukraine. Refugees abroad (mostly women and children) and people
  in occupied territories are not in the 2024 sample, so it shows who stayed, not the whole population of 2022.
- Men mobilised into the army are not interviewed at home, which changes the composition of the 2024 sample.

_Results: to be added after running on the real ESS files._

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
- The 2022 baseline from the lecture slide is not reproducible from the public ESS10 file; the same-method comparison is 2013 vs 2024, so it covers more than the war.
- Territory: the 2013 sample includes Donetsk and Luhansk oblasts and Crimea (regions UA21, UA22, UA44 in the ESS6 codebook); the 2024 sample has none of them. Dropping them from 2013 (`results/same_territory/`) changes the 2013 shares by less than 1 pp (lives alone 7.3%, couple with children 37.9%, single parent 11.2%, lonely most or all of the time 20.8%), so the conclusions hold.
- Person-level shares: a large household is counted once per respondent, not once per household.
- Loneliness was measured once before the war (2013) and once during it (2024); the change cannot be attributed to the war alone.
- The ESS samples people living in government-controlled Ukraine. Refugees abroad (mostly women and children) and people
  in occupied territories are not in the 2024 sample, so it shows who stayed, not the whole population of 2022.
- Men mobilised into the army are not interviewed at home, which changes the composition of the 2024 sample.

## Results

ESS Round 6 (Ukraine fieldwork July–August 2013, n = 2,177) and ESS Round 11 (2024, n = 2,639), weighted (`anweight`).

| Household type | ESS6, 2013 | Lecture slide, Feb 2022 | ESS11, 2024 | Change 2013→2024 (95% CI) |
|---|---|---|---|---|
| Lives alone | 7.5% | 14% | 15.6% | **+8.2 pp** (+6.1 … +10.2) |
| Couple without children | 22.8% | 21% | 29.3% | **+6.4 pp** (+3.6 … +9.2) |
| Couple with children | 37.4% | 33% | 26.3% | **−11.1 pp** (−14.1 … −8.1) |
| Single parent | 12.1% | 10% | 12.5% | +0.5 pp (−1.6 … +2.6), n.s. |
| With parents | 18.6% | 19% | 12.8% | **−5.8 pp** (−8.1 … −3.4) |
| Other | 1.6% | – | 3.5% | +1.8 pp (+0.8 … +2.8) |

| Loneliness (felt lonely in the past week) | ESS6, 2013 | ESS11, 2024 |
|---|---|---|
| At least some of the time | 52.8% | 43.2% |
| Most or all of the time | 20.1% | 15.9% |

- **Living alone doubled**, and it rose in every age group (15–34: 2.6% → 7.6%; 35–59: 4.8% → 11.5%; 60+: 19.6% → 26.6%), so it is not only population ageing.
- **Couples with children fell** in every age group (35–59: 52.6% → 38.7%), while couples without children grew. Mean household size fell from 3.26 to 2.79.
- **Single parents** stayed at about 12% overall; they are mostly women (19.1% → 17.8% of women vs about 3.5% of men).
- **Living with parents fell** mostly among men (26.8% → 17.8%); among 15–34-year-olds it barely changed (44.3% → 41.1%), so the overall drop mostly reflects fewer young adults in the sample.
- **Loneliness did not rise**: in 2024 fewer people reported feeling lonely than in 2013, in every household type (living alone: 42.1% → 34.4% most or all of the time).

The February 2022 values from the lecture slide could not be reproduced: the integrated ESS Round 10 file has no Ukrainian respondents, and the slide's definitions are unknown. They are shown as a reference only; the comparison above uses ESS6 and ESS11 computed with the same code. ESS Round 10 had no loneliness question.

![Household types](results/figures/fig1_household_types.png)
![By gender](results/figures/fig2_by_gender.png)

## My forecast vs the results

| | My forecast (verbatim) | Result | Match? |
|---|---|---|---|
| Lives alone | «менша бо економіка заствляє нас орендувати житло разом» | 14% (slide 2022) → 15.6% (2024); 7.5% in 2013 | **No**: it grew |
| Couples with children | «менше на 5%» | 33% (slide) → 26.3%; 37.4% → 26.3% since 2013 | **Direction right**; the fall was larger (7–11 pp) |
| Single parents | «більше, бо багато віськових + мами з дітсься вихжають за кордон» | 10% (slide) → 12.5%; but 12.1% in 2013 | **Unclear**: higher than the slide, unchanged against the same-method 2013 value |
| With parents | «більше, діти виїхали з прифтонових» | 19% (slide) → 12.8% | **No**: it fell |
| Loneliness | «більше, бо стрес через віцну» | most or all of the time 20.1% (2013) → 15.9% (2024) | **No** against 2013; no 2022 measure exists |

**What I take from this:** _TODO (Mykola, 3–4 sentences in your own words)._

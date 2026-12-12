# AI-use log

## 1. Tool, tier, date
| Tool | Tier | Date | Used for |
|---|---|---|---|
| Claude (Claude Code, cloud session on claude.ai) | Paid Claude plan | 2026-12-12 | Questions for my forecast, saving it verbatim, repo setup, `analysis.py`, README, explaining the data and the methods, this log |

## 2. How `MY_FORECAST.md` was made
Claude asked five neutral questions (one per household type and loneliness: more, less or the same in 2024, and why).
I answered in the chat before seeing any data; Claude saved my answers word for word (typos and a stray "ґ" included)
as the first commit. The file has not been edited since.

## 3. Prompts (verbatim, in order)
1. [attached: screenshot of the lecture slide "Back to the ESS snapshots"] «ми це робили тут?»
2. «давай зробимо за правилами курсу»
3. [pasted Claude's five questions back without answers]
4. «1) менша бо економіка заствляє нас орендувати житло разом 2) менше на 5% 3) більше, бо багато віськових + мами з дітсься вихжають за кордон 4) більше, діти виїхали з прифтонових 5) більше, бо стрес через віцну ґ»
5. «сам викачай дані з сайту / є репа»
6. «пиши код поки качаю»
7. [uploaded ESS10e03_3.zip and ESS11e04_2.zip, no text]
8. [uploaded ESS6e02_7.zip, no text]
9. «розкажи мені за дані»
10. «зрозуміло, навчи мене соціологічним прийомам які ти викостав на цей проджект / загалом з чого порекоменудєш та чим закінчувати який гайд»
11. «супер, у мене питань нема / запиши ai log та напиши повідленя Бріку»

## 4. What I did with the output, and why
| Output | What happened | Why |
|---|---|---|
| Refusal to answer the forecast questions for me | Accepted; I wrote my own answers | The forecast must be mine and written before the data |
| Download of ESS data | Claude could not do it (ESS site blocked from its environment; download needs my login); I downloaded the files | Data access requires my own registration |
| `analysis.py` | Written by Claude, tested on synthetic data (not committed), then run on the real ESS files | Covers household types, loneliness, gender and age breakdowns, significance of changes |
| ESS Round 10 as the 2022 baseline | Dropped: the integrated ESS10 file has no Ukrainian respondents. I downloaded ESS Round 6 instead, so 2013 and 2024 are computed with the same code; the slide's 2022 values are shown only as a reference | A comparison with numbers of unknown definition would not be honest |
| Territory check | Claude found that the 2013 sample includes Donetsk, Luhansk and Crimea and the 2024 sample does not; the results were re-run without them (`results/same_territory/`) | To make sure the change is not just a different territory |
| README results and the forecast table | Written by Claude; numbers copied from `results/*.csv`, not typed by hand. I did not edit them | To avoid transcription errors |
| Explanation of the data (prompt 9) | Used to understand what the ESS measures, how household type is derived, why weights matter and who is missing from the sample (refugees, the military, Donetsk, Luhansk, Crimea) | So that I can explain the limitations myself |
| Methods guide (prompt 10) | Used for learning: forecast before data, operationalisation, codebook checks, weights, confidence intervals, comparability, composition effects, age-period-cohort, control groups, back-casting, robustness, coverage, reproducibility | To apply the same steps in the next projects |

## 5. Claims checked against a named source
1. **Claim (Claude):** the integrated ESS Round 10 file contains no Ukrainian respondents. **Source:** ESS Round 10 integrated file, edition 3.3 (`ESS10e03_3.dta`, Sikt). **Result:** correct; the file has 22 countries and no rows with `cntry = UA`.
2. **Claim (Claude's code):** `rshipa` codes 1 = partner, 2 = son/daughter, 3 = parent; `fltlnl` 1–4 from "none or almost none" to "all or almost all of the time". **Source:** value labels in `ESS11e04_2.dta` (ESS Round 11, edition 4.2). **Result:** correct.
3. **Claim (Claude):** the 2013 Ukrainian sample includes Donetsk, Luhansk and Crimea, the 2024 sample does not. **Source:** ESS6 codebook (`ESS6e02_7 codebook.html`): UA21 Донецька, UA22 Луганська, UA44 Автономна Республіка Крим; region frequencies in both files. **Result:** correct.
All three checks were made by Claude in the session, against the named files; I did not repeat them myself.

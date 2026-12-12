# AI-use log

## 1. Tool, tier, date
| Tool | Tier | Date | Used for |
|---|---|---|---|
| Claude (Claude Code, cloud session on claude.ai) | Paid Claude plan | 2026-12-12 | Questions for my forecast, saving it verbatim, repo setup, `analysis.py`, README, this log |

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

## 4. What I did with the output, and why
| Output | What happened | Why |
|---|---|---|
| Refusal to answer the forecast questions for me | Accepted; I wrote my own answers | The forecast must be mine and written before the data |
| Download of ESS data | Claude could not do it (ESS site blocked from its environment; download needs my login); I downloaded the files | Data access requires my own registration |
| `analysis.py` | Written by Claude, first tested on synthetic data (not committed) | [ADD after the real run] |

## 5. Claim checked against a named source
[ADD after the real run]

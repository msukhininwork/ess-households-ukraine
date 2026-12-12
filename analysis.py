"""Who lives with whom in Ukraine: ESS Round 10 (Jan-Feb 2022) vs Round 11 (2024).

Usage
-----
    python analysis.py --r10 data/ESS10.dta --r11 data/ESS11.dta [--country UA]

One file may hold both rounds (pass it twice); the round is taken from `essround`
when present. Formats: .dta, .sav, .csv, .parquet. Microdata stay in `data/`,
which is git-ignored (ESS conditions of use).

Household type of the respondent (person-level shares, weighted), from the
household grid: `hhmmb` (people in household) and `rshipa2`-`rshipa24`
(relationship of each other member to the respondent):
    1 partner, 2 son/daughter, 3 parent, 4 brother/sister,
    5 other relative, 6 other non-relative.

Rules, applied in this order:
    lives alone               hhmmb == 1
    couple with children      partner and child in the household
    couple without children   partner, no child
    single parent             child, no partner
    with parents              parent, no partner and no child
    other                     everyone else (siblings, other relatives, non-relatives)

"Child" means a son or daughter of any age; `--child-max-age 17` restricts it to
children under 18 when birth years (`yrbrn2`...) are present.

Loneliness: `fltlnl` ("felt lonely, how often in the past week", 1 none or almost
none of the time ... 4 all or almost all of the time).

Uncertainty: 95% intervals use the Kish effective sample size of the weights,
which ignores clustering, so they are slightly too narrow.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

TYPES = ["lives alone", "couple without children", "couple with children",
         "single parent", "with parents", "other"]
SLIDE_2022 = {"lives alone": 14, "couple without children": 21, "couple with children": 33,
              "single parent": 10, "with parents": 19}  # lecture slide, Feb 2022
MAXGRID = 24
C_R10, C_R11 = "#9dc8f7", "#1757ac"  # sequential blue: earlier = lighter
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"


# ----------------------------------------------------------------------------- io
def read_any(path: Path) -> pd.DataFrame:
    suf = path.suffix.lower()
    if suf == ".dta":
        return pd.read_stata(path, convert_categoricals=False)
    if suf in (".sav", ".zsav"):
        import pyreadstat
        return pyreadstat.read_sav(str(path), apply_value_formats=False)[0]
    if suf == ".csv":
        return pd.read_csv(path, low_memory=False)
    if suf == ".parquet":
        return pd.read_parquet(path)
    sys.exit(f"Unsupported file type: {suf}")


def load(path: Path, rnd: int, country: str) -> pd.DataFrame:
    df = read_any(path)
    df.columns = [c.lower() for c in df.columns]
    if "essround" in df.columns and df["essround"].nunique() > 1:
        df = df[pd.to_numeric(df["essround"], errors="coerce") == rnd]
    if "cntry" in df.columns:
        df = df[df["cntry"].astype(str).str.strip().str.upper() == country.upper()]
    if df.empty:
        sys.exit(f"No rows for country {country} in round {rnd} ({path.name}).")
    df = df.copy()
    df["round"] = rnd
    return df


# ----------------------------------------------------------------------- recoding
def num(df: pd.DataFrame, col: str) -> pd.Series:
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index)
    return pd.to_numeric(df[col], errors="coerce")


def survey_year(df: pd.DataFrame, rnd: int) -> pd.Series:
    for c in ("inwyys", "inwyye", "inwyr"):
        if c in df.columns:
            y = num(df, c).where(lambda x: x.between(2000, 2030))
            if y.notna().any():
                return y.fillna(y.median())
    return pd.Series({10: 2022, 11: 2024}.get(rnd, np.nan), index=df.index, dtype=float)


def household_type(df: pd.DataFrame, rnd: int, child_max_age: int | None) -> pd.DataFrame:
    hh = num(df, "hhmmb").where(lambda x: x.between(1, 40))
    rel = pd.DataFrame({k: num(df, f"rshipa{k}") for k in range(2, MAXGRID + 1)
                        if f"rshipa{k}" in df.columns}, index=df.index)
    rel = rel.where(rel.isin([1, 2, 3, 4, 5, 6]))  # 66/77/88/99 -> missing
    if rel.empty:
        sys.exit("Household grid variables rshipa2... not found. Check the file.")

    is_child = rel == 2
    if child_max_age is not None:
        year = survey_year(df, rnd)
        ages = pd.DataFrame({k: year - num(df, f"yrbrn{k}").where(lambda x: x.between(1890, 2030))
                             for k in rel.columns}, index=df.index)
        is_child = is_child & (ages <= child_max_age)
        # a son/daughter with unknown age is not counted as a young child
    partner = (rel == 1).any(axis=1)
    child = is_child.any(axis=1)
    parent = (rel == 3).any(axis=1)
    listed = rel.notna().sum(axis=1)

    t = pd.Series("other", index=df.index, dtype=object)
    t[~partner & child] = "single parent"
    t[~partner & ~child & parent] = "with parents"
    t[partner & ~child] = "couple without children"
    t[partner & child] = "couple with children"
    t[hh == 1] = "lives alone"
    # household size known but nobody in the grid answered -> unknown
    t[hh.isna() | ((hh > 1) & (listed == 0))] = np.nan

    out = pd.DataFrame(index=df.index)
    out["round"] = rnd
    out["hhtype"] = t
    out["hhmmb"] = hh
    lon = num(df, "fltlnl").where(lambda x: x.between(1, 4))
    out["lonely_some"] = np.where(lon.notna(), (lon >= 2).astype(float), np.nan)
    out["lonely_most"] = np.where(lon.notna(), (lon >= 3).astype(float), np.nan)
    g = num(df, "gndr")
    out["gender"] = g.map({1: "men", 2: "women"})
    age = num(df, "agea").where(lambda x: x.between(14, 110))
    out["age"] = age
    out["agegroup"] = pd.cut(age, [14, 34, 59, 120], labels=["15-34", "35-59", "60+"])
    w = None
    for c in ("anweight", "pspwght", "dweight"):
        if c in df.columns and num(df, c).gt(0).any():
            w = num(df, c)
            out.attrs["weight"] = c
            break
    out["w"] = (w if w is not None else pd.Series(1.0, index=df.index)).where(lambda x: x > 0).fillna(0)
    return out


# ------------------------------------------------------------------------ helpers
def wshare(ind: pd.Series, w: pd.Series) -> tuple[float, float, int]:
    m = ind.notna() & (w > 0)
    if not m.any():
        return np.nan, np.nan, 0
    x, ww = ind[m].astype(float), w[m]
    p = float(np.average(x, weights=ww))
    neff = ww.sum() ** 2 / (ww ** 2).sum()
    return p, float(np.sqrt(p * (1 - p) / neff)), int(m.sum())


def shares(d: pd.DataFrame, by: list[str] | None = None) -> pd.DataFrame:
    rows = []
    groups = d.groupby(by, observed=True) if by else [((), d)]
    for key, g in groups:
        key = key if isinstance(key, tuple) else (key,)
        g = g[g["hhtype"].notna()]
        for t in TYPES:
            p, se, n = wshare((g["hhtype"] == t).astype(float), g["w"])
            rows.append(dict(zip(by or [], key)) | {"type": t, "share": p, "se": se, "n": n})
    return pd.DataFrame(rows)


def compare(s: pd.DataFrame, by: list[str] | None = None) -> pd.DataFrame:
    keys = (by or []) + ["type"]
    a = s[s["round"] == 10].set_index(keys)
    b = s[s["round"] == 11].set_index(keys)
    c = pd.DataFrame({"r10": a["share"], "r11": b["share"], "n_r10": a["n"], "n_r11": b["n"]})
    se = np.sqrt(a["se"] ** 2 + b["se"] ** 2)
    c["change_pp"] = 100 * (c["r11"] - c["r10"])
    c["ci95_low_pp"] = c["change_pp"] - 196 * se
    c["ci95_high_pp"] = c["change_pp"] + 196 * se
    c["significant_5pct"] = (c["ci95_low_pp"] > 0) | (c["ci95_high_pp"] < 0)
    return c.reset_index()


# ------------------------------------------------------------------------ figures
def style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(TEXT2)
    ax.tick_params(colors=TEXT2, labelsize=9)
    ax.set_axisbelow(True)


def fig_types(cmp: pd.DataFrame, out: Path, label: str):
    fig, ax = plt.subplots(figsize=(8.5, 4.4), dpi=150)
    style(ax)
    ax.grid(axis="x", color=GRID)
    ax.spines["left"].set_visible(False)
    rows = cmp.set_index("type").loc[TYPES]
    for i, (t, r) in enumerate(rows.iterrows()):
        y = len(TYPES) - 1 - i
        ax.plot([100 * r.r10, 100 * r.r11], [y, y], color=GRID, lw=3, zorder=1)
        ax.plot(100 * r.r10, y, "o", ms=9, color=C_R10, mec="white", mew=1.5, zorder=2)
        ax.plot(100 * r.r11, y, "o", ms=9, color=C_R11, mec="white", mew=1.5, zorder=3)
        star = " *" if r.significant_5pct else ""
        ax.text(max(100 * r.r10, 100 * r.r11) + 1.2, y,
                f"{100 * r.r10:.0f}% → {100 * r.r11:.0f}% ({r.change_pp:+.1f} pp{star})",
                va="center", fontsize=9, color=TEXT)
    ax.set_yticks(range(len(TYPES)))
    ax.set_yticklabels(TYPES[::-1], fontsize=10, color=TEXT)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(decimals=0))
    ax.set_xlim(0, max(55, 100 * rows[["r10", "r11"]].max().max() + 22))
    ax.plot([], [], "o", color=C_R10, label="ESS R10, Jan–Feb 2022")
    ax.plot([], [], "o", color=C_R11, label="ESS R11, 2024")
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    ax.set_title(f"{label}: who adults live with, before and during the full-scale war",
                 loc="left", fontsize=11.5, color=TEXT)
    fig.text(0.01, 0.01, "Weighted shares of adults. * change significant at 5% (Kish effective n).",
             fontsize=8, color=TEXT2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(out)
    plt.close(fig)


def fig_gender(cmpg: pd.DataFrame, out: Path, label: str):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), dpi=150, sharey=True)
    for ax, g in zip(axes, ["women", "men"]):
        style(ax)
        ax.grid(axis="y", color=GRID)
        r = cmpg[cmpg["gender"] == g].set_index("type").reindex(TYPES)
        x = np.arange(len(TYPES))
        ax.bar(x - 0.2, 100 * r.r10, width=0.38, color=C_R10, label="R10, 2022")
        ax.bar(x + 0.2, 100 * r.r11, width=0.38, color=C_R11, label="R11, 2024")
        ax.set_xticks(x)
        ax.set_xticklabels(["alone", "couple,\nno children", "couple +\nchildren", "single\nparent", "with\nparents", "other"], fontsize=8, color=TEXT)
        ax.set_title(g.capitalize(), loc="left", fontsize=11, color=TEXT)
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(decimals=0))
    axes[0].legend(frameon=False, fontsize=9)
    fig.suptitle(f"{label}: household type by gender", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


# ---------------------------------------------------------------------------- run
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--r10", type=Path, required=True)
    ap.add_argument("--r11", type=Path, required=True)
    ap.add_argument("--country", default="UA")
    ap.add_argument("--label", default="Ukraine")
    ap.add_argument("--child-max-age", type=int, default=None)
    ap.add_argument("--out", type=Path, default=Path("results"))
    a = ap.parse_args()
    (a.out / "figures").mkdir(parents=True, exist_ok=True)

    parts, info = [], {}
    for rnd, path in ((10, a.r10), (11, a.r11)):
        raw = load(path, rnd, a.country)
        hh = household_type(raw, rnd, a.child_max_age)
        info[f"round_{rnd}"] = {"file": path.name, "n": int(len(hh)),
                                "n_household_type_known": int(hh["hhtype"].notna().sum()),
                                "weight": hh.attrs.get("weight", "none"),
                                "loneliness_available": bool(hh["lonely_some"].notna().any())}
        parts.append(hh)
    d = pd.concat(parts, ignore_index=True)

    s = shares(d, ["round"])
    cmp = compare(s)
    cmp["slide_feb_2022_pct"] = cmp["type"].map(SLIDE_2022)
    cmp.to_csv(a.out / "household_types.csv", index=False, float_format="%.4f")

    sg = shares(d[d["gender"].notna()], ["round", "gender"])
    cmpg = compare(sg, ["gender"])
    cmpg.to_csv(a.out / "household_types_by_gender.csv", index=False, float_format="%.4f")

    sa = shares(d[d["agegroup"].notna()], ["round", "agegroup"])
    compare(sa, ["agegroup"]).to_csv(a.out / "household_types_by_age.csv", index=False, float_format="%.4f")

    rows = []
    for col, lab in (("lonely_some", "lonely at least some of the time"),
                     ("lonely_most", "lonely most or all of the time")):
        for grp_name, grp in [("all", d)] + [(t, d[d["hhtype"] == t]) for t in TYPES]:
            for rnd in (10, 11):
                g = grp[grp["round"] == rnd]
                p, se, n = wshare(g[col], g["w"])
                rows.append({"measure": lab, "group": grp_name, "round": rnd, "share": p, "se": se, "n": n})
    pd.DataFrame(rows).to_csv(a.out / "loneliness.csv", index=False, float_format="%.4f")

    hhsize = d.groupby("round").apply(lambda g: np.average(g["hhmmb"].dropna(), weights=g.loc[g["hhmmb"].notna(), "w"]),
                                      include_groups=False)
    info["mean_household_size"] = {int(k): round(float(v), 2) for k, v in hhsize.items()}
    info["child_max_age"] = a.child_max_age
    (a.out / "run_info.json").write_text(json.dumps(info, indent=2, ensure_ascii=False))

    fig_types(cmp, a.out / "figures" / "fig1_household_types.png", a.label)
    fig_gender(cmpg, a.out / "figures" / "fig2_by_gender.png", a.label)

    pd.set_option("display.width", 160)
    print(json.dumps(info, indent=2, ensure_ascii=False))
    print(cmp.round(3).to_string(index=False))
    lon = pd.DataFrame(rows)
    print(lon[lon.group == "all"].round(3).to_string(index=False))


if __name__ == "__main__":
    main()

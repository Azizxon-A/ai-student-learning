"""
Mini Project 2 - AI & Student Learning Survey: analysis script
Usage:
    python analyze_survey.py responses.csv
Input: the CSV exported from Google Forms (Responses -> Download .csv),
       with the questions in the same order as the questionnaire.
Output (folder "results/"): summary.txt with all statistics + PNG charts.
Requires: pandas, numpy, scipy, matplotlib
"""
import sys, os
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---- Column order of the Google Form export (after "Timestamp") ----
COLS = [
    "year", "major", "gpa",                      # Q1-Q3
    "freq", "tools", "purposes",                 # Q4-Q6
    "t_explain", "t_try_first", "t_check",       # Q7 a-c  (tutor-style items)
    "s_copy", "s_fast",                          # Q7 d-e  (shortcut-style items)
    "understand", "time_saved", "confident_without_ai",
    "grades_improved", "worry_dependence",      # Q8-Q12
    "hours_saved", "policy_clear", "uni_should", "open_comment",  # Q13-Q16
]
FREQ_ORDER = ["Never", "Less than once a month", "About once a month",
              "About once a week", "Several times a week", "Every day"]
LIKERT = {"Strongly disagree": 1, "Disagree": 2, "Neutral": 3,
          "Agree": 4, "Strongly agree": 5}
COLOR_MAIN, COLOR_ALT = "#0F766E", "#F59E0B"


def likert(series):
    if pd.api.types.is_numeric_dtype(series):
        return series
    s = series.astype(str).str.strip()
    mapped = s.map(LIKERT)
    return pd.to_numeric(mapped.fillna(s.str[:1]), errors="coerce")  # accepts "Agree" or "4"


def split_multi(series):
    items = series.dropna().astype(str).str.split(";|, ", regex=True).explode().str.strip()
    return items[items != ""].value_counts()


def barh(counts, title, fname, n, pct=True):
    counts = counts.sort_values()
    vals = counts / n * 100 if pct else counts
    fig, ax = plt.subplots(figsize=(7, 0.45 * len(counts) + 1.2))
    ax.barh(counts.index, vals, color=COLOR_MAIN)
    for i, v in enumerate(vals):
        ax.text(v + 1, i, f"{v:.0f}%" if pct else f"{v:.0f}", va="center", fontsize=9)
    ax.set_title(title, fontsize=11, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlabel("% of respondents" if pct else "count")
    fig.tight_layout(); fig.savefig(fname, dpi=200); plt.close(fig)


def main(path):
    os.makedirs("results", exist_ok=True)
    raw = pd.read_csv(path)
    df = raw.iloc[:, 1:1 + len(COLS)].copy()     # drop Timestamp
    df.columns = COLS
    n = len(df)
    out = []
    p = out.append
    p(f"N = {n} respondents\n")

    # ---------- Descriptives ----------
    p("== Year of study ==\n" + df["year"].value_counts().to_string() + "\n")
    p("== Major ==\n" + df["major"].value_counts().to_string() + "\n")
    freq = df["freq"].value_counts().reindex(FREQ_ORDER).fillna(0)
    p("== Frequency of AI use ==\n" + freq.to_string() + "\n")
    barh(freq, "How often do you use AI tools for study?", "results/fig1_frequency.png", n)

    tools = split_multi(df["tools"]);   p("== Tools ==\n" + tools.to_string() + "\n")
    barh(tools, "Which AI tools do you use?", "results/fig2_tools.png", n)
    purp = split_multi(df["purposes"]); p("== Purposes ==\n" + purp.to_string() + "\n")
    barh(purp, "What do you use AI for?", "results/fig3_purposes.png", n)

    # ---------- Indices ----------
    for c in COLS[6:16]:
        df[c] = likert(df[c])
    df["tutor_idx"] = df[["t_explain", "t_try_first", "t_check"]].mean(axis=1)
    df["shortcut_idx"] = df[["s_copy", "s_fast"]].mean(axis=1)
    df["style"] = np.where(df["tutor_idx"] > df["shortcut_idx"], "Tutor-style", "Shortcut-style")

    def alpha(cols):  # Cronbach's alpha (scale reliability)
        x = df[cols].dropna(); k = x.shape[1]
        return k / (k - 1) * (1 - x.var(ddof=1).sum() / x.sum(axis=1).var(ddof=1))
    p(f"Cronbach alpha  tutor items = {alpha(['t_explain','t_try_first','t_check']):.2f}, "
      f"shortcut items = {alpha(['s_copy','s_fast']):.2f}  (>=0.6 acceptable for short scales)\n")

    lik_cols = ["understand", "time_saved", "confident_without_ai", "grades_improved", "worry_dependence"]
    p("== Perceived impact (1-5), mean / % agree ==")
    for c in lik_cols:
        p(f"  {c:22s} mean={df[c].mean():.2f}  agree={(df[c] >= 4).mean()*100:.0f}%")
    p("")
    agree = pd.Series({c: (df[c] >= 4).mean() * 100 for c in lik_cols})
    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.barh(agree.index, agree.values, color=COLOR_MAIN)
    for i, v in enumerate(agree.values):
        ax.text(v + 1, i, f"{v:.0f}%", va="center", fontsize=9)
    ax.set_xlim(0, 100); ax.set_title("% who agree / strongly agree", loc="left", fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig("results/fig4_impact.png", dpi=200); plt.close(fig)

    # ---------- H1: >=80% use AI weekly or more ----------
    weekly = df["freq"].isin(FREQ_ORDER[3:]).sum()
    ci = stats.binomtest(weekly, n).proportion_ci(confidence_level=0.95)
    test = stats.binomtest(weekly, n, p=0.80, alternative="greater")
    p(f"H1  weekly+ users = {weekly}/{n} = {weekly/n*100:.1f}%  95% CI [{ci.low*100:.1f}, {ci.high*100:.1f}]"
      f"  one-sided binomial test vs 80%: p = {test.pvalue:.4f}\n")

    # ---------- H2: tutor-style vs shortcut-style on confidence without AI ----------
    g = df.groupby("style")
    p("== Group sizes ==\n" + g.size().to_string())
    a = df.loc[df["style"] == "Tutor-style", "confident_without_ai"].dropna()
    b = df.loc[df["style"] == "Shortcut-style", "confident_without_ai"].dropna()
    if len(a) > 1 and len(b) > 1:
        u = stats.mannwhitneyu(a, b, alternative="greater")
        r = 1 - 2 * u.statistic / (len(a) * len(b))   # rank-biserial effect size
        p(f"H2  confidence w/o AI: tutor median={a.median()} (mean {a.mean():.2f}), "
          f"shortcut median={b.median()} (mean {b.mean():.2f});  Mann-Whitney U={u.statistic:.0f}, "
          f"p={u.pvalue:.4f}, rank-biserial r={-r:.2f}\n")
    fig, ax = plt.subplots(figsize=(6, 3.4))
    means = g[["understand", "confident_without_ai", "worry_dependence"]].mean().T
    means.plot.bar(ax=ax, color=[COLOR_ALT, COLOR_MAIN], rot=0)
    ax.set_ylim(1, 5); ax.set_ylabel("mean (1-5)")
    ax.set_title("Outcomes by usage style", loc="left", fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig("results/fig5_style_comparison.png", dpi=200); plt.close(fig)

    # ---------- H3: correlations ----------
    p("== H3 Spearman correlations ==")
    pairs = [("shortcut_idx", "confident_without_ai"), ("shortcut_idx", "worry_dependence"),
             ("tutor_idx", "understand"), ("tutor_idx", "confident_without_ai")]
    for x, y in pairs:
        d = df[[x, y]].dropna()
        rho, pv = stats.spearmanr(d[x], d[y])
        p(f"  {x} vs {y}: rho={rho:.2f}, p={pv:.4f}, n={len(d)}")
    p("")

    # ---------- Policy ----------
    p("== Is the AI policy in your courses clear? ==\n" + df["policy_clear"].value_counts().to_string() + "\n")
    uni = split_multi(df["uni_should"]); p("== What should the university do? ==\n" + uni.to_string() + "\n")
    barh(uni, "What should the university do about AI?", "results/fig6_university.png", n)

    p("== Open comments ==")
    for t in df["open_comment"].dropna().astype(str):
        if t.strip():
            p("  - " + t.strip())

    with open("results/summary.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("\n".join(out))
    print("\nCharts and summary saved in ./results/")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "responses.csv")

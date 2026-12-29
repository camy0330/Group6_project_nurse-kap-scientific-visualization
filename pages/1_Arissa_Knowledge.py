import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from pathlib import Path
from scipy import stats

st.set_page_config(page_title="Nurses' Knowledge Dashboard", page_icon="📘", layout="wide")

# --------------------------------
# SETTINGS
# --------------------------------
DATA_FILE = Path(__file__).resolve().parent.parent / "final_cleaned_merged_nurses_548.csv"

EDU = "Level of Education"
EXP = "Experience Group"
SCORE = "Knowledge mark (percentage)"
LEVEL = "Knowledge categories"
ITEMS = [f"k{i}" for i in range(1, 29)]

EXP_LABELS = {1: "Less than 1 year", 2: "1–4 years", 3: "5–10 years", 4: "11 years and above"}
EDU_ORDER = ["Diploma", "Advanced Dip/Certificate", "Degree", "Master/PhD"]
EXP_ORDER = list(EXP_LABELS.values())
LEVEL_COLOURS = {"Low": "#9EC5E8", "Moderate": "#3E8AC4", "High": "#123B5D"}
BLUE = "#247BA0"
SMALL_GROUP = 15


# --------------------------------
# LOAD DATASET
# --------------------------------
@st.cache_data
def load_data():
    data = pd.read_csv(DATA_FILE)
    data[EXP] = data["Working experience by category"].map(EXP_LABELS)
    data["Correct"] = (data[ITEMS] == "Correct").sum(axis=1)
    return data


try:
    df = load_data()
except FileNotFoundError:
    st.error("Dataset not found. Check that the final CSV is in the main repository folder.")
    st.stop()


# --------------------------------
# HELPER FUNCTIONS
# --------------------------------
def group_summary(data, factor, order):
    """Mean, median, SD and 95% confidence interval of the score per group."""
    out = data.groupby(factor)[SCORE].agg(["count", "mean", "median", "std"])
    out = out.reindex([g for g in order if g in out.index])
    out["ci"] = stats.t.ppf(0.975, (out["count"] - 1).clip(lower=1)) * out["std"] / np.sqrt(out["count"])
    return out.reset_index()


def kruskal_test(data, factor):
    """Kruskal-Wallis test and eta-squared effect size (groups of 2+ nurses)."""
    groups = [g[SCORE].values for _, g in data.groupby(factor) if len(g) > 1]
    if len(groups) < 2 or data[SCORE].nunique() < 2:
        return None
    h, p = stats.kruskal(*groups)
    n, k = sum(map(len, groups)), len(groups)
    return {"H": h, "p": p, "eta2": max(0, (h - k + 1) / (n - k))} if n > k else None


def pairwise_tests(data, factor, order):
    """Mann-Whitney tests for every pair of groups, Holm-corrected."""
    names = [g for g in order if (data[factor] == g).sum() > 1]
    rows = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            x, y = data.loc[data[factor] == a, SCORE], data.loc[data[factor] == b, SCORE]
            p = stats.mannwhitneyu(x, y).pvalue
            rows.append([f"{a} vs {b}", y.mean() - x.mean(), p])
    out = pd.DataFrame(rows, columns=["Comparison", "Mean difference (points)", "p"]).sort_values("p")
    m = len(out)
    out["Adjusted p (Holm)"] = np.minimum(1, np.maximum.accumulate(out["p"].values * np.arange(m, 0, -1)))
    out["Different?"] = np.where(out["Adjusted p (Holm)"] < 0.05, "Yes", "No clear difference")
    return out.drop(columns="p").round(3)


def p_text(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def show(fig, key, height=430):
    fig.update_layout(template="plotly_white", height=height, margin=dict(t=60, l=10, r=10, b=10))
    st.plotly_chart(fig, width="stretch", key=key)


# --------------------------------
# CHARTS
# --------------------------------
def box_chart(data, factor, order, title):
    fig = px.box(data, x=factor, y=SCORE, points="all", category_orders={factor: order},
                 hover_data={"Working (years)": True, "Ward/Unit": True, LEVEL: True},
                 color_discrete_sequence=[BLUE], title=title,
                 labels={SCORE: "Knowledge score (%)", factor: ""})
    fig.update_traces(marker=dict(size=4, opacity=0.35), jitter=0.5, pointpos=0)
    return fig


def level_chart(data, factor, order, title):
    tab = data.groupby([factor, LEVEL]).size().reset_index(name="Nurses")
    tab["Percent"] = tab["Nurses"] / tab.groupby(factor)["Nurses"].transform("sum") * 100
    fig = px.bar(tab, y=factor, x="Percent", color=LEVEL, orientation="h",
                 color_discrete_map=LEVEL_COLOURS, hover_data={"Nurses": True, "Percent": ":.1f"},
                 category_orders={factor: order, LEVEL: ["Low", "Moderate", "High"]},
                 text=tab["Percent"].map("{:.0f}%".format), title=title,
                 labels={"Percent": "Nurses in the group (%)", factor: "", LEVEL: "Knowledge level"})
    fig.update_traces(textposition="inside", marker_line=dict(color="white", width=2))
    fig.update_layout(legend=dict(orientation="h", y=-0.22))
    return fig


def mean_chart(data, factor, order, title):
    s = group_summary(data, factor, order)
    s["ci"] = s["ci"].fillna(0)
    fig = go.Figure(go.Scatter(
        x=s["mean"], y=[f"{g} (n={n})<br><b>{m:.1f}%</b>" for g, n, m in zip(s[factor], s["count"], s["mean"])],
        mode="markers",
        marker=dict(size=12, color=BLUE), error_x=dict(array=s["ci"], thickness=2, color=BLUE),
        hovertemplate="%{y}<br>Mean %{x:.1f}% ± %{error_x.array:.1f}<extra></extra>"))
    fig.add_vline(x=data[SCORE].mean(), line_dash="dot", line_color="#718096",
                  annotation_text="Overall mean", annotation_position="bottom right")
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(title=title, xaxis_title="Mean score (%) with 95% CI")
    return fig


def test_result(data, factor, label):
    r = kruskal_test(data, factor)
    if r is None:
        st.info("Select at least two groups to run the comparison test.")
        return
    size = "small" if r["eta2"] < 0.06 else "medium" if r["eta2"] < 0.14 else "large"
    s = group_summary(data, factor, data[factor].unique()).sort_values("mean")
    low, high = s.iloc[0], s.iloc[-1]
    if r["p"] < 0.05:
        text = f"Knowledge scores differ between {label} groups"
    else:
        text = f"No clear difference in knowledge scores between {label} groups"
    st.info(
        f"**{text}** (Kruskal–Wallis H = {r['H']:.2f}, {p_text(r['p'])}; effect size η² = {r['eta2']:.3f}, {size}).  \n"
        f"Highest mean: **{high[factor]}** ({high['mean']:.1f}%, n = {high['count']}). "
        f"Lowest mean: **{low[factor]}** ({low['mean']:.1f}%, n = {low['count']}).")
    small = s[s["count"] < SMALL_GROUP]
    if len(small):
        st.caption("⚠️ Small groups, read with caution: "
                   + ", ".join(f"{g} (n = {n})" for g, n in zip(small[factor], small["count"])))
    with st.expander("Which groups differ? (pairwise comparisons)"):
        st.dataframe(pairwise_tests(data, factor, EDU_ORDER if factor == EDU else EXP_ORDER),
                     hide_index=True, width="stretch")


# --------------------------------
# TITLE
# --------------------------------
st.title("📘 Nurses' Knowledge by Education and Working Experience")
st.markdown(
    "**Problem:** Nurses' knowledge of pressure injury prevention may vary with their professional background. "
    "However, it is not clear whether nurses in Sabah with different educational qualifications and years of "
    "working experience also differ in their knowledge levels. This makes it difficult to identify which groups "
    "need further training.")
st.markdown(
    "**Objective:** To examine the differences in nurses' knowledge levels regarding pressure injury prevention "
    "based on their educational qualifications and years of working experience.")

# --------------------------------
# SIDEBAR FILTERS
# --------------------------------
st.sidebar.header("🔎 Knowledge Filters")
source = st.sidebar.radio("Records", ["All records", "Original only", "Without repeated answers"],
                          help="All = original + synthetic. 'Without repeated answers' removes rows flagged "
                               "possible_duplicate in the cleaned dataset.")
edu_pick = st.sidebar.multiselect("Educational qualification", EDU_ORDER, default=EDU_ORDER)
exp_pick = st.sidebar.multiselect("Working experience", EXP_ORDER, default=EXP_ORDER)
wards = sorted(df["Ward/Unit"].dropna().unique())
ward_pick = st.sidebar.multiselect("Hospital ward", wards, default=wards)
max_years = int(np.ceil(df["Working (years)"].max()))
years = st.sidebar.slider("Years of working experience", 0, max_years, (0, max_years))

VERSIONS = {
    "All records": df,
    "Original only": df[df["data_source"] == "Original"],
    "Without repeated answers": df[~df["possible_duplicate"]],
}


def apply_filters(data):
    return data[data[EDU].isin(edu_pick) & data[EXP].isin(exp_pick) & data["Ward/Unit"].isin(ward_pick)
                & data["Working (years)"].between(*years)]


view = apply_filters(VERSIONS[source]).copy()
if view.empty:
    st.warning("No records match your selected filters.")
    st.stop()

# --------------------------------
# OVERVIEW
# --------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Nurses", f"{len(view):,}")
c2.metric("Mean knowledge score", f"{view[SCORE].mean():.1f}%")
c3.metric("Low knowledge", f"{(view[LEVEL] == 'Low').mean() * 100:.1f}%")
c4.metric("High knowledge", f"{(view[LEVEL] == 'High').mean() * 100:.1f}%")
st.caption("Knowledge score = correct answers out of 28 questions. In this dataset, Low is below 70%, "
           "Moderate is about 71–79% and High is above 80%.")

tab_edu, tab_exp, tab_both, tab_items, tab_check = st.tabs(
    ["🎓 Education", "🕒 Working experience", "🔗 Both factors", "❓ Question by question", "✅ Reliability check"])

# --------------------------------
# TAB 1: EDUCATION
# --------------------------------
with tab_edu:
    test_result(view, EDU, "education")
    show(box_chart(view, EDU, EDU_ORDER, "Spread of knowledge scores by qualification"), "edu_box")
    left, right = st.columns(2)
    with left:
        show(level_chart(view, EDU, EDU_ORDER, "Knowledge level by qualification"), "edu_level")
    with right:
        show(mean_chart(view, EDU, EDU_ORDER, "Average score by qualification"), "edu_mean")

# --------------------------------
# TAB 2: EXPERIENCE
# --------------------------------
with tab_exp:
    test_result(view, EXP, "experience")
    show(box_chart(view, EXP, EXP_ORDER, "Spread of knowledge scores by working experience"), "exp_box")
    left, right = st.columns(2)
    with left:
        show(level_chart(view, EXP, EXP_ORDER, "Knowledge level by working experience"), "exp_level")
    with right:
        show(mean_chart(view, EXP, EXP_ORDER, "Average score by working experience"), "exp_mean")

    fig = px.scatter(view, x="Working (years)", y=SCORE, opacity=0.35, color_discrete_sequence=[BLUE],
                     hover_data=[EDU, "Ward/Unit"], title="Knowledge score against exact years of experience",
                     labels={SCORE: "Knowledge score (%)", "Working (years)": "Years of working experience"})
    if view["Working (years)"].nunique() > 1 and view[SCORE].nunique() > 1:
        slope, intercept, *_ = stats.linregress(view["Working (years)"], view[SCORE])
        xs = np.array([view["Working (years)"].min(), view["Working (years)"].max()])
        fig.add_trace(go.Scatter(x=xs, y=intercept + slope * xs, mode="lines", name="Linear trend",
                                 line=dict(color="#C05621", width=2)))
        rho, p = stats.spearmanr(view["Working (years)"], view[SCORE])
        show(fig, "exp_scatter")
        st.caption(f"Spearman correlation ρ = {rho:.2f} ({p_text(p)}).")
    else:
        show(fig, "exp_scatter")

# --------------------------------
# TAB 3: BOTH FACTORS
# --------------------------------
with tab_both:
    min_n = st.slider("Hide combinations with fewer nurses than", 1, 20, 5)
    grid = view.groupby([EDU, EXP])[SCORE].agg(["mean", "count"]).reset_index()
    mean = grid.pivot(index=EDU, columns=EXP, values="mean").reindex(index=EDU_ORDER, columns=EXP_ORDER)
    count = grid.pivot(index=EDU, columns=EXP, values="count").reindex(index=EDU_ORDER, columns=EXP_ORDER).fillna(0)
    mean = mean.where(count >= min_n)
    text = [[f"{m:.1f}%<br>n={int(n)}" if pd.notna(m) else (f"n={int(n)}" if n else "–")
             for m, n in zip(mr, nr)] for mr, nr in zip(mean.values, count.values)]
    fig = go.Figure(go.Heatmap(z=mean.values, x=EXP_ORDER, y=EDU_ORDER, text=text, texttemplate="%{text}", textfont=dict(color="#1F2937", size=13),
                               colorscale=[[0, "#EAF3FA"], [1, "#7DB3DC"]], xgap=3, ygap=3, hoverongaps=False,
                               colorbar=dict(title="Mean score (%)"),
                               hovertemplate="%{y}, %{x}<br>%{text}<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(title="Average knowledge score for each education and experience combination")
    show(fig, "both_heat")
    st.caption("Blank cells have too few nurses for a dependable average.")

# --------------------------------
# TAB 4: QUESTIONS
# --------------------------------
with tab_items:
    choice = st.radio("Compare questions by", ["Educational qualification", "Working experience"], horizontal=True)
    factor, order = (EDU, EDU_ORDER) if choice.startswith("Edu") else (EXP, EXP_ORDER)
    order = [g for g in order if g in set(view[factor])]
    items = (view[ITEMS] == "Correct").groupby(view[factor]).mean().mul(100).reindex(order)
    if st.checkbox("Sort from hardest to easiest", value=True):
        items = items[(view[ITEMS] == "Correct").mean().sort_values().index]
    fig = go.Figure(go.Heatmap(z=items.values, x=[c.upper() for c in items.columns], y=items.index,
                               colorscale="Blues", zmin=0, zmax=100, xgap=2, ygap=2,
                               colorbar=dict(title="Correct (%)"),
                               hovertemplate="%{x}, %{y}<br>%{z:.0f}% correct<extra></extra>"))
    fig.update_xaxes(type="category", dtick=1)
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(title="Share of correct answers for each knowledge question (K1–K28)")
    show(fig, "items_heat")
    hardest = (view[ITEMS] == "Correct").mean().mul(100).nsmallest(3)
    st.info("**Hardest questions:** " + ", ".join(f"{k.upper()} ({v:.0f}% correct)" for k, v in hardest.items()))

# --------------------------------
# TAB 5: RELIABILITY
# --------------------------------
with tab_check:
    st.markdown("Do the findings stay the same when synthetic or repeated records are left out?")
    rows = []
    for name, data in VERSIONS.items():
        data = apply_filters(data)
        for factor, label in [(EDU, "Education"), (EXP, "Working experience")]:
            r = kruskal_test(data, factor)
            if r:
                rows.append([name, len(data), label, round(r["H"], 2), round(r["p"], 4), round(r["eta2"], 3),
                             "Difference found" if r["p"] < 0.05 else "No clear difference"])
    st.dataframe(pd.DataFrame(rows, columns=["Records", "Nurses", "Factor", "H", "p", "Effect size (η²)", "Result"]),
                 hide_index=True, width="stretch")
    o = VERSIONS["Original only"]
    st.warning(f"{(df['data_source'] == 'Synthetic').sum()} of the {len(df)} records are synthetic, and "
               f"{o['possible_duplicate'].sum()} of the {len(o)} original records repeat another record's answers. "
               "Repeated records make differences look more certain than they are.")
    st.caption("These charts show associations. They do not prove that education or experience causes a "
               "difference in knowledge.")

st.divider()
st.caption("Scientific Visualization Group Project | Group 6 | Arissa")

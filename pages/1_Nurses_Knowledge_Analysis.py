import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from pathlib import Path
from scipy import stats

st.set_page_config(page_title="Nurses' Knowledge | Arissa Aida Kamilia", layout="wide")

# --------------------------------
# SETTINGS
# --------------------------------
DATA_FILE = Path(__file__).resolve().parent.parent / "final_cleaned_merged_nurses_548.csv"

EDU = "Educational qualification"
EXP = "Working experience"
SCORE = "Knowledge mark (percentage)"
LEVEL = "Knowledge categories"
ITEMS = [f"k{i}" for i in range(1, 29)]

EXP_LABELS = {1: "Less than 1 year", 2: "1–4 years", 3: "5–10 years", 4: "11 years and above"}
EDU_ORDER = ["Diploma", "Advanced Diploma/Certificate", "Degree", "Master/PhD"]
EXP_ORDER = list(EXP_LABELS.values())
LEVEL_COLOURS = {"Low": "#FBD3A8", "Moderate": "#F08A3C", "High": "#A83F0B"}
ORANGE = "#E2711D"
HEADING = "#7A3206"
INK = "#3D3530"
LABEL = "#1F1B18"
FONT = "Arial, Helvetica, sans-serif"
SMALL_GROUP = 15
BOX_NOTE = "Each dot is one nurse. The box holds the middle half of the scores and the line inside it is the median."
LEVEL_NOTE = "Each bar adds up to 100%. Segments under 7% have no label; hover to see the value."
MEAN_NOTE = "Lines show the 95% confidence interval; the dotted line is the overall mean. The axis does not start at 0."


# --------------------------------
# LOAD DATASET
# --------------------------------
@st.cache_data
def load_data():
    data = pd.read_csv(DATA_FILE)
    data = data.rename(columns={"Level of Education": EDU})
    data[EDU] = data[EDU].replace("Advanced Dip/Certificate", "Advanced Diploma/Certificate")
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


def finding(html):
    """Highlighted key finding."""
    st.markdown(f'<div class="finding">{html}</div>', unsafe_allow_html=True)


def show(fig, key, note=None, height=440, save_width=800, tick_size=14):
    """Show a chart in a card, with bold labels and a high-resolution download button."""
    fig.update_layout(template="plotly_white", paper_bgcolor="white", plot_bgcolor="white", height=height,
                      margin=dict(t=60, l=10, r=20, b=10), font=dict(family=FONT, size=14, color=LABEL),
                      title_font=dict(family=FONT, size=18, color=HEADING, weight="bold"),
                      legend=dict(font=dict(family=FONT, size=14, color=LABEL, weight="bold"), title_text=""))
    axis = dict(tickfont=dict(family=FONT, size=tick_size, color=LABEL, weight="bold"),
                title_font=dict(family=FONT, size=15, color=LABEL, weight="bold"), automargin=True)
    fig.update_xaxes(**axis, tickangle=0)
    fig.update_yaxes(**axis)
    picture = dict(format="png", filename=key, width=save_width, height=height, scale=4)
    with st.container(border=True, key=f"card_{key}"):
        st.plotly_chart(fig, width="stretch", key=key, theme=None,
                        config={"displaylogo": False, "toImageButtonOptions": picture})
        if note:
            st.caption(note)


def with_n(data, factor, order):
    """Group labels that include the number of nurses, in a fixed order."""
    counts = data[factor].value_counts()
    return {g: f"{g}<br>(n = {counts[g]})" for g in order if g in counts.index}


# --------------------------------
# CHARTS
# --------------------------------
def box_chart(data, factor, order, title):
    names = with_n(data, factor, order)
    data = data.assign(Group=data[factor].map(names))
    fig = px.box(data, x="Group", y=SCORE, points="all", category_orders={"Group": list(names.values())},
                 hover_data={"Working (years)": True, LEVEL: True},
                 color_discrete_sequence=[ORANGE], title=title,
                 labels={SCORE: "Knowledge score (%)", "Group": "", "Working (years)": "Years of experience",
                         LEVEL: "Knowledge level"})
    fig.update_traces(marker=dict(size=4, opacity=0.3), jitter=0.6, pointpos=0,
                      fillcolor="rgba(251,211,168,0.5)", line=dict(width=2))
    return fig


def level_table(data, factor, order):
    """Percentage of nurses at each knowledge level, per group."""
    tab = pd.crosstab(data[factor], data[LEVEL], normalize="index").mul(100)
    return tab.reindex(index=[g for g in order if g in tab.index], columns=list(LEVEL_COLOURS), fill_value=0)


def level_chart(data, factor, order, title):
    tab = level_table(data, factor, order)
    names = with_n(data, factor, order)
    fig = go.Figure()
    for level, colour in LEVEL_COLOURS.items():
        fig.add_bar(y=[names[g] for g in tab.index], x=tab[level], name=level, orientation="h",
                    marker=dict(color=colour, line=dict(color="white", width=2)),
                    text=[f"{v:.0f}%" if v >= 7 else "" for v in tab[level]],
                    textposition="inside", insidetextanchor="middle", textangle=0,
                    textfont=dict(color="white" if level == "High" else LABEL, size=14, weight="bold"),
                    hovertemplate="%{y}<br>" + level + ": %{x:.1f}%<extra></extra>")
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(range=[0, 100])
    fig.update_layout(barmode="stack", title=title, xaxis_title="Nurses in the group (%)",
                      legend=dict(orientation="h", y=-0.25, x=-0.35, traceorder="normal"))
    return fig


def trend_chart(data):
    """Circles sized by how many nurses share the same years and score, so none are hidden."""
    spots = data.groupby(["Working (years)", SCORE]).size().reset_index(name="Nurses")
    fig = px.scatter(spots, x="Working (years)", y=SCORE, size="Nurses", size_max=18, opacity=0.5,
                     color_discrete_sequence=[ORANGE], title="Knowledge score against years of experience",
                     labels={SCORE: "Knowledge score (%)", "Working (years)": "Years of working experience"})
    note = "Larger circles mean more nurses share the same years and score."
    if data["Working (years)"].nunique() > 1 and data[SCORE].nunique() > 1:
        slope, intercept, *_ = stats.linregress(data["Working (years)"], data[SCORE])
        xs = np.array([data["Working (years)"].min(), data["Working (years)"].max()])
        fig.add_trace(go.Scatter(x=xs, y=intercept + slope * xs, mode="lines", showlegend=False,
                                 hoverinfo="skip", line=dict(color="#2F4858", width=2.5)))
        rho, p = stats.spearmanr(data["Working (years)"], data[SCORE])
        note += f" Dark line: linear trend. Spearman correlation = {rho:.2f} ({p_text(p)})."
    return fig, note


def mean_chart(data, factor, order, title):
    s = group_summary(data, factor, order)
    s["ci"] = s["ci"].fillna(0)
    fig = go.Figure(go.Scatter(
        x=s["mean"], y=[f"{g}<br>{m:.1f}% (n = {n})" for g, n, m in zip(s[factor], s["count"], s["mean"])],
        mode="markers",
        marker=dict(size=12, color=ORANGE), error_x=dict(array=s["ci"], thickness=2, color=ORANGE),
        hovertemplate="%{y}<br>Mean %{x:.1f}% ± %{error_x.array:.1f}<extra></extra>"))
    fig.add_vline(x=data[SCORE].mean(), line_dash="dot", line_color="#2F4858",
                  annotation_text="Overall mean", annotation_position="top right",
                  annotation_font=dict(size=13, color=LABEL, weight="bold"))
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(title=title, xaxis_title="Mean score (%) with 95% CI")
    return fig


def test_result(data, factor, label):
    """Plain-language finding first, then the statistics behind it."""
    r = kruskal_test(data, factor)
    if r is None:
        st.info("Select at least two groups to compare.")
        return
    order = EDU_ORDER if factor == EDU else EXP_ORDER
    s = group_summary(data, factor, order).sort_values("mean")
    low, high = s.iloc[0], s.iloc[-1]
    unique = kruskal_test(apply_filters(VERSIONS["Without repeated answers"]), factor)
    if r["p"] >= 0.05:
        text = f"There is no clear difference in knowledge between {label} groups."
    elif unique and unique["p"] >= 0.05:
        text = (f"Knowledge scores differ between {label} groups in these records, but the difference is no longer "
                "clear when repeated answers are removed. Treat it as uncertain.")
    else:
        text = f"Knowledge scores differ between {label} groups."
    finding(f"<b>{text}</b><br>Highest average: {high[factor]} ({high['mean']:.1f}%). "
            f"Lowest average: {low[factor]} ({low['mean']:.1f}%).")
    small = s[s["count"] < SMALL_GROUP]
    if len(small):
        st.caption("Small groups, read with caution: "
                   + ", ".join(f"{g} (n = {n})" for g, n in zip(small[factor], small["count"])) + ".")
    with st.expander("Statistical details and exact values"):
        size = "small" if r["eta2"] < 0.06 else "medium" if r["eta2"] < 0.14 else "large"
        st.markdown(f"Kruskal–Wallis test: H = {r['H']:.2f}, {p_text(r['p'])}, "
                    f"effect size η² = {r['eta2']:.3f} ({size}).")
        exact = group_summary(data, factor, order).set_index(factor)[["count", "mean", "median", "std"]]
        exact.columns = ["Nurses", "Mean (%)", "Median (%)", "Standard deviation"]
        st.dataframe(exact.join(level_table(data, factor, order).add_suffix(" (%)")).round(1), width="stretch")
        st.markdown("Pairwise comparisons (Mann–Whitney, Holm-adjusted)")
        st.dataframe(pairwise_tests(data, factor, order), hide_index=True, width="stretch")


# --------------------------------
# TITLE
# --------------------------------
st.markdown("""
<style>
.stApp { background-color: #FFFFFF; }
header[data-testid="stHeader"] { background-color: #FFFFFF; }
[data-testid="stSidebar"] { background-color: #FFF3E6; }
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: #7A3206; }
.page-header { background: linear-gradient(120deg, #FFE0C2, #FFF3E6); border-left: 6px solid #E2711D;
               border-radius: 14px; padding: 26px 30px; margin-bottom: 18px; }
.page-header .title { color: #7A3206; font-size: 32px; font-weight: 700; line-height: 1.25; }
.page-header .author { color: #3D3530; font-size: 16px; margin-top: 10px; }
.finding { background: #FFF3E6; border-left: 5px solid #E2711D; border-radius: 10px; color: #3D3530;
           padding: 14px 18px; margin-bottom: 14px; line-height: 1.6; }
.member { background: white; border: 1px solid #F6CFA8; border-radius: 12px; padding: 14px 16px;
          color: #3D3530; font-size: 14px; line-height: 1.5; margin-bottom: 10px; }
.member b { color: #7A3206; }
[data-testid="stMetric"] { background: white; border-color: #F6CFA8; }
[class*="st-key-card_"] { background: white; border-color: #F6CFA8; }
[data-testid="stMetricValue"] { color: #B4480C; }
/* The app theme is blue; these rules turn the controls orange on this page only */
[data-testid="stMultiSelect"], [data-testid="stSlider"], [data-testid="stCheckbox"] {
    filter: hue-rotate(188deg) saturate(1.15) brightness(1.15); }
[data-testid="stRadio"] { filter: hue-rotate(188deg) saturate(1.6); }
[data-testid="stRadioOption"] > div > div:first-child { box-shadow: 0 0 0 1px #8F8A8C; }
[data-testid="stTab"][aria-selected="true"], [data-testid="stTab"][aria-selected="true"] * { color: #B4480C !important; }
[data-testid="stTab"] .react-aria-SelectionIndicator { background-color: #E2711D !important; }
</style>
<div class="page-header">
<div class="title">Nurses' Knowledge by Education and Working Experience</div>
<div class="author"><b>Arissa Aida Kamilia binti Aris</b> &nbsp;|&nbsp; Matric number: S23A0149</div>
</div>
""", unsafe_allow_html=True)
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
st.sidebar.markdown("""
<div class="member"><b>Arissa Aida Kamilia binti Aris</b><br>Matric number: S23A0149<br>
Topic: Nurses' knowledge</div>
""", unsafe_allow_html=True)
st.sidebar.header("Filters")
source = st.sidebar.radio("Dataset records", ["All records", "Original only", "Without repeated answers"],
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
c1.metric("Number of nurses", f"{len(view):,}", border=True)
c2.metric("Average knowledge score", f"{view[SCORE].mean():.1f}%", border=True)
c3.metric("Nurses with low knowledge", f"{(view[LEVEL] == 'Low').mean() * 100:.1f}%", border=True)
c4.metric("Nurses with high knowledge", f"{(view[LEVEL] == 'High').mean() * 100:.1f}%", border=True)
st.caption("Knowledge score = correct answers out of 28 questions. In this dataset, Low is below 70%, "
           "Moderate is about 71–79% and High is above 80%.")

tab_edu, tab_exp, tab_both, tab_items, tab_check = st.tabs(
    ["Education", "Working experience", "Both factors", "Question by question", "Reliability check"])

# --------------------------------
# TAB 1: EDUCATION
# --------------------------------
with tab_edu:
    test_result(view, EDU, "education")
    show(box_chart(view, EDU, EDU_ORDER, "Spread of knowledge scores by qualification"), "edu_box", BOX_NOTE)
    left, right = st.columns(2)
    with left:
        show(level_chart(view, EDU, EDU_ORDER, "Knowledge level by qualification"), "edu_level", LEVEL_NOTE)
    with right:
        show(mean_chart(view, EDU, EDU_ORDER, "Average score by qualification"), "edu_mean", MEAN_NOTE)

# --------------------------------
# TAB 2: EXPERIENCE
# --------------------------------
with tab_exp:
    test_result(view, EXP, "experience")
    show(box_chart(view, EXP, EXP_ORDER, "Spread of knowledge scores by working experience"), "exp_box", BOX_NOTE)
    left, right = st.columns(2)
    with left:
        show(level_chart(view, EXP, EXP_ORDER, "Knowledge level by working experience"), "exp_level", LEVEL_NOTE)
    with right:
        show(mean_chart(view, EXP, EXP_ORDER, "Average score by working experience"), "exp_mean", MEAN_NOTE)

    fig, note = trend_chart(view)
    show(fig, "exp_scatter", note)

# --------------------------------
# TAB 3: BOTH FACTORS
# --------------------------------
with tab_both:
    min_n = st.slider("Hide combinations with fewer nurses than", 1, 20, 5)
    grid = view.groupby([EDU, EXP])[SCORE].agg(["mean", "count"]).reset_index()
    mean = grid.pivot(index=EDU, columns=EXP, values="mean").reindex(index=EDU_ORDER, columns=EXP_ORDER)
    count = grid.pivot(index=EDU, columns=EXP, values="count").reindex(index=EDU_ORDER, columns=EXP_ORDER).fillna(0)
    mean = mean.where(count >= min_n)
    text = [[f"{m:.1f}%<br>n = {int(n)}" if pd.notna(m) else ""
             for m, n in zip(mr, nr)] for mr, nr in zip(mean.values, count.values)]
    fig = go.Figure(go.Heatmap(z=mean.values, x=EXP_ORDER, y=EDU_ORDER, text=text, texttemplate="%{text}", textfont=dict(color=LABEL, size=14, weight="bold"),
                               colorscale=[[0, "#FFF1E2"], [1, "#F5A462"]], xgap=3, ygap=3, hoverongaps=False, showscale=False,
                               hovertemplate="%{y}, %{x}<br>%{text}<extra></extra>"))
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_layout(title="Average knowledge score for each education and experience combination")
    show(fig, "both_heat", "Darker cells mean higher average scores. Blank cells have too few nurses to show.")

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
                               colorscale=[[0, "#FFF4E8"], [0.5, "#F5A055"], [1, "#A83F0B"]], zmin=0, zmax=100, xgap=2, ygap=2,
                               colorbar=dict(title=dict(text="Correct (%)", font=dict(size=13, weight="bold")),
                                             tickfont=dict(size=12, color=LABEL, weight="bold")),
                               hovertemplate="%{x}, %{y}<br>%{z:.0f}% correct<extra></extra>"))
    fig.update_xaxes(type="category", dtick=1)
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(title="Share of correct answers for each knowledge question (K1–K28)")
    small = [g for g in order if (view[factor] == g).sum() < SMALL_GROUP]
    show(fig, "items_heat", save_width=1000, tick_size=12, note="Darker cells mean more nurses answered correctly."
         + (f" Small groups, read with caution: {', '.join(small)}." if small else ""))
    hardest = (view[ITEMS] == "Correct").mean().mul(100).nsmallest(3)
    finding("<b>Hardest questions:</b> " + ", ".join(f"{k.upper()} ({v:.0f}% correct)" for k, v in hardest.items()))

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
st.caption("Scientific Visualization Group Project | Group 6 | Arissa Aida Kamilia binti Aris (S23A0149)")

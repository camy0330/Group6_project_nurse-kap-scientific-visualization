import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Overall Practice Dashboard",
    page_icon="📊",
    layout="wide"
)

# --------------------------------
# LOAD DATASET
# --------------------------------

DATA_FILE = Path(__file__).resolve().parent.parent / "final_cleaned_merged_nurses_548.csv"

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_FILE)

    df["Practice_mark"] = pd.to_numeric(
        df["Practice_mark"], errors="coerce"
    )

    df["Practice categories"] = (
        df["Practice categories"].astype(str).str.strip()
    )

    return df

try:
    df = load_data()
except FileNotFoundError:
    st.error("Dataset not found. Please check that the final CSV is uploaded in the main repository folder.")
    st.stop()
except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.stop()

# --------------------------------
# DASHBOARD TITLE
# --------------------------------

st.title("📊 Overall Nurses' Pressure Injury Prevention Practices")

st.markdown("""
Explore the pressure injury prevention practices of nurses
through interactive visualisations and statistical summaries.
""")

st.divider()

# --------------------------------
# SIDEBAR FILTERS
# --------------------------------

st.sidebar.header("🔎 Dashboard Filters")

wards = sorted(df["Ward/Unit"].dropna().unique())

selected_wards = st.sidebar.multiselect(
    "Select Hospital Ward",
    wards,
    default=wards
)

filtered_df = df[
    df["Ward/Unit"].isin(selected_wards)
].copy()

if filtered_df.empty:
    st.warning("No records match your selected filters.")
    st.stop()

# --------------------------------
# KEY PERFORMANCE INDICATORS
# --------------------------------

total_nurses = len(filtered_df)

good_count = (
    filtered_df["Practice categories"] == "Good Practice"
).sum()

poor_count = (
    filtered_df["Practice categories"] == "Poor Practice"
).sum()

good_percentage = (good_count / total_nurses) * 100
poor_percentage = (poor_count / total_nurses) * 100

average_score = filtered_df["Practice_mark"].mean()

st.subheader("📌 Practice Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Respondents", f"{total_nurses:,}")
col2.metric("Good Practice", f"{good_count:,}", f"{good_percentage:.1f}%")
col3.metric("Poor Practice", f"{poor_count:,}", f"{poor_percentage:.1f}%")
col4.metric(
    "Average Practice Score",
    f"{average_score:.2f}" if pd.notna(average_score) else "N/A"
)

st.divider()

# --------------------------------
# PRACTICE CATEGORY DISTRIBUTION
# --------------------------------

st.subheader("1. Distribution of Practice Categories")

category_counts = (
    filtered_df["Practice categories"]
    .value_counts()
    .reset_index()
)

category_counts.columns = ["Practice Category", "Number of Nurses"]

col1, col2 = st.columns(2)

with col1:
    fig_bar = px.bar(
        category_counts,
        x="Practice Category",
        y="Number of Nurses",
        color="Practice Category",
        text="Number of Nurses",
        title="Number of Nurses by Practice Category"
    )

    fig_bar.update_layout(
        showlegend=False,
        template="plotly_white"
    )

    st.plotly_chart(fig_bar, use_container_width=True)

with col2:
    fig_pie = px.pie(
        category_counts,
        names="Practice Category",
        values="Number of Nurses",
        title="Percentage of Good and Poor Practices",
        hole=0.45
    )

    fig_pie.update_traces(textinfo="percent+label")

    st.plotly_chart(fig_pie, use_container_width=True)

st.divider()

# --------------------------------
# PRACTICE SCORE DISTRIBUTION
# --------------------------------

st.subheader("2. Distribution of Practice Scores")

score_data = filtered_df.dropna(subset=["Practice_mark"])

fig_hist = px.histogram(
    score_data,
    x="Practice_mark",
    nbins=20,
    title="Frequency Distribution of Practice Scores",
    labels={
        "Practice_mark": "Practice Score",
        "count": "Number of Nurses"
    }
)

fig_hist.update_layout(template="plotly_white")

st.plotly_chart(fig_hist, use_container_width=True)

st.divider()

# --------------------------------
# DATA SUMMARY
# --------------------------------

st.subheader("3. Practice Category Summary")

summary = (
    filtered_df["Practice categories"]
    .value_counts()
    .reset_index()
)

summary.columns = ["Practice Category", "Number of Nurses"]

summary["Percentage (%)"] = (
    summary["Number of Nurses"] / total_nurses * 100
).round(2)

st.dataframe(
    summary,
    use_container_width=True,
    hide_index=True
)

# --------------------------------
# FOOTER
# --------------------------------

st.divider()

st.caption(
    "Scientific Visualization Group Project | Group 6"
)

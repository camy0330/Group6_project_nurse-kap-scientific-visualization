import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Practice Comparison Dashboard",
    page_icon="📈",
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

    df["Working experience by category"] = pd.to_numeric(
        df["Working experience by category"], errors="coerce"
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

st.title("📈 Practice Comparison Across Nursing Groups")

st.markdown("""
Compare nurses' pressure injury prevention practices across
different hospital wards and working experience levels.
""")

st.divider()

# --------------------------------
# SIDEBAR FILTERS
# --------------------------------

st.sidebar.header("🔎 Comparison Filters")

wards = sorted(df["Ward/Unit"].dropna().unique())

selected_wards = st.sidebar.multiselect(
    "Select Hospital Ward",
    wards,
    default=wards
)

experience_categories = sorted(
    df["Working experience by category"].dropna().unique()
)

selected_experience = st.sidebar.multiselect(
    "Select Working Experience Category",
    experience_categories,
    default=experience_categories
)

filtered_df = df[
    (df["Ward/Unit"].isin(selected_wards)) &
    (df["Working experience by category"].isin(selected_experience))
].copy()

if filtered_df.empty:
    st.warning("No records match your selected filters.")
    st.stop()

# --------------------------------
# WORKING EXPERIENCE LABELS
# --------------------------------

experience_labels = {
    1: "Less than 1 year",
    2: "1–4 years",
    3: "5–10 years",
    4: "11 years and above"
}

filtered_df["Experience Group"] = (
    filtered_df["Working experience by category"]
    .map(experience_labels)
    .fillna("Other / Unknown")
)

# --------------------------------
# OVERVIEW METRICS
# --------------------------------

st.subheader("📌 Comparison Overview")

total_nurses = len(filtered_df)

good_count = (
    filtered_df["Practice categories"] == "Good Practice"
).sum()

poor_count = (
    filtered_df["Practice categories"] == "Poor Practice"
).sum()

col1, col2, col3 = st.columns(3)

col1.metric("Total Respondents", f"{total_nurses:,}")
col2.metric("Good Practice", f"{good_count:,}")
col3.metric("Poor Practice", f"{poor_count:,}")

st.divider()

# --------------------------------
# COMPARISON 1: HOSPITAL WARDS
# --------------------------------

st.subheader("1. Practice Across Hospital Wards")

ward_summary = (
    filtered_df.groupby(
        ["Ward/Unit", "Practice categories"]
    ).size()
    .reset_index(name="Number of Nurses")
)

fig_ward = px.bar(
    ward_summary,
    x="Ward/Unit",
    y="Number of Nurses",
    color="Practice categories",
    barmode="group",
    text="Number of Nurses",
    title="Good and Poor Practices Across Hospital Wards",
    labels={
        "Ward/Unit": "Hospital Ward",
        "Practice categories": "Practice Category"
    }
)

fig_ward.update_layout(
    template="plotly_white",
    legend_title="Practice Category"
)

st.plotly_chart(fig_ward, use_container_width=True)

# --------------------------------
# WARD PRACTICE PERCENTAGES
# --------------------------------

st.markdown("#### Practice Percentage by Hospital Ward")

ward_percentage = pd.crosstab(
    filtered_df["Ward/Unit"],
    filtered_df["Practice categories"],
    normalize="index"
) * 100

ward_percentage = ward_percentage.round(2)

st.dataframe(
    ward_percentage,
    use_container_width=True
)

st.divider()

# --------------------------------
# COMPARISON 2: WORKING EXPERIENCE
# --------------------------------

st.subheader("2. Practice Across Working Experience Levels")

experience_order = [
    "Less than 1 year",
    "1–4 years",
    "5–10 years",
    "11 years and above"
]

experience_summary = (
    filtered_df.groupby(
        ["Experience Group", "Practice categories"]
    ).size()
    .reset_index(name="Number of Nurses")
)

fig_experience = px.bar(
    experience_summary,
    x="Experience Group",
    y="Number of Nurses",
    color="Practice categories",
    barmode="group",
    text="Number of Nurses",
    category_orders={"Experience Group": experience_order},
    title="Good and Poor Practices by Working Experience",
    labels={
        "Experience Group": "Working Experience",
        "Practice categories": "Practice Category"
    }
)

fig_experience.update_layout(
    template="plotly_white",
    legend_title="Practice Category"
)

st.plotly_chart(fig_experience, use_container_width=True)

# --------------------------------
# EXPERIENCE PRACTICE PERCENTAGES
# --------------------------------

st.markdown("#### Practice Percentage by Working Experience")

experience_percentage = pd.crosstab(
    filtered_df["Experience Group"],
    filtered_df["Practice categories"],
    normalize="index"
) * 100

experience_percentage = experience_percentage.reindex(
    experience_order
).round(2)

st.dataframe(
    experience_percentage,
    use_container_width=True
)

st.divider()

# --------------------------------
# AVERAGE PRACTICE SCORE
# --------------------------------

st.subheader("3. Average Practice Score by Nursing Group")

average_ward = (
    filtered_df.groupby("Ward/Unit")["Practice_mark"]
    .mean()
    .reset_index()
)

fig_average = px.bar(
    average_ward,
    x="Ward/Unit",
    y="Practice_mark",
    text_auto=".2f",
    title="Average Practice Score Across Hospital Wards",
    labels={
        "Ward/Unit": "Hospital Ward",
        "Practice_mark": "Average Practice Score"
    }
)

fig_average.update_layout(template="plotly_white")

st.plotly_chart(fig_average, use_container_width=True)

# --------------------------------
# SUMMARY
# --------------------------------

st.subheader("4. Comparison Summary")

st.markdown("""
Use the charts and percentage tables above to explore:

- Which hospital wards have higher proportions of good or poor practices.
- How practice categories differ across working experience levels.
- How average practice scores vary across hospital wards.

The visualisations describe patterns and differences in the dataset.
They do not establish cause-and-effect relationships.
""")

# --------------------------------
# FOOTER
# --------------------------------

st.divider()

st.caption(
    "Scientific Visualization Group Project | Group 6"
)

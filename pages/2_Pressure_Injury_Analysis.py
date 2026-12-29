import pandas as pd
import plotly.express as px
import streamlit as st
from pathlib import Path

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Pressure Injury Practice Analysis",
    layout="wide"
)

TITLE = (
    "Nurses' Pressure Injury Prevention Practices "
    "Across Hospital Wards and Working Experience Levels"
)

NAME = "Komllesh A/P Bhaskar"
MATRIC = "S24B0373"

PROBLEM = (
    "Despite the importance of pressure injury prevention in nursing care, "
    "not all nurses demonstrate good prevention practices. The distribution "
    "of good and poor practices across hospital wards and levels of working "
    "experience has yet to be explored."
)

OBJECTIVE = (
    "To visualise and compare nurses' pressure injury prevention practices "
    "across hospital wards and different working experience levels."
)


# --------------------------------------------------
# 2. COLOUR PALETTE
# --------------------------------------------------

BLUE_PALETTE = [
    "#123B5D",
    "#1F5F8B",
    "#4682B4",
    "#73A9D8",
    "#9CC2E5",
    "#C5DDF2"
]

# Good and poor practice colours
GOOD_COLOR = "#123B5D"
POOR_COLOR = "#9CC2E5"


# --------------------------------------------------
# 3. LOAD DATASET
# --------------------------------------------------

DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "final_cleaned_merged_nurses_548.csv"
)


@st.cache_data
def load_data():
    return pd.read_csv(DATA_FILE)


try:
    df = load_data()

except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.stop()


# --------------------------------------------------
# 4. IDENTIFY DATASET COLUMNS
# --------------------------------------------------

def find_column(possible_names):

    for name in possible_names:

        if name in df.columns:
            return name

    return None


practice_col = find_column([
    "Practice categories",
    "Practice_category",
    "Practice Category"
])

score_col = find_column([
    "Practice mark (percentage)",
    "Practice_mark",
    "Practice mark"
])

ward_col = find_column([
    "Ward/Unit",
    "Ward",
    "Ward Unit"
])

experience_col = find_column([
    "Working experience by category",
    "Working Experience by Category",
    "Working experience category"
])

years_col = find_column([
    "Working (years)",
    "Working years",
    "Working_years"
])


if practice_col is None or ward_col is None:

    st.error(
        "Required columns were not found. "
        "Please check the CSV column names."
    )

    st.stop()


# --------------------------------------------------
# 5. DATA PREPARATION
# --------------------------------------------------

df = df.copy()

df[ward_col] = df[ward_col].astype("string").str.strip()

df[practice_col] = (
    df[practice_col].astype("string").str.strip()
)

if score_col:

    df[score_col] = pd.to_numeric(
        df[score_col],
        errors="coerce"
    )


if experience_col:

    df[experience_col] = (
        df[experience_col].astype("string").str.strip()
    )

elif years_col:

    df[years_col] = pd.to_numeric(
        df[years_col],
        errors="coerce"
    )

    df["Working Experience Group"] = pd.cut(
        df[years_col],
        bins=[0, 1, 5, 11, float("inf")],
        labels=[
            "Less than 1 year",
            "1–4 years",
            "5–10 years",
            "11 years and above"
        ],
        right=False
    )

    experience_col = "Working Experience Group"


# --------------------------------------------------
# 6. AUTOMATIC CATEGORY COLOURS
# --------------------------------------------------

practice_categories = (
    df[practice_col].dropna().unique().tolist()
)

practice_colors = {}

for category in practice_categories:

    category_lower = str(category).lower()

    if "good" in category_lower:
        practice_colors[category] = GOOD_COLOR

    elif "poor" in category_lower:
        practice_colors[category] = POOR_COLOR

    else:
        practice_colors[category] = "#4682B4"


# --------------------------------------------------
# 7. DASHBOARD HEADER
# --------------------------------------------------

st.title(TITLE)

st.markdown(
    f"""
    **Problem Statement:** {PROBLEM}

    **Research Objective:** {OBJECTIVE}
    """
)

st.caption(
    f"Scientific Visualization Group Project | "
    f"Group 6 | {NAME} | {MATRIC}"
)

st.divider()


# --------------------------------------------------
# 8. SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("Dashboard Filters")

ward_options = sorted(
    df[ward_col].dropna().unique().tolist()
)

selected_wards = st.sidebar.multiselect(
    "Select Hospital Ward",
    ward_options,
    default=ward_options
)


if experience_col:

    experience_options = sorted(
        df[experience_col].dropna().unique().tolist(),
        key=str
    )

    selected_experience = st.sidebar.multiselect(
        "Select Working Experience",
        experience_options,
        default=experience_options
    )

else:

    selected_experience = None

    st.sidebar.info(
        "Working experience category is unavailable."
    )


view = df[
    df[ward_col].isin(selected_wards)
].copy()


if experience_col:

    view = view[
        view[experience_col].isin(selected_experience)
    ]


if view.empty:

    st.warning("No records match your selected filters.")

    st.stop()


# --------------------------------------------------
# 9. DASHBOARD OVERVIEW
# --------------------------------------------------

st.subheader("Dashboard Overview")

total_nurses = len(view)

good_count = (
    view[practice_col]
    .str.lower()
    .str.contains("good", na=False)
    & ~view[practice_col]
    .str.lower()
    .str.contains("poor", na=False)
).sum()

poor_count = (
    view[practice_col]
    .str.lower()
    .str.contains("poor", na=False)
).sum()


col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Nurses",
    f"{total_nurses:,}"
)

col2.metric(
    "Good Practice",
    f"{good_count:,}",
    f"{good_count / total_nurses * 100:.1f}%"
)

col3.metric(
    "Poor Practice",
    f"{poor_count:,}",
    f"{poor_count / total_nurses * 100:.1f}%"
)


if score_col:

    average_score = view[score_col].mean()

    col4.metric(
        "Average Practice Score",
        f"{average_score:.1f}%"
        if pd.notna(average_score)
        else "N/A"
    )

else:

    col4.metric(
        "Average Practice Score",
        "Unavailable"
    )


st.divider()


# --------------------------------------------------
# 10. ANALYSIS TABS
# --------------------------------------------------

tab1, tab2, tab3 = st.tabs([
    "Hospital Ward Analysis",
    "Working Experience Analysis",
    "Combined Analysis"
])


# ==================================================
# TAB 1: HOSPITAL WARD ANALYSIS
# ==================================================

with tab1:

    st.header("Practice Across Hospital Wards")

    st.write(
        "This section examines how nurses' pressure injury "
        "prevention practices differ across hospital wards."
    )

    ward_percentage = pd.crosstab(
        view[ward_col],
        view[practice_col],
        normalize="index"
    ).mul(100).round(1)

    st.subheader(
        "1. Practice Categories by Hospital Ward"
    )

    ward_long = (
        ward_percentage.reset_index()
        .melt(
            id_vars=ward_col,
            var_name="Practice Category",
            value_name="Percentage"
        )
    )

    fig1 = px.bar(
        ward_long,
        x=ward_col,
        y="Percentage",
        color="Practice Category",
        color_discrete_map=practice_colors,
        barmode="stack",
        text_auto=".1f",
        title="Practice Categories by Hospital Ward"
    )

    fig1.update_layout(
        yaxis_title="Percentage (%)",
        xaxis_title="Hospital Ward",
        yaxis_range=[0, 100],
        legend_title="Practice Category"
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

    st.caption(
        "The 100% stacked bar chart compares the proportion "
        "of good and poor practices within each hospital ward."
    )


    if score_col:

        st.subheader(
            "2. Practice Scores Across Hospital Wards"
        )

        ward_color_map = {
            ward: BLUE_PALETTE[i % len(BLUE_PALETTE)]
            for i, ward in enumerate(ward_options)
        }

        fig2 = px.box(
            view.dropna(subset=[score_col]),
            x=ward_col,
            y=score_col,
            color=ward_col,
            color_discrete_map=ward_color_map,
            points="all",
            title="Practice Score Distribution by Hospital Ward"
        )

        fig2.update_layout(
            xaxis_title="Hospital Ward",
            yaxis_title="Practice Score (%)",
            legend_title="Hospital Ward"
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

        st.caption(
            "The box plot displays the median, spread and "
            "distribution of practice scores across wards."
        )


    st.subheader("3. Ward Practice Summary")

    st.dataframe(
        ward_percentage,
        use_container_width=True
    )


# ==================================================
# TAB 2: WORKING EXPERIENCE ANALYSIS
# ==================================================

with tab2:

    st.header(
        "Practice Across Working Experience Levels"
    )

    if experience_col:

        st.write(
            "This section explores the distribution of nurses' "
            "pressure injury prevention practices according "
            "to their working experience."
        )

        experience_percentage = pd.crosstab(
            view[experience_col],
            view[practice_col],
            normalize="index"
        ).mul(100).round(1)


        st.subheader(
            "1. Practice Categories by Working Experience"
        )

        exp_long = (
            experience_percentage.reset_index()
            .melt(
                id_vars=experience_col,
                var_name="Practice Category",
                value_name="Percentage"
            )
        )

        fig3 = px.bar(
            exp_long,
            x=experience_col,
            y="Percentage",
            color="Practice Category",
            color_discrete_map=practice_colors,
            barmode="stack",
            text_auto=".1f",
            title="Practice Categories Across Working Experience"
        )

        fig3.update_layout(
            xaxis_title="Working Experience",
            yaxis_title="Percentage (%)",
            yaxis_range=[0, 100],
            legend_title="Practice Category"
        )

        st.plotly_chart(
            fig3,
            use_container_width=True
        )

        st.caption(
            "This chart compares the percentage of good and "
            "poor practices within each experience group."
        )


        if score_col:

            st.subheader(
                "2. Practice Scores by Working Experience"
            )

            experience_color_map = {
                exp: BLUE_PALETTE[i % len(BLUE_PALETTE)]
                for i, exp in enumerate(experience_options)
            }

            fig4 = px.box(
                view.dropna(subset=[score_col]),
                x=experience_col,
                y=score_col,
                color=experience_col,
                color_discrete_map=experience_color_map,
                points="all",
                title="Practice Scores by Working Experience"
            )

            fig4.update_layout(
                xaxis_title="Working Experience",
                yaxis_title="Practice Score (%)",
                legend_title="Working Experience"
            )

            st.plotly_chart(
                fig4,
                use_container_width=True
            )


        st.subheader(
            "3. Working Experience Summary"
        )

        st.dataframe(
            experience_percentage,
            use_container_width=True
        )

    else:

        st.warning(
            "Working experience data is unavailable."
        )


# ==================================================
# TAB 3: COMBINED ANALYSIS
# ==================================================

with tab3:

    st.header(
        "Combined Ward and Working Experience Analysis"
    )

    if experience_col:

        st.write(
            "This section examines how pressure injury "
            "prevention practices are distributed across "
            "hospital wards and working experience levels together."
        )


        st.subheader(
            "1. Poor Practice Distribution"
        )

        combined = view.copy()

        combined["Poor Practice"] = (
            combined[practice_col]
            .str.lower()
            .str.contains("poor", na=False)
        )

        poor_summary = (
            combined.groupby(
                [ward_col, experience_col],
                observed=False
            )["Poor Practice"]
            .mean()
            .mul(100)
            .reset_index(name="Poor Practice (%)")
        )

        poor_summary = poor_summary.dropna(
            subset=["Poor Practice (%)"]
        )


        fig5 = px.density_heatmap(
            poor_summary,
            x=experience_col,
            y=ward_col,
            z="Poor Practice (%)",
            histfunc="avg",
            text_auto=".1f",
            color_continuous_scale=[
                "#EAF3FA",
                "#9CC2E5",
                "#4682B4",
                "#123B5D"
            ],
            title="Poor Practice by Ward and Working Experience"
        )

        fig5.update_layout(
            xaxis_title="Working Experience",
            yaxis_title="Hospital Ward",
            coloraxis_colorbar_title="Poor Practice (%)"
        )

        st.plotly_chart(
            fig5,
            use_container_width=True
        )

        st.caption(
            "Darker blue indicates a higher percentage of poor "
            "practice. Interpret groups with small sample sizes cautiously."
        )


        st.subheader(
            "2. Combined Practice Summary"
        )

        combined_table = pd.crosstab(
            [view[ward_col], view[experience_col]],
            view[practice_col]
        )

        st.dataframe(
            combined_table,
            use_container_width=True
        )

    else:

        st.warning(
            "Working experience data is unavailable."
        )


# --------------------------------------------------
# 11. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Scientific Visualization Group Project | Group 6"
)

st.caption(
    f"Dashboard prepared by {NAME} | Matric No: {MATRIC}"
)

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from pathlib import Path


# ==========================================================
# 1. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="Pressure Injury Analysis",
    layout="wide",
    initial_sidebar_state="expanded"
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


# ==========================================================
# 2. COLOUR THEME
# ==========================================================

NAVY = "#193B5A"
BLUE = "#3977A8"
MID_BLUE = "#75A9D1"
LIGHT_BLUE = "#B9D5EA"
PALE_BLUE = "#EAF3F9"
TEAL = "#5A9D9A"
TEXT = "#263746"
MUTED = "#718096"

BLUE_PALETTE = [
    NAVY,
    BLUE,
    MID_BLUE,
    LIGHT_BLUE,
    TEAL
]

st.markdown(
    """
    <style>
    .stApp {
        background-color: #F7FAFC;
        color: #263746;
    }

    [data-testid="stSidebar"] {
        background-color: #EDF4F9;
        border-right: 1px solid #DCE8F1;
    }

    h1, h2, h3 {
        color: #193B5A;
    }

    .main-header {
        background: #EAF3F9;
        border-left: 5px solid #3977A8;
        padding: 25px 30px;
        border-radius: 12px;
        margin-bottom: 22px;
    }

    .main-header h1 {
        color: #193B5A;
        font-size: 27px;
        margin-bottom: 10px;
        line-height: 1.35;
    }

    .main-header p {
        color: #526779;
        font-size: 14px;
        margin-bottom: 0;
    }

    .section-label {
        color: #3977A8;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 5px;
    }

    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #DCE8F1;
        border-radius: 12px;
        padding: 19px;
        min-height: 115px;
        box-shadow: 0 2px 8px rgba(25, 59, 90, 0.04);
    }

    .kpi-label {
        color: #718096;
        font-size: 13px;
        margin-bottom: 10px;
    }

    .kpi-value {
        color: #193B5A;
        font-size: 28px;
        font-weight: 700;
    }

    .kpi-note {
        color: #718096;
        font-size: 11px;
        margin-top: 5px;
    }

    .info-box {
        background: #EDF5FA;
        border-radius: 9px;
        padding: 13px 16px;
        color: #40596E;
        font-size: 13px;
        margin-top: 8px;
        margin-bottom: 15px;
    }

    div[data-testid="stTabs"] button {
        font-weight: 600;
    }

    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: #193B5A;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================================
# 3. LOAD DATASET
# ==========================================================

DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "final_cleaned_merged_nurses_548.csv"
)


@st.cache_data
def load_data():
    return pd.read_csv(DATA_FILE)


try:
    df = load_data()

except Exception as error:
    st.error(f"Unable to load the dataset: {error}")
    st.stop()


# ==========================================================
# 4. IDENTIFY DATASET COLUMNS
# ==========================================================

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
        "The required Practice categories or Ward/Unit column "
        "could not be found. Please check the CSV column names."
    )

    st.stop()


# ==========================================================
# 5. DATA PREPARATION
# ==========================================================

df = df.copy()

df[ward_col] = (
    df[ward_col].astype("string").str.strip()
)

df[practice_col] = (
    df[practice_col].astype("string").str.strip()
)

if score_col:

    df[score_col] = pd.to_numeric(
        df[score_col],
        errors="coerce"
    )


# Prepare working experience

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


# ==========================================================
# 6. PRACTICE CATEGORY COLOURS
# ==========================================================

practice_categories = (
    df[practice_col].dropna().unique().tolist()
)

practice_colors = {}

for category in practice_categories:

    label = str(category).lower()

    if "good" in label:
        practice_colors[category] = NAVY

    elif "poor" in label:
        practice_colors[category] = LIGHT_BLUE

    else:
        practice_colors[category] = TEAL


# ==========================================================
# 7. HEADER
# ==========================================================

st.markdown(
    f"""
    <div class="main-header">
        <div class="section-label">Scientific Visualization | Group 6</div>
        <h1>{TITLE}</h1>
        <p>
            {NAME} &nbsp; | &nbsp; Matric Number: {MATRIC}
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================================
# 8. RESEARCH BACKGROUND
# ==========================================================

with st.expander("Research Problem and Objective", expanded=False):

    st.markdown("**Problem Statement**")
    st.write(PROBLEM)

    st.markdown("**Research Objective**")
    st.write(OBJECTIVE)


# ==========================================================
# 9. SIDEBAR FILTERS
# ==========================================================

st.sidebar.markdown("## Dashboard Filters")

st.sidebar.caption(
    "Use the filters to explore different groups of nurses."
)

ward_options = sorted(
    df[ward_col].dropna().unique().tolist()
)

selected_wards = st.sidebar.multiselect(
    "Hospital Ward",
    ward_options,
    default=ward_options
)


if experience_col:

    experience_options = sorted(
        df[experience_col].dropna().unique().tolist(),
        key=str
    )

    selected_experience = st.sidebar.multiselect(
        "Working Experience",
        experience_options,
        default=experience_options
    )

else:

    selected_experience = None
    experience_options = []


if st.sidebar.button("Reset Filters"):

    st.rerun()


# Apply filters

view = df[
    df[ward_col].isin(selected_wards)
].copy()


if experience_col:

    view = view[
        view[experience_col].isin(selected_experience)
    ]


if view.empty:

    st.warning(
        "No records match your selected filters. "
        "Please adjust the filters."
    )

    st.stop()


# ==========================================================
# 10. CALCULATE KEY INDICATORS
# ==========================================================

total_nurses = len(view)

practice_text = (
    view[practice_col].fillna("").astype(str).str.lower()
)

good_count = (
    practice_text.str.contains("good")
    & ~practice_text.str.contains("poor")
).sum()

poor_count = practice_text.str.contains("poor").sum()

good_percentage = good_count / total_nurses * 100

poor_percentage = poor_count / total_nurses * 100

average_score = (
    view[score_col].mean()
    if score_col
    else None
)

score_label = (
    "Average Practice Score"
    if score_col
    else "Practice Score"
)

score_value = (
    f"{average_score:.1f}%"
    if score_col and pd.notna(average_score)
    else "N/A"
)


# ==========================================================
# 11. OVERVIEW KPI CARDS
# ==========================================================

st.markdown(
    '<div class="section-label">OVERVIEW</div>',
    unsafe_allow_html=True
)

st.markdown("### Practice Summary")

kpi1, kpi2, kpi3, kpi4 = st.columns(4)


def show_kpi(column, label, value, note):

    with column:

        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
                <div class="kpi-note">{note}</div>
            </div>
            """,
            unsafe_allow_html=True
        )


show_kpi(
    kpi1,
    "Total Nurses",
    f"{total_nurses:,}",
    "Records in current selection"
)

show_kpi(
    kpi2,
    "Good Practice",
    f"{good_percentage:.1f}%",
    f"{good_count:,} nurses"
)

show_kpi(
    kpi3,
    "Poor Practice",
    f"{poor_percentage:.1f}%",
    f"{poor_count:,} nurses"
)

show_kpi(
    kpi4,
    score_label,
    score_value,
    "Mean score in current selection"
)

st.markdown("<br>", unsafe_allow_html=True)


# ==========================================================
# 12. ANALYSIS NAVIGATION
# ==========================================================

tab1, tab2, tab3 = st.tabs([
    "Hospital Ward",
    "Working Experience",
    "Combined Analysis"
])


# ==========================================================
# TAB 1: HOSPITAL WARD
# ==========================================================

with tab1:

    st.markdown("### Practice Across Hospital Wards")

    st.write(
        "Explore how good and poor pressure injury prevention "
        "practices are distributed across different hospital wards."
    )

    ward_percentage = pd.crosstab(
        view[ward_col],
        view[practice_col],
        normalize="index"
    ).mul(100).round(1)


    # ----------------------------------------------
    # CHART 1: PRACTICE CATEGORY
    # ----------------------------------------------

    st.markdown("#### 1. Practice Category Distribution")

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
        text_auto=".1f"
    )

    fig1.update_layout(
        template="plotly_white",
        height=420,
        yaxis_title="Percentage (%)",
        xaxis_title="Hospital Ward",
        yaxis_range=[0, 100],
        legend_title="Practice Category",
        margin=dict(l=20, r=20, t=30, b=20),
        font=dict(color=TEXT)
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

    st.markdown(
        """
        <div class="info-box">
        <b>How to interpret:</b> Each bar represents 100% of nurses
        within a ward. The different shades indicate the proportion
        of each practice category.
        </div>
        """,
        unsafe_allow_html=True
    )


    # ----------------------------------------------
    # CHART 2: PRACTICE SCORE
    # ----------------------------------------------

    if score_col:

        st.markdown("#### 2. Practice Score Distribution")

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
            points="outliers"
        )

        fig2.update_layout(
            template="plotly_white",
            height=420,
            xaxis_title="Hospital Ward",
            yaxis_title="Practice Score",
            legend_title="Hospital Ward",
            margin=dict(l=20, r=20, t=30, b=20)
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

        st.markdown(
            """
            <div class="info-box">
            <b>How to interpret:</b> The box plot compares the median
            and spread of practice scores across hospital wards.
            </div>
            """,
            unsafe_allow_html=True
        )


    # ----------------------------------------------
    # SUMMARY TABLE
    # ----------------------------------------------

    with st.expander("View Ward Practice Summary"):

        st.dataframe(
            ward_percentage,
            use_container_width=True
        )


# ==========================================================
# TAB 2: WORKING EXPERIENCE
# ==========================================================

with tab2:

    st.markdown("### Practice Across Working Experience Levels")

    if experience_col:

        st.write(
            "Explore how nurses' pressure injury prevention "
            "practices differ according to their working experience."
        )

        experience_percentage = pd.crosstab(
            view[experience_col],
            view[practice_col],
            normalize="index"
        ).mul(100).round(1)


        # ------------------------------------------
        # CHART 1: PRACTICE CATEGORY
        # ------------------------------------------

        st.markdown("#### 1. Practice Categories by Experience")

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
            text_auto=".1f"
        )

        fig3.update_layout(
            template="plotly_white",
            height=420,
            xaxis_title="Working Experience",
            yaxis_title="Percentage (%)",
            yaxis_range=[0, 100],
            legend_title="Practice Category",
            margin=dict(l=20, r=20, t=30, b=20)
        )

        st.plotly_chart(
            fig3,
            use_container_width=True
        )

        st.markdown(
            """
            <div class="info-box">
            <b>How to interpret:</b> Compare the percentage of good
            and poor practices within each working experience group.
            </div>
            """,
            unsafe_allow_html=True
        )


        # ------------------------------------------
        # CHART 2: PRACTICE SCORE
        # ------------------------------------------

        if score_col:

            st.markdown("#### 2. Practice Score Distribution")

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
                points="outliers"
            )

            fig4.update_layout(
                template="plotly_white",
                height=420,
                xaxis_title="Working Experience",
                yaxis_title="Practice Score",
                legend_title="Working Experience",
                margin=dict(l=20, r=20, t=30, b=20)
            )

            st.plotly_chart(
                fig4,
                use_container_width=True
            )


        # ------------------------------------------
        # SUMMARY TABLE
        # ------------------------------------------

        with st.expander("View Working Experience Summary"):

            st.dataframe(
                experience_percentage,
                use_container_width=True
            )

    else:

        st.warning(
            "Working experience information is unavailable."
        )


# ==========================================================
# TAB 3: COMBINED ANALYSIS
# ==========================================================

with tab3:

    st.markdown("### Combined Ward and Experience Analysis")

    if experience_col:

        st.write(
            "Examine the distribution of poor practices across "
            "hospital wards and working experience levels together."
        )


        # ------------------------------------------
        # CHART 1: HEATMAP
        # ------------------------------------------

        st.markdown("#### 1. Poor Practice Percentage Heatmap")

        combined = view.copy()

        combined["Poor Practice"] = (
            combined[practice_col]
            .str.lower()
            .str.contains("poor", na=False)
        )

        poor_summary = (
            combined.groupby(
                [ward_col, experience_col],
                observed=True
            )["Poor Practice"]
            .agg(
                Poor_Percentage="mean",
                Nurse_Count="count"
            )
            .reset_index()
        )

        poor_summary["Poor_Percentage"] *= 100

        heatmap_data = poor_summary.pivot(
            index=ward_col,
            columns=experience_col,
            values="Poor_Percentage"
        )

        count_data = poor_summary.pivot(
            index=ward_col,
            columns=experience_col,
            values="Nurse_Count"
        )

        fig5 = go.Figure(
            data=go.Heatmap(
                z=heatmap_data.values,
                x=heatmap_data.columns.astype(str),
                y=heatmap_data.index.astype(str),
                colorscale=[
                    [0, "#EAF3F9"],
                    [0.5, "#75A9D1"],
                    [1, "#193B5A"]
                ],
                colorbar=dict(
                    title="Poor Practice (%)"
                ),
                customdata=count_data.values,
                hovertemplate=(
                    "Ward: %{y}<br>"
                    "Experience: %{x}<br>"
                    "Poor Practice: %{z:.1f}%<br>"
                    "Number of Nurses: %{customdata}"
                    "<extra></extra>"
                )
            )
        )

        fig5.update_layout(
            template="plotly_white",
            height=430,
            xaxis_title="Working Experience",
            yaxis_title="Hospital Ward",
            margin=dict(l=20, r=20, t=30, b=20)
        )

        st.plotly_chart(
            fig5,
            use_container_width=True
        )

        st.markdown(
            """
            <div class="info-box">
            <b>How to interpret:</b> Darker blue indicates a higher
            percentage of poor practices. Hover over each cell to
            view the percentage and number of nurses in that group.
            Interpret small groups cautiously.
            </div>
            """,
            unsafe_allow_html=True
        )


        # ------------------------------------------
        # SUMMARY TABLE
        # ------------------------------------------

        st.markdown("#### 2. Combined Practice Summary")

        with st.expander("View Detailed Results"):

            st.dataframe(
                poor_summary.rename(
                    columns={
                        "Poor_Percentage": "Poor Practice (%)",
                        "Nurse_Count": "Number of Nurses"
                    }
                ),
                use_container_width=True
            )

    else:

        st.warning(
            "Working experience information is unavailable."
        )


# ==========================================================
# 13. FOOTER
# ==========================================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; padding:12px;">
        <p style="color:#718096; font-size:12px;">
            Scientific Visualization Group Project | Group 6
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

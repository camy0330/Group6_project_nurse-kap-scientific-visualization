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


# ==========================================================
# 3. CUSTOM CSS
# ==========================================================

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

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================================
# 4. LOAD DATASET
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

    st.error(f"Unable to load dataset: {error}")
    st.stop()


# ==========================================================
# 5. IDENTIFY DATASET COLUMNS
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
        "Required dataset columns could not be found. "
        "Please check the CSV column names."
    )

    st.stop()


# ==========================================================
# 6. DATA PREPARATION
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
# 7. PRACTICE CATEGORY COLOURS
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
# 8. HEADER
# ==========================================================

st.markdown(
    f"""
    <div class="main-header">

        <div class="section-label">
            SCIENTIFIC VISUALIZATION | GROUP 6
        </div>

        <h1>{TITLE}</h1>

        <p>
            {NAME} &nbsp; | &nbsp;
            Matric Number: {MATRIC}
        </p>

    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================================
# 9. RESEARCH BACKGROUND
# ==========================================================

with st.expander(
    "Research Problem and Objective",
    expanded=False
):

    st.markdown("**Problem Statement**")
    st.write(PROBLEM)

    st.markdown("**Research Objective**")
    st.write(OBJECTIVE)


# ==========================================================
# 10. SIDEBAR FILTERS
# ==========================================================

st.sidebar.markdown("## Dashboard Filters")

st.sidebar.caption(
    "Select the groups of nurses you want to analyse."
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
        "Please adjust your filters."
    )

    st.stop()


# ==========================================================
# 11. KPI CALCULATIONS
# ==========================================================

total_nurses = len(view)

practice_text = (
    view[practice_col]
    .fillna("")
    .astype(str)
    .str.lower()
)

good_count = (
    practice_text.str.contains("good")
    & ~practice_text.str.contains("poor")
).sum()

poor_count = (
    practice_text.str.contains("poor")
).sum()

good_percentage = good_count / total_nurses * 100

poor_percentage = poor_count / total_nurses * 100

average_score = (
    view[score_col].mean()
    if score_col
    else None
)


# ==========================================================
# 12. KPI CARDS
# ==========================================================

st.markdown(
    '<div class="section-label">OVERVIEW</div>',
    unsafe_allow_html=True
)

st.markdown("### Practice Summary")


def show_kpi(column, label, value, note):

    with column:

        st.markdown(
            f"""
            <div class="kpi-card">

                <div class="kpi-label">
                    {label}
                </div>

                <div class="kpi-value">
                    {value}
                </div>

                <div class="kpi-note">
                    {note}
                </div>

            </div>
            """,
            unsafe_allow_html=True
        )


k1, k2, k3, k4 = st.columns(4)

show_kpi(
    k1,
    "Total Nurses",
    f"{total_nurses:,}",
    "Records in current selection"
)

show_kpi(
    k2,
    "Good Practice",
    f"{good_percentage:.1f}%",
    f"{good_count} nurses"
)

show_kpi(
    k3,
    "Poor Practice",
    f"{poor_percentage:.1f}%",
    f"{poor_count} nurses"
)

show_kpi(
    k4,
    "Average Practice Score",
    f"{average_score:.1f}%"
    if score_col and pd.notna(average_score)
    else "N/A",
    "Mean practice score"
    if score_col
    else "Score unavailable"
)


st.markdown("<br>", unsafe_allow_html=True)


# ==========================================================
# 13. ANALYSIS TABS
# ==========================================================

tab1, tab2, tab3 = st.tabs([
    "Hospital Ward",
    "Working Experience",
    "Combined Analysis"
])


# ==========================================================
# TAB 1: HOSPITAL WARD ANALYSIS
# ==========================================================

with tab1:

    st.markdown("### Practice Across Hospital Wards")

    st.write(
        "Compare the distribution of good and poor pressure "
        "injury prevention practices across hospital wards."
    )

    # ----------------------------------------------
    # CHART 1: GROUPED BAR CHART
    # ----------------------------------------------

    st.markdown("#### 1. Practice Category Comparison")

    ward_summary = (
        view.groupby(
            [ward_col, practice_col],
            observed=True
        )
        .size()
        .reset_index(name="Number of Nurses")
    )

    ward_summary["Percentage"] = (
        ward_summary["Number of Nurses"]
        / ward_summary.groupby(ward_col)["Number of Nurses"]
        .transform("sum")
        * 100
    )

    fig1 = px.bar(
        ward_summary,
        x=ward_col,
        y="Percentage",
        color=practice_col,
        barmode="group",
        color_discrete_map=practice_colors,
        text=ward_summary["Percentage"].map(
            lambda x: f"{x:.1f}%"
        ),
        custom_data=["Number of Nurses"],
        hover_data={
            "Number of Nurses": True,
            "Percentage": ":.1f",
            ward_col: True
        }
    )

    fig1.update_traces(
        textposition="outside"
    )

    fig1.update_layout(
        template="plotly_white",
        height=430,
        yaxis_title="Percentage (%)",
        xaxis_title="Hospital Ward",
        legend_title="Practice Category",
        margin=dict(l=20, r=20, t=30, b=20)
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

    st.markdown(
        """
        <div class="info-box">
        <b>Interpretation:</b> The grouped bar chart compares
        the percentages of good and poor practices across
        different hospital wards.
        </div>
        """,
        unsafe_allow_html=True
    )


    # ----------------------------------------------
    # CHART 2: BOX PLOT
    # ----------------------------------------------

    if score_col:

        st.markdown("#### 2. Practice Score Distribution")

        fig2 = px.box(
            view.dropna(subset=[score_col]),
            x=ward_col,
            y=score_col,
            color=ward_col,
            color_discrete_sequence=BLUE_PALETTE,
            points="outliers"
        )

        fig2.update_layout(
            template="plotly_white",
            height=420,
            xaxis_title="Hospital Ward",
            yaxis_title="Practice Score (%)",
            showlegend=False
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

        st.markdown(
            """
            <div class="info-box">
            <b>Interpretation:</b> The box plot compares the
            median, variation and distribution of practice scores
            among nurses in different hospital wards.
            </div>
            """,
            unsafe_allow_html=True
        )


    # ----------------------------------------------
    # TABLE
    # ----------------------------------------------

    with st.expander("View Ward Summary Table"):

        st.dataframe(
            ward_summary,
            use_container_width=True,
            hide_index=True
        )


# ==========================================================
# TAB 2: WORKING EXPERIENCE ANALYSIS
# ==========================================================

with tab2:

    st.markdown("### Practice Across Working Experience Levels")

    if experience_col:

        st.write(
            "Explore differences in nurses' pressure injury "
            "prevention practices according to working experience."
        )

        # ------------------------------------------
        # CHART 1: HORIZONTAL GROUPED BAR
        # ------------------------------------------

        st.markdown("#### 1. Practice Comparison by Experience")

        experience_summary = (
            view.groupby(
                [experience_col, practice_col],
                observed=True
            )
            .size()
            .reset_index(name="Number of Nurses")
        )

        experience_summary["Percentage"] = (
            experience_summary["Number of Nurses"]
            / experience_summary.groupby(
                experience_col
            )["Number of Nurses"].transform("sum")
            * 100
        )

        fig3 = px.bar(
            experience_summary,
            x="Percentage",
            y=experience_col,
            color=practice_col,
            orientation="h",
            barmode="group",
            color_discrete_map=practice_colors,
            text=experience_summary["Percentage"].map(
                lambda x: f"{x:.1f}%"
            ),
            hover_data={
                "Number of Nurses": True,
                "Percentage": ":.1f"
            }
        )

        fig3.update_traces(
            textposition="outside"
        )

        fig3.update_layout(
            template="plotly_white",
            height=430,
            xaxis_title="Percentage (%)",
            yaxis_title="Working Experience",
            legend_title="Practice Category"
        )

        st.plotly_chart(
            fig3,
            use_container_width=True
        )

        st.markdown(
            """
            <div class="info-box">
            <b>Interpretation:</b> The horizontal grouped bar chart
            compares the proportion of good and poor practices
            across working experience groups.
            </div>
            """,
            unsafe_allow_html=True
        )


        # ------------------------------------------
        # CHART 2: DOT PLOT
        # ------------------------------------------

        if score_col:

            st.markdown("#### 2. Average Practice Score")

            score_summary = (
                view.groupby(
                    experience_col,
                    observed=True
                )[score_col]
                .agg(
                    Average_Score="mean",
                    Nurse_Count="count"
                )
                .reset_index()
            )

            fig4 = px.scatter(
                score_summary,
                x="Average_Score",
                y=experience_col,
                size="Nurse_Count",
                color="Average_Score",
                color_continuous_scale=[
                    "#B9D5EA",
                    "#75A9D1",
                    "#3977A8",
                    "#193B5A"
                ],
                text=score_summary["Average_Score"].map(
                    lambda x: f"{x:.1f}%"
                ),
                hover_data={
                    "Nurse_Count": True,
                    "Average_Score": ":.2f"
                },
                title="Average Practice Score by Working Experience"
            )

            fig4.update_traces(
                textposition="middle right"
            )

            fig4.update_layout(
                template="plotly_white",
                height=400,
                xaxis_title="Average Practice Score (%)",
                yaxis_title="Working Experience",
                coloraxis_showscale=False
            )

            st.plotly_chart(
                fig4,
                use_container_width=True
            )

            st.markdown(
                """
                <div class="info-box">
                <b>Interpretation:</b> Each dot represents the average
                practice score for an experience group. Larger dots
                indicate groups with more nurses.
                </div>
                """,
                unsafe_allow_html=True
            )


        # ------------------------------------------
        # TABLE
        # ------------------------------------------

        with st.expander("View Experience Summary Table"):

            st.dataframe(
                experience_summary,
                use_container_width=True,
                hide_index=True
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
            yaxis_title="Hospital Ward"
        )

        st.plotly_chart(
            fig5,
            use_container_width=True
        )

        st.markdown(
            """
            <div class="info-box">
            <b>Interpretation:</b> Darker blue represents a higher
            percentage of poor practices. Hover over each cell to
            see the percentage and number of nurses.
            </div>
            """,
            unsafe_allow_html=True
        )


        # ------------------------------------------
        # CHART 2: DETAILED RESULTS
        # ------------------------------------------

        st.markdown("#### 2. Combined Results")

        display_summary = poor_summary.rename(
            columns={
                "Poor_Percentage": "Poor Practice (%)",
                "Nurse_Count": "Number of Nurses"
            }
        )

        with st.expander("View Detailed Results"):

            st.dataframe(
                display_summary,
                use_container_width=True,
                hide_index=True
            )

    else:

        st.warning(
            "Working experience information is unavailable."
        )


# ==========================================================
# 14. FOOTER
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

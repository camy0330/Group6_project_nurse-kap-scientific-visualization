import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from html import escape


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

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


# =========================================================
# 2. COLOUR THEME
# =========================================================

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


# =========================================================
# 3. CUSTOM CSS
# =========================================================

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
        line-height: 1.4;
        margin: 10px 0;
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
    }

    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #DCE8F1;
        border-radius: 12px;
        padding: 20px;
        min-height: 115px;
        box-shadow: 0 2px 8px rgba(25,59,90,0.04);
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
        border-left: 4px solid #75A9D1;
        border-radius: 8px;
        padding: 14px 16px;
        color: #40596E;
        font-size: 13px;
        margin: 10px 0 18px 0;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =========================================================
# 4. LOAD DATASET
# =========================================================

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


# =========================================================
# 5. IDENTIFY COLUMNS
# =========================================================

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
        "The required Practice categories or Ward/Unit "
        "column could not be found in the dataset."
    )

    st.stop()


# =========================================================
# 6. DATA CLEANING
# =========================================================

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


# Working experience preparation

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
        labels=["1", "2", "3", "4"],
        right=False
    )

    experience_col = "Working Experience Group"


if experience_col is None:

    st.error("Working experience information is unavailable.")
    st.stop()


# Convert experience codes into readable labels

EXPERIENCE_LABELS = {
    "1": "Less than 1 year",
    "2": "1–4 years",
    "3": "5–10 years",
    "4": "11 years and above"
}


def experience_label(value):

    value = str(value).strip()

    return EXPERIENCE_LABELS.get(value, value)


df["Experience Display"] = (
    df[experience_col].apply(experience_label)
)


experience_order = [
    "Less than 1 year",
    "1–4 years",
    "5–10 years",
    "11 years and above"
]

available_experience = (
    df["Experience Display"].dropna().unique().tolist()
)

experience_order = [
    item for item in experience_order
    if item in available_experience
]

experience_order += [
    item for item in available_experience
    if item not in experience_order
]


# =========================================================
# 7. PRACTICE CATEGORY COLOURS
# =========================================================

practice_categories = (
    df[practice_col].dropna().unique().tolist()
)

practice_colors = {}

for category in practice_categories:

    label = str(category).lower()

    if "poor" in label:
        practice_colors[category] = LIGHT_BLUE

    elif "good" in label:
        practice_colors[category] = NAVY

    else:
        practice_colors[category] = TEAL


# =========================================================
# 8. HEADER
# =========================================================

st.html(
    f"""
    <div class="main-header">

        <div class="section-label">
            SCIENTIFIC VISUALIZATION | GROUP 6
        </div>

        <h1>{escape(TITLE)}</h1>

        <p>
            {escape(NAME)} &nbsp; | &nbsp;
            Matric Number: {escape(MATRIC)}
        </p>

    </div>
    """
)


# =========================================================
# 9. RESEARCH INFORMATION
# =========================================================

with st.expander(
    "Research Problem and Objective",
    expanded=False
):

    st.markdown("**Problem Statement**")
    st.write(PROBLEM)

    st.markdown("**Research Objective**")
    st.write(OBJECTIVE)


# =========================================================
# 10. SIDEBAR FILTERS
# =========================================================

st.sidebar.markdown("## Dashboard Filters")

st.sidebar.caption(
    "Select the groups of nurses you want to analyse."
)


ward_options = sorted(
    df[ward_col].dropna().unique().tolist()
)

selected_wards = st.sidebar.multiselect(
    "Hospital Ward",
    options=ward_options,
    default=ward_options
)


selected_experience = st.sidebar.multiselect(
    "Working Experience",
    options=experience_order,
    default=experience_order
)


# Apply filters

view = df[
    (df[ward_col].isin(selected_wards))
    &
    (df["Experience Display"].isin(selected_experience))
].copy()


if view.empty:

    st.warning(
        "No records match your selected filters. "
        "Please adjust your filters."
    )

    st.stop()


# =========================================================
# 11. KPI CALCULATIONS
# =========================================================

total_nurses = len(view)

practice_text = (
    view[practice_col]
    .fillna("")
    .astype(str)
    .str.lower()
)

good_count = (
    practice_text.str.contains("good")
    &
    ~practice_text.str.contains("poor")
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


# =========================================================
# 12. KPI CARDS
# =========================================================

st.html(
    """
    <div class="section-label">
        OVERVIEW
    </div>
    """
)

st.markdown("### Practice Summary")


def show_kpi(column, label, value, note):

    with column:

        st.html(
            f"""
            <div class="kpi-card">

                <div class="kpi-label">
                    {escape(label)}
                </div>

                <div class="kpi-value">
                    {escape(str(value))}
                </div>

                <div class="kpi-note">
                    {escape(note)}
                </div>

            </div>
            """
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
)


st.markdown("<br>", unsafe_allow_html=True)


# =========================================================
# 13. ANALYSIS TABS
# =========================================================

tab1, tab2, tab3 = st.tabs([
    "Hospital Ward",
    "Working Experience",
    "Combined Analysis"
])


# =========================================================
# TAB 1: HOSPITAL WARD
# =========================================================

with tab1:

    st.markdown("### Practice Across Hospital Wards")

    st.write(
        "Compare the distribution of good and poor pressure "
        "injury prevention practices across hospital wards."
    )


    # -----------------------------------------------
    # CHART 1: GROUPED BAR CHART
    # -----------------------------------------------

    st.markdown("#### 1. Practice Category Comparison")

    ward_summary = (
        view.groupby(
            [ward_col, practice_col],
            observed=True
        )
        .size()
        .reset_index(name="Number of Nurses")
    )

    ward_totals = (
        view.groupby(ward_col, observed=True)
        .size()
        .reset_index(name="Total Nurses")
    )

    ward_summary = ward_summary.merge(
        ward_totals,
        on=ward_col
    )

    ward_summary["Percentage"] = (
        ward_summary["Number of Nurses"]
        / ward_summary["Total Nurses"]
        * 100
    )

    fig1 = px.bar(
        ward_summary,
        x=ward_col,
        y="Percentage",
        color=practice_col,
        barmode="group",
        text=ward_summary["Percentage"].map(
            lambda x: f"{x:.1f}%"
        ),
        color_discrete_map=practice_colors,
        hover_data=[
            "Number of Nurses",
            "Total Nurses"
        ]
    )

    fig1.update_traces(
        textposition="outside",
        cliponaxis=False
    )

    fig1.update_layout(
        template="plotly_white",
        height=430,
        yaxis_title="Percentage (%)",
        xaxis_title="Hospital Ward",
        legend_title="Practice Category",
        yaxis=dict(range=[0, 115]),
        margin=dict(t=30, b=20)
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

    st.html(
        """
        <div class="info-box">
            <b>Interpretation:</b>
            This chart compares the percentages of good and poor
            pressure injury prevention practices across hospital wards.
        </div>
        """
    )


    # -----------------------------------------------
    # CHART 2: BOX PLOT
    # -----------------------------------------------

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

        st.html(
            """
            <div class="info-box">
                <b>Interpretation:</b>
                The box plot compares the median, variation and
                distribution of practice scores among nurses
                in different hospital wards.
            </div>
            """
        )


    # -----------------------------------------------
    # SUMMARY TABLE
    # -----------------------------------------------

    with st.expander("View Ward Summary Table"):

        st.dataframe(
            ward_summary,
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# TAB 2: WORKING EXPERIENCE
# =========================================================

with tab2:

    st.markdown("### Practice Across Working Experience Levels")

    st.write(
        "Explore differences in nurses' pressure injury "
        "prevention practices according to working experience."
    )


    # -----------------------------------------------
    # CHART 1: HORIZONTAL GROUPED BAR
    # -----------------------------------------------

    st.markdown("#### 1. Practice Comparison by Experience")

    experience_summary = (
        view.groupby(
            ["Experience Display", practice_col],
            observed=True
        )
        .size()
        .reset_index(name="Number of Nurses")
    )

    experience_totals = (
        view.groupby("Experience Display", observed=True)
        .size()
        .reset_index(name="Total Nurses")
    )

    experience_summary = experience_summary.merge(
        experience_totals,
        on="Experience Display"
    )

    experience_summary["Percentage"] = (
        experience_summary["Number of Nurses"]
        / experience_summary["Total Nurses"]
        * 100
    )

    fig3 = px.bar(
        experience_summary,
        x="Percentage",
        y="Experience Display",
        color=practice_col,
        orientation="h",
        barmode="group",
        text=experience_summary["Percentage"].map(
            lambda x: f"{x:.1f}%"
        ),
        color_discrete_map=practice_colors,
        hover_data=[
            "Number of Nurses",
            "Total Nurses"
        ],
        category_orders={
            "Experience Display": experience_order
        }
    )

    fig3.update_traces(
        textposition="outside",
        cliponaxis=False
    )

    fig3.update_layout(
        template="plotly_white",
        height=430,
        xaxis_title="Percentage (%)",
        yaxis_title="Working Experience",
        legend_title="Practice Category",
        xaxis=dict(range=[0, 115])
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )

    st.html(
        """
        <div class="info-box">
            <b>Interpretation:</b>
            This horizontal grouped bar chart compares the
            proportion of good and poor practices across
            different working experience groups.
        </div>
        """
    )


    # -----------------------------------------------
    # CHART 2: DOT PLOT
    # -----------------------------------------------

    if score_col:

        st.markdown("#### 2. Average Practice Score")

        score_summary = (
            view.groupby(
                "Experience Display",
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
            y="Experience Display",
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
            category_orders={
                "Experience Display": experience_order
            }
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

        st.html(
            """
            <div class="info-box">
                <b>Interpretation:</b>
                Each dot represents the average practice score
                for an experience group. Larger dots indicate
                groups with more nurses.
            </div>
            """
        )


    # -----------------------------------------------
    # SUMMARY TABLE
    # -----------------------------------------------

    with st.expander("View Experience Summary Table"):

        st.dataframe(
            experience_summary,
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# TAB 3: COMBINED ANALYSIS
# =========================================================

with tab3:

    st.markdown("### Combined Ward and Experience Analysis")

    st.write(
        "Examine the distribution of poor practices across "
        "hospital wards and working experience levels together."
    )


    # -----------------------------------------------
    # CHART 1: HEATMAP
    # -----------------------------------------------

    st.markdown("#### 1. Poor Practice Percentage Heatmap")

    combined = view.copy()

    combined["Poor Practice"] = (
        combined[practice_col]
        .str.lower()
        .str.contains("poor", na=False)
    )

    poor_summary = (
        combined.groupby(
            [ward_col, "Experience Display"],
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
        columns="Experience Display",
        values="Poor_Percentage"
    )

    count_data = poor_summary.pivot(
        index=ward_col,
        columns="Experience Display",
        values="Nurse_Count"
    )

    heatmap_data = heatmap_data.reindex(
        columns=experience_order
    )

    count_data = count_data.reindex(
        columns=experience_order
    )

    fig5 = go.Figure(
        data=go.Heatmap(
            z=heatmap_data.values,
            x=heatmap_data.columns,
            y=heatmap_data.index,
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
        height=450,
        xaxis_title="Working Experience",
        yaxis_title="Hospital Ward"
    )

    st.plotly_chart(
        fig5,
        use_container_width=True
    )

    st.html(
        """
        <div class="info-box">
            <b>Interpretation:</b>
            Darker blue represents a higher percentage of poor
            practices. Hover over each cell to see the percentage
            and number of nurses.
        </div>
        """
    )


    # -----------------------------------------------
    # CHART 2: DETAILED RESULTS
    # -----------------------------------------------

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


# =========================================================
# 14. FOOTER
# =========================================================

st.divider()

st.html(
    """
    <div style="
        text-align:center;
        padding:12px;
        color:#718096;
        font-size:12px;
    ">
        Scientific Visualization Group Project | Group 6
    </div>
    """
)

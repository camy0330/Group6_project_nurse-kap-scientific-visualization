import streamlit as st

# --------------------------------------------------

# PAGE CONFIGURATION

# --------------------------------------------------

st.set_page_config(
page_title="Pressure Injury Prevention | Group 6",
page_icon="🏥",
layout="wide",
initial_sidebar_state="expanded"
)

# --------------------------------------------------

# CUSTOM CSS

# --------------------------------------------------

st.markdown("""

\<style>  .stApp {     background-color: #F4F7FB; }  .main-title {     font-size: 38px;     font-weight: 800;     color: #123B5D;     text-align: center;     line-height: 1.3;     margin-bottom: 12px; }  .subtitle {     text-align: center;     color: #526779;     font-size: 17px;     margin-bottom: 30px; }  .hero {     background: linear-gradient(120deg, #123B5D, #247BA0);     padding: 35px;     border-radius: 18px;     color: white;     text-align: center;     margin-bottom: 25px; }  .hero h2 {     color: white;     font-size: 28px; }  .hero p {     color: #EAF5FA;     font-size: 16px;     line-height: 1.7; }  .section-title {     color: #123B5D;     font-size: 24px;     font-weight: 700;     margin-top: 20px; }  .info-card {     background-color: white;     padding: 22px;     border-radius: 14px;     border-left: 5px solid #247BA0;     min-height: 155px;     box-shadow: 0 3px 12px rgba(0,0,0,0.05); }  .info-card h3 {     color: #123B5D;     margin-bottom: 10px; }  .info-card p {     color: #526779;     font-size: 15px; }  .footer {     text-align: center;     color: #718096;     font-size: 13px;     padding: 20px; }  \</style>

""", unsafe_allow_html=True)

# --------------------------------------------------

# MAIN TITLE

# --------------------------------------------------

st.markdown("""

\<div class="main-title"> Dataset of Pressure Injury Prevention Knowledge,  Attitude and Practice of Nurses at Sabah, Malaysia \</div>

\<div class="subtitle"> An Interactive Scientific Visualization Dashboard \</div> """, unsafe_allow_html=True)

# --------------------------------------------------

# HERO SECTION

# --------------------------------------------------

st.markdown("""

\<div class="hero">
&#x20;   \<h2>Welcome to Our Interactive Dashboard 🏥\</h2>
&#x20;   \<p>
&#x20;   Explore the knowledge, attitudes and practices of nurses&#x20;
&#x20;   regarding pressure injury prevention in Sabah, Malaysia.
&#x20;   Discover patterns, compare nursing groups and gain insights&#x20;
&#x20;   through interactive data visualizations.
&#x20;   \</p>
\</div>
""", unsafe_allow_html=True)

# --------------------------------------------------

# PROJECT OVERVIEW

# --------------------------------------------------

st.markdown('\<div class="section-title">📊 Project Overview\</div>',
unsafe_allow_html=True)

st.write("""
This project explores the Knowledge, Attitude and Practice (KAP)
of nurses concerning pressure injury prevention.

Through data visualization, users can explore the distribution
of responses, identify patterns and compare findings across
different demographic and professional characteristics.
""")

# --------------------------------------------------

# KAP COMPONENTS

# --------------------------------------------------

st.markdown('\<div class="section-title">🔍 Explore the KAP Components\</div>',
unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
st.markdown("""
\<div class="info-card">
\<h3>📘 Knowledge\</h3>
\<p>
Explore nurses' knowledge and awareness
of pressure injury prevention.
\</p>
\</div>
""", unsafe_allow_html=True)

with col2:
st.markdown("""
\<div class="info-card">
\<h3>💡 Attitude\</h3>
\<p>
Understand nurses' attitudes and perceptions
towards pressure injury prevention.
\</p>
\</div>
""", unsafe_allow_html=True)

with col3:
st.markdown("""
\<div class="info-card">
\<h3>🩺 Practice\</h3>
\<p>
Examine nurses' pressure injury prevention
practices across different nursing groups.
\</p>
\</div>
""", unsafe_allow_html=True)

# --------------------------------------------------

# INTERACTIVE PROJECT INFORMATION

# --------------------------------------------------

st.markdown('\<div class="section-title">📖 Learn More About the Project\</div>',
unsafe_allow_html=True)

with st.expander("🎯 Project Purpose"):
st.write("""
The purpose of this project is to explore and visualize
nurses' knowledge, attitudes and practices regarding
pressure injury prevention using an interactive dashboard.
""")

with st.expander("📂 About the Dataset"):
st.write("""
The project uses a dataset concerning pressure injury
prevention among nurses in Sabah, Malaysia.

```
The dataset includes demographic information, professional 
characteristics and responses related to knowledge, 
attitudes and practices.
""")
```

with st.expander("📈 What Can You Explore?"):
st.write("""
\- Distribution of nurses' knowledge, attitudes and practices.
\- Comparisons across different nursing groups.
\- Patterns based on demographic and professional characteristics.
\- Interactive charts and visual summaries.
""")

# --------------------------------------------------

# DASHBOARD NAVIGATION

# --------------------------------------------------

st.markdown('\<div class="section-title">🧭 Explore the Dashboards\</div>',
unsafe_allow_html=True)

st.info("""
Use the navigation menu in the sidebar on the left to access
the individual visualization dashboards developed by our group members.
""")

st.markdown("""

\<div class="footer"> Scientific Visualization Group Project | Group 6 \</div> """, unsafe_allow_html=True)


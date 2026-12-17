"""SOILWATCH entry point. Run with: streamlit run app.py"""
import streamlit as st

from soilwatch.ui import load_css

# Must come before any other page content.
st.set_page_config(page_title="SOILWATCH", page_icon="🌱", layout="wide")
load_css()

# One line per sidebar item: file, title, icon.
pages = [
    st.Page("views/overview.py", title="Overview", icon="🌍", default=True),
    st.Page("views/geography.py", title="Geographic Explorer", icon="🗺️"),
    st.Page("views/soil.py", title="Soil Chemistry Lab", icon="🧪"),
    st.Page("views/practices.py", title="Agricultural Practices", icon="🚜"),
    st.Page("views/polymers.py", title="Polymer Fingerprint", icon="🧬"),
    st.Page("views/reliability.py", title="Reliability Lab", icon="🔬"),
    st.Page("views/explorer.py", title="Soil Explorer", icon="🪱"),
    st.Page("views/story.py", title="Research Story Mode", icon="📖"),
]
page = st.navigation(pages)

st.sidebar.markdown("### SOILWATCH")
st.sidebar.caption("Environmental Intelligence & Research Platform")
st.sidebar.caption("Contains data supplied by UK Centre for Ecology & Hydrology.")

page.run()

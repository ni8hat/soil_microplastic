import streamlit as st

from soilwatch import charts, data, ui

df, particles = data.survey(), data.polymers()
depth = data.describe(df, "Depth")
ui.hero(dict(zip(depth["Depth"], depth["median"])))
ui.kpi_cards([
    (df["Country"].nunique(), "Countries", "Survey locations", "var(--lime)"),
    (df["Site"].nunique(), "Farm sites", "Three depths each", "var(--turquoise)"),
    (len(df), "Soil samples", f"{df['MP_number'].count()} have a count", "var(--orange)"),
    (f"{len(particles):,}", "Identification records", "Includes repeated rows", "var(--blue)"),
    (particles["ID"].nunique(), "Polymer classes", "Infrared matching", "var(--purple)"),
])
st.warning(ui.CONFOUND + " All results are associations, not causes.")

countries = data.describe(df, "Country").sort_values("median", ascending=False)
top = data.shares(particles)
rho = data.correlations(df).set_index("Property")["rho"]
st.subheader("Research highlights")
st.markdown(
    f"- Median counts range from {countries['median'].min():.1f} to {countries['median'].max():,.1f} particles/g between countries.\n"
    f"- Depth medians are {', '.join(f'{v:.1f}' for v in depth['median'])} (top to bottom).\n"
    f"- Pooled NH4 correlation is {rho['NH4']:.2f}, but it is much weaker or negative within some countries.\n"
    f"- {top['Polymer'][0]} and {top['Polymer'][1]} are the most frequent identifications.")

left, right = st.columns(2)
with left:
    st.subheader("Countries (log axis)")
    charts.show(charts.country_bar(countries, log=True))
with right:
    st.subheader("Soil depth (ln scale)")
    charts.show(charts.depth_box(df, y="log_MP"))
st.subheader("Top five polymers")
charts.show(charts.px.bar(top.head(5), x="Polymer", y="Percent", color="Polymer"))

st.subheader("Explore the research")
links = [("geography", "Geography"), ("soil", "Soil chemistry"), ("practices", "Practices"),
         ("polymers", "Polymers"), ("reliability", "Reliability"), ("story", "Story Mode")]
for col, (page, label) in zip(st.columns(len(links)), links):
    col.page_link(f"views/{page}.py", label=label)

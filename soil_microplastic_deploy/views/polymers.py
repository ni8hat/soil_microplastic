import streamlit as st

from soilwatch import charts, data, ui

ui.header("Polymer Fingerprint", "Which polymers are identified most often?", "var(--purple)")
df = data.polymers()
country = st.selectbox("Country", ["All"] + sorted(df["Country"].unique()))
view = df if country == "All" else df[df["Country"] == country]
depth = st.selectbox("Depth (cm, lower edge)", ["All"] + sorted(view["Depth"].unique().tolist()))
if depth != "All":
    view = view[view["Depth"] == depth]
if st.toggle("Remove exact repeated rows"):
    view = view.drop_duplicates()
st.caption("China has identifications for 0–10 cm only. Sri Lanka used an automated method with an "
           "80% match threshold and supplies most records, so it dominates the pooled ranking.")
full = data.shares(view)
top = st.radio("Show", ["Top 5", "Top 10", "Top 15", "All"], index=1, horizontal=True)
table = full if top == "All" else full.head(int(top.split()[1]))
st.caption(f"{len(view):,} records. Percentages are of all records in this selection.")
left, right = st.columns(2)
with left:
    charts.show(charts.donut(full, len(table)))
with right:
    charts.show(charts.px.bar(table, x="Records", y="Polymer", color="Polymer"))
charts.show(charts.px.treemap(table, path=["Polymer"], values="Records", color="Polymer"))
st.dataframe(table, hide_index=True)
ui.download(full, "polymer_distribution.csv")

name = st.selectbox("Polymer detail", full["Polymer"])
detail = view[view["ID"] == name]
st.write(f"**{name}**: {len(detail):,} records, median match quality {detail['Quality'].median():.1f}%.")
charts.show(charts.px.histogram(detail, x="Quality", color="Country",
                                color_discrete_map=charts.COUNTRY))

st.subheader("Reported LDPE film versus identified PE")
farms = data.survey().drop_duplicates("Site")
a, b = st.columns(2)
a.metric("Farms reporting LDPE film", f"{farms['PMF_type'].str.contains('LDPE').mean():.1%}")
b.metric("Survey records identified as PE", f"{(df['ID'] == 'PE').mean():.1%}")
st.info("These are not equivalent. The first counts farms (all were selected for LDPE film use); "
        "the second counts identified particles. The data cannot explain the gap.")

import numpy as np
import streamlit as st

from soilwatch import charts, data, ui

ui.header("Geographic Explorer", "How do counts vary across countries and depths?", "var(--turquoise)")
df = data.survey()
picked = st.multiselect("Countries", list(charts.COUNTRY), default=list(charts.COUNTRY))
depths = st.multiselect("Depth (cm, lower edge)", [10, 20, 30], default=[10, 20, 30])
with st.expander("Display options"):
    log = st.toggle("Log scale, ln(1 + count)", value=True)
    stat = st.radio("Bar statistic", ["median", "mean", "max"], horizontal=True)
view = df[df["Country"].isin(picked) & df["Depth"].isin(depths)]
if view.empty:
    st.info("Choose at least one country and one depth.")
    st.stop()

table = data.describe(view, "Country")
iso = {"China": "CHN", "Egypt": "EGY", "India": "IND", "Sri Lanka": "LKA", "Vietnam": "VNM"}
mapped = table.assign(code=table["Country"].map(iso), shade=np.log10(table["median"] + 1))
fig = charts.px.choropleth(mapped, locations="code", color="shade", hover_name="Country",
                           hover_data={"median": ":.1f", "count": True, "shade": False, "code": False},
                           labels={"shade": "log10(median+1)"},
                           color_continuous_scale="Turbo")
fig.update_geos(fitbounds="locations", showcountries=True, bgcolor="#0E2E20")
st.caption("Country-level map coloured by median. Farm coordinates are not published. The map outline needs an internet connection.")
charts.show(fig)
charts.show(charts.country_bar(table, stat, log))
st.dataframe(table.round(2), hide_index=True)
st.warning(ui.CONFOUND)

y = "log_MP" if log else "MP_number"
st.subheader("Depth comparison")
charts.show(charts.depth_box(view, y, "Country"))
st.dataframe(data.describe(view, ["Country", "Depth"]).round(2), hide_index=True)
st.subheader("Distribution")
charts.show(charts.px.histogram(view, x=y, color="Country", nbins=50,
                                color_discrete_map=charts.COUNTRY))
with st.expander("Outlier inspection"):
    out = data.iqr_outliers(df)
    out = out[out.index.isin(view.index)]
    st.write(f"{len(out)} samples in this selection are beyond 1.5 × IQR of all samples. "
             "They are flagged only, never removed.")
    st.dataframe(out[["Site", "Country", "Depth", "MP_number"]], hide_index=True)
ui.download(view, "filtered_survey.csv")

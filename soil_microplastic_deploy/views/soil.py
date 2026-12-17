import numpy as np
import pandas as pd
import streamlit as st

from soilwatch import charts, data, ui

ui.header("Soil Chemistry Lab", "How do counts relate to soil properties?", "var(--orange)")
df = data.survey()
prop = st.selectbox("Soil property", data.SOIL)
country = st.selectbox("Country", ["All (pooled)"] + list(charts.COUNTRY))
view = df if country.startswith("All") else df[df["Country"] == country]
pair = view.dropna(subset=[prop, "MP_number"])
rho = data.correlations(view).set_index("Property").loc[prop]
a, b = st.columns(2)
a.metric("Spearman rho", f"{rho['rho']:.3f}")
b.metric("Samples (n)", int(rho["n"]))
st.caption("Positive: higher values tend to come with higher counts. Negative: the opposite. "
           "Near zero: little monotonic pattern. Rows with a blank are left out of that pair only.")

fig = charts.px.scatter(pair, x=prop, y="log_MP", color="Country", hover_data=["Site", "Depth"],
                        color_discrete_map=charts.COUNTRY, labels={"log_MP": "ln(1 + particles/g)"})
if pair[prop].nunique() > 1:
    line = np.polyfit(pair[prop], pair["log_MP"], 1)
    x = np.array([pair[prop].min(), pair[prop].max()])
    fig.add_scatter(x=x, y=np.polyval(line, x), mode="lines", name="Linear guide",
                    line=dict(color="#F5D76E", width=4))
charts.show(fig)
st.caption("The line is a straight-line visual guide on the log scale, not the Spearman statistic.")
if prop == "EC":
    st.warning("EC is documented as µS/cm, but some values (mostly Egypt) look like a different "
               "unit. They are shown unconverted.")

groups = {"Pooled": df, **{c: g for c, g in df.groupby("Country")}}
table = pd.concat([data.correlations(g).assign(Group=k) for k, g in groups.items()])
st.subheader("Pooled versus within-country")
charts.show(charts.px.imshow(
    table.pivot(index="Group", columns="Property", values="rho").loc[list(groups), data.SOIL],
    text_auto=".2f", zmin=-1, zmax=1, color_continuous_scale="RdBu_r", aspect="auto"))
st.warning("Trust within-country rows more for soil questions: the pooled row mixes country and "
           "laboratory differences. Three depths per site are related, and no p-values are claimed.")
with st.expander("Correlations between all variables (pooled)"):
    charts.show(charts.px.imshow(df[["MP_number"] + data.SOIL].corr(method="spearman"),
                                 text_auto=".2f", zmin=-1, zmax=1,
                                 color_continuous_scale="RdBu_r"))
ui.download(table, "correlations.csv")

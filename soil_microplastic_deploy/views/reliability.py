import pandas as pd
import streamlit as st

from soilwatch import charts, data, ui

ui.header("Reliability Lab", "How reliable are identification and counting?", "var(--blue)")
p = data.polymers()
t1, t2, t3, t4 = st.tabs(["Match quality", "Recovery trials", "Reference polymers", "Labs and scorecard"])
with t1:
    a, b = st.columns(2)
    a.metric("Mean match quality", f"{p['Quality'].mean():.1f}%")
    b.metric("Median", f"{p['Quality'].median():.1f}%")
    charts.show(charts.px.box(p, x="Country", y="Quality", color="Country",
                              color_discrete_map=charts.COUNTRY))
    charts.show(charts.px.histogram(p, x="Quality", nbins=50))
    limit = st.slider("Weak-match threshold (%), for inspection only", 10, 90, 60)
    weak = p[p["Quality"] < limit]
    st.write(f"{len(weak):,} records are below {limit}%.")
    st.dataframe(weak.sort_values("Quality"), hide_index=True)
    st.subheader("Duplicate sensitivity")
    u = p.drop_duplicates()
    dup = pd.DataFrame({"All rows": p["ID"].value_counts(), "Without repeats": u["ID"].value_counts()})
    st.write(f"{p.duplicated().sum()} exact repeats. Mean quality {p['Quality'].mean():.2f}% with, "
             f"{u['Quality'].mean():.2f}% without. Repeats may be separate particles.")
    st.dataframe(dup)
with t2:
    s = data.std_counts()
    material = st.selectbox("Material (compared like for like)", ["Soil", "BT", "SD", "Blank", "PE"])
    view = s[s["Sample"].str.split().str[0] == material]
    charts.show(charts.px.box(view, x="Country", y="Particle_number", color="Sample", points="all"))
    st.dataframe(view.groupby(["Country", "Sample"])["Particle_number"]
                 .agg(["count", "median", "mean"]).round(1).reset_index(), hide_index=True)
    st.caption("BT = bentonite clay, SD = silicon dioxide. 0.04% means polyethylene was added. "
               "PE only was run by the UK alone. Each laboratory used its own country's soil. China_1 and China_2 are two labs.")
with t3:
    ids = data.std_ids()
    ids = ids[ids["Sample"] <= 9].dropna(subset=["ID"]).copy()
    ids["Agrees"] = ids["ID"] == ids["Sample"].map(data.STANDARDS)
    lab = ids.groupby("Country")["Agrees"].agg(["mean", "count"]).reset_index()
    lab["Agreement %"] = (100 * lab["mean"]).round(1)
    charts.show(charts.px.bar(lab, x="Country", y="Agreement %", color="Country", hover_data=["count"]))
    lib = data.std_library()
    lib["Agrees"] = lib["ID"] == lib["Sample"].map(data.STANDARDS)
    st.write("UK library comparison, agreement %:")
    st.dataframe((100 * lib.groupby("Library")["Agrees"].mean()).round(1))
    st.info("Assumes sample numbers 1–9 are the standards in Table 9 of the supporting document. "
            "Mixtures are excluded, and blank IDs are not counted. Sri Lanka did not take part.")
with t4:
    meta = data.lab_metadata()
    labs = st.multiselect("Laboratories", meta["Country"], default=list(meta["Country"][:3]))
    if not labs:
        st.info("Choose at least one laboratory.")
    else:
        st.dataframe(meta[meta["Country"].isin(labs)].set_index("Country").T.fillna("Not reported").astype(str))
    df = data.survey()
    st.subheader("Data-quality scorecard")
    st.dataframe(pd.DataFrame({
        "Check": ["Samples with a particle count", "Samples with DOC", "Identification rows that are exact repeats",
                  "Farm coordinates", "Same laboratory for all countries"],
        "Result": [f"{df['MP_number'].count()} of {len(df)}", f"{df['DOC'].count()} of {len(df)}",
                   f"{p.duplicated().sum()} of {len(p)}", "Not published", "No"]}), hide_index=True)
    st.warning(ui.CONFOUND)

import streamlit as st

from soilwatch import charts, data, ui

ui.header("Agricultural Practices", "How do counts differ with reported practices?", "var(--coral)")
st.info("Each point is one farm (mean of its three depths). Differences are associations only.")
sites = data.sites()
name = st.selectbox("Practice", data.PRACTICES, format_func=lambda s: s.replace("_", " "))
row = data.practice_table(sites).set_index("Practice").loc[name]
a, b, c = st.columns(3)
a.metric(f"Yes median (n={row['Yes n']:.0f})", f"{row['Yes median']:,.1f}")
b.metric(f"No median (n={row['No n']:.0f})", f"{row['No median']:,.1f}")
c.metric("Median ratio Yes/No", f"{row['Median ratio']:.2f}×" if row["Median ratio"] > 0 else "Not defined")
if min(row["Yes n"], row["No n"]) < 20:
    st.warning("One group has fewer than 20 farms, so this comparison is fragile.")

kind = st.radio("Chart", ["Box", "Violin"], horizontal=True)
plot = charts.px.box if kind == "Box" else charts.px.violin
charts.show(plot(sites, x=name, y="MP_number", color=name, log_y=True, points="all",
                 hover_data=["Site", "Country"]).update_layout(boxmode="overlay", violinmode="overlay"))
st.caption("Log axis: a farm with a zero mean cannot be drawn.")
st.subheader("Who is in each group?")
mix = sites.groupby([name, "Country"], as_index=False).size()
charts.show(charts.px.bar(mix, x=name, y="size", color="Country",
                          color_discrete_map=charts.COUNTRY, labels={"size": "Farms"}))
st.subheader("Within each country")
within = sites.groupby(["Country", name])["MP_number"].agg(["count", "median"]).reset_index()
both = within.groupby("Country")[name].transform("nunique") == 2
if both.any():
    st.dataframe(within[both].round(2), hide_index=True)
    st.caption("Only countries with both Yes and No farms. Check the group sizes.")
else:
    st.info("No country has both Yes and No farms, so no within-country comparison is possible.")
st.subheader("All practices")
table = data.practice_table(sites).round(2)
st.dataframe(table, hide_index=True)
ui.download(table, "practice_comparison.csv")

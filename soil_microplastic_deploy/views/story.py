import streamlit as st

from soilwatch import charts, data, ui

df, p = data.survey(), data.polymers()
countries = data.describe(df, "Country")


def polymer_chart():
    return charts.donut(data.shares(p), 8)


# (title, text, chart function, limitation)
CHAPTERS = [
    ("Research background", "Plastic mulch film can break into microplastics that stay in farm soil. "
     f"This study covers {df['Site'].nunique()} farms in five countries, at three depths.",
     None, "The design is observational."),
    ("Geographic distribution", "Country medians differ by orders of magnitude.",
     lambda: charts.country_bar(countries, log=True), ui.CONFOUND),
    ("Soil chemistry", "Pooled across countries, NH4 and DOC rise with counts, while PO4 and EC fall. "
     "These patterns largely do not hold in the same way within each country.",
     lambda: charts.px.bar(data.correlations(df), x="Property", y="rho", color="Property", hover_data=["n"]),
     "Pooled correlations can reflect country and laboratory differences."),
    ("Agricultural practices", "Farms reporting some plastic uses have different median counts.",
     lambda: charts.px.bar(data.practice_table(data.sites()), x="Practice", y=["Yes median", "No median"],
                           barmode="group", log_y=True, hover_data=["Yes n", "No n"]),
     "Practices cluster by country. These are not effects of the practices."),
    ("Polymer fingerprint", "Rubber and PA are the most frequent identifications.", polymer_chart,
     "Sri Lanka supplies most records and used a different method."),
    ("Reliability and data quality", f"Median match quality is {p['Quality'].median():.1f}%, "
     "but it varies between countries.",
     lambda: charts.px.box(p, x="Country", y="Quality", color="Country", color_discrete_map=charts.COUNTRY),
     "Recovery trials and protocols differ between laboratories."),
    ("Conclusions and future research", "Microplastics were counted at all three depths, with no clear "
     "depth pattern in the medians. Next: within-country tests, models that account for site and "
     "laboratory, and harmonised methods.", None,
     "The survey has no Bangladeshi sites and supports no causal claims."),
]
TITLES = [c[0] for c in CHAPTERS]
st.session_state.setdefault("chapter", st.session_state.get("saved_chapter", TITLES[0]))


def move(step):
    st.session_state.chapter = TITLES[TITLES.index(st.session_state.chapter) + step]


st.selectbox("Jump to chapter", TITLES, key="chapter")
st.session_state.saved_chapter = st.session_state.chapter
i = TITLES.index(st.session_state.chapter)
st.progress((i + 1) / len(TITLES), text=f"Chapter {i+1} of {len(TITLES)}")
title, text, chart, limit = CHAPTERS[i]
ui.header(title, text, charts.PALETTE[i])
if chart:
    charts.show(chart().update_layout(height=520))
st.warning(f"Limitation: {limit}")
back, _, forward = st.columns([1, 3, 1])
back.button("Previous", on_click=move, args=(-1,), disabled=i == 0)
forward.button("Next", on_click=move, args=(1,), disabled=i == len(TITLES) - 1, type="primary")

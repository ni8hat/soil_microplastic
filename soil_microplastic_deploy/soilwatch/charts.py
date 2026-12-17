"""Shared Plotly styling and colours."""
import plotly.express as px
import plotly.io as pio
import streamlit as st

PALETTE = ["#A3E635", "#20D6C2", "#FF9F43", "#FF5576", "#A78BFA", "#55A7FF", "#F5D76E"]
COUNTRY = dict(zip(["China", "Egypt", "India", "Sri Lanka", "Vietnam"], PALETTE))

pio.templates["soil"] = pio.templates["plotly_dark"]
pio.templates["soil"].layout.update(paper_bgcolor="rgba(0,0,0,0)",
                                    plot_bgcolor="#0E2E20", colorway=PALETTE)
px.defaults.template = "soil"
px.defaults.color_discrete_sequence = PALETTE


def show(fig):
    st.plotly_chart(fig, theme=None)  # theme=None keeps our colours


def country_bar(table, value="median", log=False):
    return px.bar(table, x="Country", y=value, color="Country", log_y=log, text_auto=".3s",
                  hover_data=["count", "mean", "max"], color_discrete_map=COUNTRY,
                  labels={value: f"{value.title()} particles/g"})


def depth_box(df, y="MP_number", color="Depth"):
    df = df.assign(Depth=df["Depth"].map({10: "0–10 cm", 20: "10–20 cm", 30: "20–30 cm"}))
    return px.box(df, x="Depth", y=y, color=color, color_discrete_map=COUNTRY,
                  hover_data=["Site", "Country"],
                  category_orders={"Depth": ["0–10 cm", "10–20 cm", "20–30 cm"]})


def donut(full, n):
    """Top n polymers plus 'Other', so slice percentages are shares of all records."""
    names, records = list(full["Polymer"][:n]), list(full["Records"][:n])
    rest = int(full["Records"][n:].sum())
    if rest:
        names, records = names + ["Other"], records + [rest]
    return px.pie(names=names, values=records, hole=0.55)

import random

import streamlit as st

from soilwatch import charts, data, ui

ui.header("Soil Explorer", "A schematic cross-section of the three sampled layers.", "var(--yellow)")
depth = st.radio("Layer", [10, 20, 30], format_func=lambda d: f"{d-10}–{d} cm", horizontal=True)
country = st.selectbox("Country", ["All (pooled)"] + list(charts.COUNTRY))
df = data.survey()
if not country.startswith("All"):
    df = df[df["Country"] == country]
view = df[df["Depth"] == depth]
s = view["MP_number"]
for col, (label, value) in zip(st.columns(4), [("Samples", s.count()), ("Median/g", f"{s.median():,.1f}"),
                                               ("Mean/g", f"{s.mean():,.1f}"), ("Max/g", f"{s.max():,.1f}")]):
    col.metric(label, value)

rng = random.Random(1)  # decoration only, identical in every layer
dots = "".join(f'<i style="left:{rng.randint(3,92)}%;top:{rng.randint(30,85)}%;'
               f'background:{rng.choice(charts.PALETTE)};animation-delay:-{rng.random()*4:.1f}s"></i>'
               for _ in range(14))
slabs = "".join(f'<div class="slab {"on" if d == depth else ""}" style="background-color:{c}">{d-10}–{d} cm{dots}</div>'
                for d, c in [(10, "#8A5A32"), (20, "#6B4226"), (30, "#4A2D1C")])
ui.html(f'<div class="soil"><div class="top"></div>{slabs}</div>')
st.info("SCHEMATIC ONLY. Dots are decoration: their number, colour and position are not measurements.")
st.subheader("Real samples in this layer")
charts.show(charts.px.strip(view, x="Country", y="log_MP", color="Country", hover_data=["Site", "MP_number"],
                            color_discrete_map=charts.COUNTRY, labels={"log_MP": "ln(1 + particles/g)"}))

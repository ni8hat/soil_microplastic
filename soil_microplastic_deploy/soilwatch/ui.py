"""Reusable page pieces. HTML lines are not indented, because Markdown
would show indented HTML as a code block."""
from pathlib import Path

import streamlit as st

CSS_FILE = Path(__file__).resolve().parent.parent / "assets" / "style.css"


def html(code):
    st.markdown(code, unsafe_allow_html=True)


def load_css():
    html(f"<style>{CSS_FILE.read_text(encoding='utf-8')}</style>")


def hero(depth_medians):
    """Title beside a soil profile showing the median count in each layer."""
    layers = "".join(
        f'<div class="layer l{depth}"><span>{depth - 10}–{depth} cm</span>'
        f"<b>{value:.1f}</b></div>"
        for depth, value in sorted(depth_medians.items())
    )
    html(
        '<div class="hero"><div>'
        "<h1>SOILWATCH</h1>"
        "<p>Microplastics in agricultural soil across China, Egypt, India, "
        "Sri Lanka and Vietnam.</p></div>"
        f'<div class="profile"><div class="surface"></div>{layers}'
        "<small>Median particles per gram of dry soil, all countries pooled</small>"
        "</div></div>"
    )


def kpi_cards(cards):
    """cards is a list of (value, label, note, color)."""
    items = "".join(
        f'<div class="kpi" style="--accent:{color};--delay:{i * 0.12}s">'
        f"<b>{value}</b><span>{label}</span><small>{note}</small></div>"
        for i, (value, label, note, color) in enumerate(cards)
    )
    html(f'<div class="kpi-grid">{items}</div>')


def placeholder(title, description):
    html(
        f'<div class="soon"><h3>{title}</h3><p>{description}</p>'
        "<em>Under development</em></div>"
    )


def coming_soon(title, question, planned):
    """A whole page that is not built yet."""
    st.title(title)
    st.write(question)
    placeholder("This page is not built yet", planned)


def header(title, question, color="var(--lime)"):
    html(f'<div class="head" style="--accent:{color}"><h1>{title}</h1>{question}</div>')


def download(table, name):
    st.download_button("Download CSV", table.to_csv(index=False), name, "text/csv", key=name)


CONFOUND = ("Each country was analysed by its own laboratories and methods, so country "
            "differences and method differences cannot be separated.")

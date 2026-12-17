# SOILWATCH

## Run on Windows
Open Command Prompt **in this folder** (the one holding app.py). Python 3.11 or newer.

First time:

    py -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt

Every time after:

    .venv\Scripts\activate
    python -m streamlit run app.py

Test: `python tests/check_app.py` (should end with ALL TESTS PASSED).
The country map needs an internet connection.

## Where things are
- `app.py` sidebar; `views/` one file per page; `assets/style.css` looks
- `soilwatch/data.py` loading and calculations; `charts.py`, `ui.py` shared pieces
- `raw data/`, `cleaned_data/`, report and `supporting-documents/`: original, unchanged

## Streamlit Community Cloud (later)
Entry file `app.py`; choose Python 3.12 in the advanced settings.

## Report versus data (the app follows the data)
- Recovery figures 205.2 and 3,408.0 are different materials (UK soil, Vietnam bentonite).
- All 192 farms list LDPE (188 LDPE only, 4 LDPE and PVC), not 188.
- Nets are reported only in Vietnam and Sri Lanka; greenhouses mostly in China.
- India mean match quality is 78.6% (supporting document says 70.6%).
- Unit is particles per g dry soil. Some EC values remain uncertain.

## Source
Graf, Chadwick & Jones (2026), https://doi.org/10.5285/c0407da7-acd0-4f5f-a1f3-5516206ba787
Open Government Licence v3. Contains data supplied by UK Centre for Ecology & Hydrology.

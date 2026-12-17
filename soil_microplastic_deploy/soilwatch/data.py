"""All loading and calculations. Read-only: nothing writes to your files."""
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw data"
SOIL = ["pH", "EC", "NH4", "NO3", "DOC", "PO4"]
PRACTICES = ["Irrigation_pipes", "Packaging", "Polytunnels", "Coated_fertiliser_use",
             "Compost_use", "Greenhouses", "Nets"]
# Sample number -> polymer, from Table 9 of the supporting document.
STANDARDS = dict(enumerate(["PET", "PP", "PTFE", "PU", "PC", "PE", "PS", "PA", "PVC"], 1))


@st.cache_data
def read(path):
    """Read a CSV and trim stray spaces. Blank values stay blank."""
    df = pd.read_csv(path, encoding="latin1")
    df.columns = df.columns.str.strip()
    for col in df.select_dtypes("object"):
        df[col] = df[col].str.strip()
    return df


def survey():
    df = read(ROOT / "cleaned_data" / "master_survey_dataset.csv").copy()
    df["log_MP"] = np.log1p(df["MP_number"])  # ln(1 + x) copes with zero
    return df


def polymers():
    return read(RAW / "surveympidentification.csv")


def lab_metadata():
    return read(RAW / "laboratorymetadata.csv")


def std_counts():
    return read(RAW / "standardmpquantification.csv")


def std_ids():
    return read(RAW / "standardpolymerid.csv")


def std_library():
    return read(RAW / "standardpolymerlibrarycomparisonuk.csv")


def describe(df, by):
    """Sample size, median, mean and maximum particle count per group."""
    return df.groupby(by)["MP_number"].agg(["count", "median", "mean", "max"]).reset_index()


def correlations(df):
    """Spearman rho of each soil property with the count (pairwise blanks)."""
    rows = []
    for prop in SOIL:
        pair = df[[prop, "MP_number"]].dropna()
        rows.append((prop, spearmanr(pair[prop], pair["MP_number"]).statistic, len(pair)))
    return pd.DataFrame(rows, columns=["Property", "rho", "n"])


def sites():
    """One row per farm: mean count over depths, plus practice answers."""
    df = survey()
    mean = df.groupby(["Site", "Country"], as_index=False)["MP_number"].mean()
    answers = df.drop_duplicates("Site")[["Site"] + PRACTICES]
    return mean.merge(answers, on="Site", validate="one_to_one")


def practice_table(df):
    rows = []
    for name in PRACTICES:
        g = df.groupby(name)["MP_number"].agg(["median", "count"]).reindex(["Yes", "No"])
        yes, no = g.loc["Yes"], g.loc["No"]
        ratio = yes["median"] / no["median"] if no["median"] > 0 else np.nan
        rows.append((name, yes["count"], yes["median"], no["count"], no["median"], ratio))
    return pd.DataFrame(rows, columns=["Practice", "Yes n", "Yes median", "No n",
                                       "No median", "Median ratio"])


def shares(df):
    out = df["ID"].value_counts().rename_axis("Polymer").reset_index(name="Records")
    out["Percent"] = (100 * out["Records"] / out["Records"].sum()).round(2)
    return out


def iqr_outliers(df):
    """Flag (never remove) counts outside 1.5 x IQR of all samples."""
    q1, q3 = df["MP_number"].quantile([0.25, 0.75])
    low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    return df[(df["MP_number"] < low) | (df["MP_number"] > high)]

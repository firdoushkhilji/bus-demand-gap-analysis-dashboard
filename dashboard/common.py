"""Shared constants, colour helpers and data loading for the dashboard."""
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / "data"

# ---------- palettes: dark green, bright green and grey ----------
# Names kept from the old palette so the pages need no changes: BLACK = dark green, RED = bright green accent.
BLACK, RED, BEIGE, GREY = "#05442a", "#0aa75c", "#e6e3e3", "#a9b2ac"
DARK, GREEN, BAD = BLACK, RED, "#e11d2e"   # BAD (red) is used only for decreases
BLUE, ORANGE, PURPLE = "#0aa75c", "#6fcf97", "#9ad9b6"   # one green family: series that need a second colour use mid and light green
ASSETS = Path(__file__).parent / "assets"
GAP = ["#e9f5ee", "#a9dcc0", "#4cc083", "#0a8f50", "#05442a"]          # pale mint -> dark green (darker = bigger gap)          # pale yellow -> orange -> deep red (hotter = bigger gap)
FREQ = ["#eef3f0", "#c4d9cd", "#86b59d", "#3f7d63", "#0d3b2b"]         # pale grey-green -> deep green (darker = more buses)         # light blue -> navy (more buses = darker)
CLUSTER_COL = {"High frequency, all day": "#05442a", "Low frequency, all day": "#9ad9b6",
               "Morning-peak heavy": "#0aa75c", "Off-peak only": "#6b7d73", "No service": "#d5dbd7"}


def hex2rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def ramp(t, stops):
    """t in 0-1 (array) -> N x 3 uint8 colours interpolated along stops."""
    t = np.clip(np.nan_to_num(t), 0, 1)
    pts = np.array([hex2rgb(s) for s in stops], dtype=float)
    x = np.linspace(0, 1, len(pts))
    return np.stack([np.interp(t, x, pts[:, k]) for k in range(3)], axis=1).astype(np.uint8)


# ---------- data ----------
@st.cache_data
def load():
    df = pd.read_parquet(DATA / "lsoa.parquet")
    # LSOA names are "<local authority> <code>", e.g. "Manchester 014C"
    df["la"] = df["LSOA21NM"].str.rsplit(" ", n=1).str[0]
    return df


@st.cache_data
def components(df):
    """Same normalisation as notebook 02 (winsorise 1-99%, scale 0-1). Higher = worse provision / higher need."""
    raw = pd.DataFrame({
        "access": df["dist_nearest_stop_m"],
        "supply": -np.log1p(df["freq_per_1000"]),
        "density": df["pop_density"],
        "deprivation": df["imd_score"],
    })

    def norm(s):
        a, b = s.quantile([0.01, 0.99])
        return (s.clip(a, b) - a) / (b - a)

    return raw.apply(norm)


def read_csv_optional(name):
    """Read a csv from dashboard/data; None if it is not there (older exports)."""
    p = DATA / name
    return pd.read_csv(p) if p.exists() else None


def logo_svg():
    return (ASSETS / "bus_logo.svg").read_text()

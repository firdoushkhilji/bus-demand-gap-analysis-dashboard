"""Bus Demand and Vehicle Allocation across England (LSOA level).
Run from the project root:  streamlit run dashboard/app.py
Data: dashboard/data/lsoa.parquet (made by notebooks/06_export_dashboard_data.ipynb)
This file is the entry point: shared header, filters and score weights, then the selected page from dashboard/views/.
"""
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as stc
from common import ASSETS, load, components

st.set_page_config(page_title="Bus Demand and Vehicle Allocation", page_icon=str(ASSETS / "bus_icon.png"),
                   layout="wide", initial_sidebar_state="expanded")

st.markdown("""<style>
/* ---- look: dark green, white rounded cards on a soft grey ground ---- */
.hdr{position:fixed;top:0;left:0;right:0;height:3.6rem;z-index:1000000;pointer-events:none;background:linear-gradient(90deg,#05442a 0%,#0a6b3d 50%,#05442a 100%);
  display:flex;align-items:center;justify-content:center;text-align:center;border-bottom:3px solid #0aa75c;box-shadow:0 3px 14px rgba(5,68,42,.25)}
.hdr-t{color:#fff;font-size:1.5rem;font-weight:800;line-height:1.2;letter-spacing:.4px}
@media (max-width:900px){.hdr-t{font-size:1rem}}
.ftr{position:fixed;bottom:0;left:0;right:0;height:2rem;z-index:999979;pointer-events:none;background:#dcd8d8;display:flex;align-items:center;justify-content:center;
  font-size:.72rem;color:#4b564f;text-align:center;padding:0 1rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
[data-testid="stSidebar"]{top:3.6rem!important;height:calc(100vh - 5.6rem)!important}
[data-testid="stHeader"]{height:0!important;min-height:0!important;overflow:visible!important;background:transparent!important;box-shadow:none!important;z-index:1000002!important}
[data-testid="stExpandSidebarButton"]{position:fixed!important;top:.55rem;left:.6rem;z-index:1000001;pointer-events:auto;opacity:1!important;visibility:visible!important}
[data-testid="stExpandSidebarButton"],[data-testid="stExpandSidebarButton"] *{color:#fff!important}
[data-testid="stSidebar"] .stButton>button{font-size:.72rem;padding:.2rem .6rem;min-height:1.9rem;border-radius:12px}
[data-testid="stSidebar"] .stButton>button p{font-size:.72rem}
[data-testid="stRadio"] [role="radiogroup"]{flex-wrap:nowrap!important;gap:.2rem .9rem}
[data-testid="stRadio"] label p,[data-testid="stToggle"] p{white-space:nowrap}
/* tabs: never cut the labels, wrap onto a second line instead */
[data-baseweb="tab-list"]{flex-wrap:wrap!important;gap:.1rem .6rem;overflow:visible!important}
[data-baseweb="tab-list"] button[data-baseweb="tab"]{flex:0 0 auto;white-space:nowrap;max-width:none!important;padding-left:.3rem;padding-right:.3rem}
[data-baseweb="tab-list"] button[data-baseweb="tab"] p{overflow:visible!important;text-overflow:clip!important;max-width:none!important;white-space:nowrap}
[data-baseweb="tab-border"],[data-baseweb="tab-highlight"]{display:none}
button[data-baseweb="tab"][aria-selected="true"]{border-bottom:3px solid #0aa75c}
.block-container{padding-top:5.4rem;padding-bottom:3rem;max-width:100%}
[data-testid="stSidebar"]{background:#fff;border-radius:0;box-shadow:4px 0 24px rgba(0,0,0,.05)}
[data-testid="stSidebar"] .block-container{padding-top:1.2rem}
[data-testid="stSidebarHeader"]{height:2.2rem;min-height:0;padding:.3rem .8rem 0}
[data-testid="stSidebarUserContent"]{padding-top:.3rem!important}
/* KPI tiles */
[data-testid="stMetric"]{background:#fff;border-radius:18px;padding:.8rem 1rem;box-shadow:0 2px 10px rgba(0,0,0,.05)}
[data-testid="stMetricValue"]{font-size:1.55rem;font-weight:800;color:#05442a}
[data-testid="stMetricLabel"] p{font-size:0.74rem;white-space:normal;line-height:1.15;color:#5f6b64}
/* cards: bordered containers, expanders, charts */
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]),
[data-testid="stExpander"]{background:#fff;border:0!important;border-radius:20px!important;box-shadow:0 2px 10px rgba(0,0,0,.05)}
[data-testid="stPlotlyChart"]{background:#fff;border-radius:20px;padding:.4rem;box-shadow:0 2px 10px rgba(0,0,0,.05)}
[data-testid="stDataFrame"]{border-radius:16px;overflow:hidden}
[data-baseweb="select"]>div,[data-testid="stTextInput"] input{border-radius:14px!important;border:0!important;background:#fff!important}
.stButton>button{border-radius:14px;border:0;background:#05442a;color:#fff;font-weight:600}
.stButton>button:hover{background:#0a6b3d;color:#fff}
h3{padding:0 0 .1rem 0!important;margin:0!important}
h4{color:#05442a;border-left:5px solid #0aa75c;padding-left:.6rem!important}
.note{background:#e3f3ea;border-left:4px solid #05442a;border-radius:12px;padding:.55rem .8rem;font-size:.9rem}
/* side navigation: current page is a dark green pill */
a[data-testid="stSidebarNavLink"]{border-radius:14px}
a[data-testid="stSidebarNavLink"][aria-current="page"]{background:#05442a!important;color:#fff!important}
a[data-testid="stSidebarNavLink"][aria-current="page"] *{color:#fff!important}
[data-testid="stAppDeployButton"],[data-testid="stToolbarActions"],[data-testid="stMainMenu"],.stDeployButton,#MainMenu{display:none!important}
</style>""", unsafe_allow_html=True)

try:
    df = load()
except FileNotFoundError:
    st.error("Dashboard data not found. Run notebook 06 (export dashboard data) first, or check that dashboard/data/lsoa.parquet exists.")
    st.stop()
N = components(df)

pages = [
    st.Page("views/overview.py", title="Overview", icon=":material/map:", default=True),
    st.Page("views/priority.py", title="Priority areas", icon=":material/format_list_numbered:"),
    st.Page("views/allocation.py", title="Vehicle allocation", icon=":material/directions_bus:"),
    st.Page("views/patterns.py", title="Service patterns", icon=":material/schedule:"),
    st.Page("views/evaluation.py", title="Evaluation", icon=":material/fact_check:"),
    st.Page("views/about.py", title="Method and limits", icon=":material/info:"),
]
pg = st.navigation({"MENU": pages}, position="sidebar")   # page tabs sit at the top of the side panel; the weights go below them

# ---------- header: banner, then city and area type (apply to every page) ----------
st.markdown('<div class="hdr"><div class="hdr-t">Bus demand and vehicle allocation across England</div></div>'
            '<div class="ftr">MSc dissertation prototype (Coventry University) &middot; not an operational planning tool &middot; open data under the Open Government Licence v3.0</div>',
            unsafe_allow_html=True)
on_about = pg.title == "Method and limits"   # that page covers all of England, so it has no city filter
place, area = "All England", "All"
if not on_about:
    las = ["All England"] + sorted(df["la"].unique())
    pc1, pc2, pc3 = st.columns([1.6, 2.2, 2.4])
    place = pc1.selectbox("City / local authority", las, label_visibility="collapsed", key="place_sel",
                          help="Type to search, e.g. Manchester, Leeds, Bristol. Applies to every page.")
    area = pc2.radio("Area type", ["All", "Urban", "Rural"], horizontal=True, label_visibility="collapsed", key="area_sel")

side_slot = st.sidebar.container()   # page controls (e.g. the map highlight) sit here, between the menu and the weights

# ---------- score weights (sidebar, apply to every page) ----------
DEFAULT_W = {"access": 30, "supply": 30, "density": 20, "deprivation": 20}
with st.sidebar.expander("Adjust score weights", expanded=True):
    st.caption("Move a slider to test whether the worst-served areas change.")
    if st.button("Reset to default weights", use_container_width=True):
        for k in DEFAULT_W:
            st.session_state[f"w_{k}"] = DEFAULT_W[k]
    W = {
        "access": st.slider("Far from a bus stop", 0, 100, DEFAULT_W["access"], key="w_access",
                            help="Distance from the middle of the area to its nearest bus stop. Raise it to put more weight on places with a long walk to a bus."),
        "supply": st.slider("Few buses per person", 0, 100, DEFAULT_W["supply"], key="w_supply",
                            help="Weekday departures per hour for every 1,000 residents (fewer = worse). Raise it to focus on thinly served areas."),
        "density": st.slider("Crowded area", 0, 100, DEFAULT_W["density"], key="w_density",
                             help="Population density. Raise it to favour dense areas where many people share few buses."),
        "deprivation": st.slider("Deprived area", 0, 100, DEFAULT_W["deprivation"], key="w_deprivation",
                                 help="Index of Multiple Deprivation 2025 score. Raise it to give more priority to more deprived areas."),
    }
    if sum(W.values()) == 0:
        st.warning("All weights are 0, so the defaults are used.")
        W = DEFAULT_W
    diag = st.empty()

w = pd.Series(W)[N.columns]
d = df.copy()
# Recompute the gap score with the current weights (they are rescaled to add up to 1)
d["gap"] = (N * (w / w.sum())).sum(axis=1)

# how far do the current weights change the answer? (worst-served 10% of England, against the default weights)
k10 = int(len(d) * 0.10)
w0 = pd.Series(DEFAULT_W)[N.columns]
base_gap = (N * (w0 / w0.sum())).sum(axis=1)
# argsort of the negative score lists the highest-scoring neighbourhoods first
i_now, i_base = np.argsort(-d["gap"].values)[:k10], np.argsort(-base_gap.values)[:k10]
# Share of the default worst-served 10% that is still in the worst 10% with the new weights
same = len(set(i_now) & set(i_base)) / k10
rural_now, rural_base = (d["Urban_rura"].values[i_now] == "Rural").mean(), (d["Urban_rura"].values[i_base] == "Rural").mean()
share = (w / w.sum() * 100).round(0).astype(int)
if (share == pd.Series(DEFAULT_W)[N.columns]).all():
    diag.markdown("**These are the default weights** (30 / 30 / 20 / 20). Move a slider to see how the answer changes.")
else:
    diag.markdown(
        f"**Effective weights:** {share['access']}% / {share['supply']}% / {share['density']}% / {share['deprivation']}%\n\n"
        f"**Same worst-served 10% as the default weights:** {same:.0%}\n\n"
        f"**Rural share of that group:** {rural_now:.0%} (default {rural_base:.0%})")
st.sidebar.caption("The vehicle allocation always uses the default weights.")

# Apply the city and area-type filters; every page works from this filtered "view"
view = d
if place != "All England":
    view = view[view["la"] == place]
if area != "All":
    view = view[view["Urban_rura"] == area]
view = view.copy()
if len(view) == 0:
    st.warning("No neighbourhoods match these filters. Try 'All' area type.")
    st.stop()
if not on_about:
    pc3.caption(f"Showing **{place}** · {len(view):,} neighbourhoods.")

# a refresh (new session) on another page goes back to Overview: click the Overview tab once.
# (Streamlit's frame can't change the browser URL itself, so this uses the in-app navigation link.)
if "_boot" not in st.session_state:
    st.session_state["_boot"] = True
    if pg.title != "Overview":
        stc.html("""<script>
        const doc = window.parent.document; let n = 0;
        const t = setInterval(() => {
          const a = [...doc.querySelectorAll('a[data-testid="stSidebarNavLink"]')].find(x => x.textContent.endsWith("Overview"));
          n++; if (a) { a.click(); clearInterval(t); } else if (n > 40) clearInterval(t);
        }, 150);
        </script>""", height=0)

st.session_state["ctx"] = {"d": d, "view": view, "place": place, "area": area, "N": N, "w": w / w.sum(), "same_top10": same, "side_slot": side_slot}
# Run the page chosen in the side navigation
pg.run()


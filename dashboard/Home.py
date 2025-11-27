# import os
# import requests
# import pandas as pd
# import streamlit as st
# import pydeck as pdk
# from streamlit_autorefresh import st_autorefresh

# # ---------- Page setup ----------
# st.set_page_config(page_title="Disaster Management & Early Warning", layout="wide")
# st.title("🌦️  DisasterAI Dashboard")

# API_URL = os.getenv("API_URL", "http://127.0.0.1:8080")

# # ---------- Auto refresh & timestamp ----------
# refresh_count = st_autorefresh(interval=300000, key="datarefresh")
# st.caption(f"Last updated at {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')} "
#            f"(auto‑refresh #{refresh_count})")
# if st.button("🔄 Refresh data now"):
#     st.rerun()

# # ---------- Tabs for hazards ----------
# tab_flood, tab_tsunami = st.tabs(["🌊 Flood", "🌋 Tsunami"])

# # ---------- Helper function ----------
# def render_hazard_map(hazard: str):
#     """Fetch hazard data, display summary metrics and map."""
#     try:
#         r = requests.get(f"{API_URL}/forecasts/latest?hazard={hazard}&limit=400")
#         data = r.json().get("items", [])
#     except Exception as e:
#         st.warning(f"API request failed: {e}")
#         data = []

#     if not data:
#         st.info(f"No {hazard} data available yet. Start backend server.")
#         return

#     # ---- Flatten data for DataFrame ----
#     df = pd.DataFrame([
#         {
#             "lat":  d["geometry"]["coordinates"][1],
#             "lon":  d["geometry"]["coordinates"][0],
#             "prob": round(d.get("prob", 0.0), 3),
#             "sev":  int(d.get("severity", 0)),
#             "source": d.get("source", "")
#         }
#         for d in data if d.get("geometry")
#     ])

#     # ---- Summary metrics ----
#     avg_risk = round(df["prob"].mean(), 3)
#     high_count = int((df["prob"] >= 0.7).sum())

#     col1, col2, col3 = st.columns(3)
#     with col1:
#         st.metric("Average Risk", avg_risk)
#     with col2:
#         st.metric("High‑Risk Areas (prob≥0.7)", high_count)
#     with col3:
#         st.metric("Total Points", len(df))

#     # ---- Severity legend ----
#     st.markdown(
#         ":green_square: Low    :yellow_square: Medium    :red_square: High",
#         help="Severity color legend"
#     )

#     # ---- Dynamic color scale ----
#     color_expression = "[prob*255, (1-prob)*80, 100, 200]"

#     layer = pdk.Layer(
#         "ScatterplotLayer",
#         data=df,
#         get_position='[lon, lat]',
#         get_fill_color=color_expression,
#         get_radius=1000,
#         pickable=True
#     )

#     # view_state = pdk.ViewState(latitude=13.05, longitude=80.25, zoom=8)

#     if hazard == "flood":
#         view_state = pdk.ViewState(latitude=13.05, longitude=80.25, zoom=8)
#     else:  # tsunami or others
#         view_state = pdk.ViewState(latitude=0, longitude=100, zoom=2)

#     deck = pdk.Deck(
#         layers=[layer],
#         initial_view_state=view_state,
#         tooltip={"text": "Prob: {prob}\nSeverity: {sev}\nSource: {source}"}
#     )
#     st.pydeck_chart(deck)

# # ---------- Tabs content ----------
# with tab_flood:
#     render_hazard_map("flood")

# with tab_tsunami:
#     render_hazard_map("tsunami")

# # ---------- Footer ----------
# st.caption("Page auto‑refreshes every 5 minutes. Click the button above to refresh immediately.")

import os
import requests
import pandas as pd
import streamlit as st
import pydeck as pdk
from streamlit_autorefresh import st_autorefresh

# ---------- Page setup ----------
st.set_page_config(page_title="Disaster Management & Early Warning", layout="wide")
st.title("🌦️  DisasterAI Dashboard")

API_URL = os.getenv("API_URL", "http://127.0.0.1:8080")

# ---------- Auto refresh & timestamp ----------
refresh_count = st_autorefresh(interval=300000, key="datarefresh")
st.caption(f"Last updated at {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')} "
           f"(auto‑refresh #{refresh_count})")
if st.button("🔄 Refresh data now"):
    st.rerun()

# ---------- Tabs ----------
tab_flood, tab_tsunami = st.tabs(["🌊 Flood", "🌋 Tsunami"])

# ---------- Function ----------
def render_hazard_map(hazard: str):
    try:
        r = requests.get(f"{API_URL}/forecasts/latest?hazard={hazard}&limit=400")
        data = r.json().get("items", [])
    except Exception as e:
        st.warning(f"API request failed: {e}")
        data = []

    if not data:
        st.info(f"No {hazard} data available yet. Start backend server.")
        return

    # ---- Flatten ----
    df = pd.DataFrame([
        {
            "lat": d["geometry"]["coordinates"][1],
            "lon": d["geometry"]["coordinates"][0],
            "prob": float(d.get("prob", 0.0)),
            "sev": int(d.get("severity", 0)),
            "source": d.get("source", "")
        }
        for d in data
        if d.get("geometry") and d["geometry"].get("coordinates")
    ])

    if df.empty:
        st.warning("Fetched data has no valid coordinates.")
        return

    # ---- Metrics ----
    avg_risk = round(df["prob"].mean(), 3)
    high_count = int((df["prob"] >= 0.7).sum())
    col1, col2, col3 = st.columns(3)
    col1.metric("Average Risk", avg_risk)
    col2.metric("High‑Risk Areas (prob ≥ 0.7)", high_count)
    col3.metric("Total Points", len(df))

    # ---- Legend ----
    st.markdown(":green_square: Low    :yellow_square: Medium    :red_square: High")

    # ---- Visual Layer ----
    color_expression = "[prob*255, 80, 80, 255]"  # bright red dots
    radius = 800 if hazard == "flood" else 60000  # tsunami dots much larger

    layer = pdk.Layer(
        "ScatterplotLayer",
        data=df,
        get_position='[lon, lat]',
        get_fill_color=color_expression,
        get_radius=radius,
        pickable=True,
    )

    # ---- Map view ----
    if hazard == "flood":
        view_state = pdk.ViewState(latitude=13.05, longitude=80.25, zoom=8)
    else:
        view_state = pdk.ViewState(latitude=0, longitude=100, zoom=1.5)

    deck = pdk.Deck(
        # map_style="mapbox://styles/mapbox/light-v10",  # light style for contrast
        map_style = None,
        initial_view_state=view_state,
        layers=[layer],
        tooltip={"text": "Prob: {prob}\nSeverity: {sev}\nSource: {source}"},
    )

    st.pydeck_chart(deck)

# ---------- Tabs content ----------
with tab_flood:
    render_hazard_map("flood")

with tab_tsunami:
    render_hazard_map("tsunami")

# ---------- Footer ----------
st.caption("Page auto‑refreshes every 5 minutes. Click the button above to refresh manually.")
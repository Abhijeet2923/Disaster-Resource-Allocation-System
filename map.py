import pydeck as pdk
import random
import streamlit as st
import pandas as pd


# ---------------------------
# COLOR FUNCTION
# ---------------------------
def get_color(severity):
    if severity == "High":
        return [255, 0, 0]
    elif severity == "Medium":
        return [255, 165, 0]
    else:
        return [0, 200, 0]

def interpolate(p1, p2, t):
    # p = [lon, lat]
    return [
        p1[0] + (p2[0] - p1[0]) * t,
        p1[1] + (p2[1] - p1[1]) * t
    ]

# ---------------------------
# MAIN MAP FUNCTION
# ---------------------------
def render_map(disasters, drones, severity_filter, status_filter, routes=None):

    # ---------------------------
    # DISASTER COORDINATES (BRAHMAPUR)
    # ---------------------------
    center_lat = 19.3149
    center_lon = 84.7941

    disasters = disasters.copy()
    disasters["latitude"] = [
        center_lat + random.uniform(-0.03, 0.03)
        for _ in range(len(disasters))
    ]

    disasters["longitude"] = [
        center_lon + random.uniform(-0.03, 0.03)
        for _ in range(len(disasters))
    ]

    # ---------------------------
    # FILTER
    # ---------------------------
    filtered = disasters[
        (disasters["severity"].isin(severity_filter)) &
        (disasters["status"].isin(status_filter))
    ].copy()

    if filtered.empty:
        st.warning("No data available for selected filters")
        return

    filtered["color"] = filtered["severity"].apply(get_color)

    # ---------------------------
    # RESOURCE CENTERS (BHUBANESWAR)
    # ---------------------------
    resource_centers = filtered.copy()

    resource_centers["latitude"] = [
        20.2961 + random.uniform(-0.02, 0.02)
        for _ in range(len(resource_centers))
    ]

    resource_centers["longitude"] = [
        85.8245 + random.uniform(-0.02, 0.02)
        for _ in range(len(resource_centers))
    ]

    # ---------------------------
    # DRONES
    # ---------------------------
    if "latitude" not in drones.columns:
        drones = drones.copy()
        drones["latitude"] = [20.2, 20.8, 21.0]
        drones["longitude"] = [85.7, 85.5, 85.9]

    drones = drones.copy()
    drones["latitude"] += [random.uniform(-0.005, 0.005) for _ in range(len(drones))]
    drones["longitude"] += [random.uniform(-0.005, 0.005) for _ in range(len(drones))]

    # ---------------------------
    # LAYERS
    # ---------------------------

    disaster_layer = pdk.Layer(
        "ScatterplotLayer",
        data=filtered,
        get_position='[longitude, latitude]',
        get_fill_color='color',
        get_radius=5000,
        opacity=0.9,
        pickable=True
    )

    resource_layer = pdk.Layer(
        "ScatterplotLayer",
        data=resource_centers,
        get_position='[longitude, latitude]',
        get_fill_color='[0, 120, 255]',
        get_radius=7000,
        pickable=True
    )

    # --- animated drones on routes ---
    animated_drones = []

    if routes is not None and not routes.empty:
        # time factor (0..1) using session counter
        if "tick" not in st.session_state:
            st.session_state.tick = 0
        st.session_state.tick = (st.session_state.tick + 1) % 100
        t = st.session_state.tick / 100.0

        for _, r in routes.iterrows():
            pos = interpolate(r["source"], r["target"], t)
            animated_drones.append({
                "longitude": pos[0],
                "latitude": pos[1]
            })

    # fallback to static drones if no routes
    if animated_drones:
        drone_df = pd.DataFrame(animated_drones)
    else:
        drone_df = drones.copy()

    drone_layer = pdk.Layer(
    "ScatterplotLayer",
    data=drone_df,
    get_position='[longitude, latitude]',
    get_fill_color='[255, 255, 255]',
    get_radius=4500,
    pickable=True
    )

    # subtle heat background
    cluster_layer = pdk.Layer(
        "HeatmapLayer",
        data=filtered,
        get_position='[longitude, latitude]',
        radiusPixels=60,
        opacity=0.2
    )

    # ---------------------------
    # ROUTES (BLACK HIGHLIGHT)
    # ---------------------------
    route_layer = None

    if routes is not None and not routes.empty:
        route_layer = pdk.Layer(
            "LineLayer",
            data=routes,
            get_source_position="source",
            get_target_position="target",
            get_color=[30, 30, 30],   
            get_width=2,
            opacity=0.5
        )

    # ---------------------------
    # VIEW
    # ---------------------------
    view_state = pdk.ViewState(
        latitude=19.8,
        longitude=85.3,
        zoom=7,
        pitch=30
    )

    # ---------------------------
    # TOOLTIP
    # ---------------------------
    tooltip = {
        "html": """
        <div style="padding:10px">
        <b style="color:#00FFFF">{location}</b><br/>
        <b>Type:</b> {type}<br/>
        <b>Severity:</b> {severity}<br/>
        <b>Resources:</b> {resources}<br/>
        <b>Quantity:</b> {quantity}<br/>
        <b>Status:</b> {status}
        </div>
        """,
        "style": {
            "backgroundColor": "#1e1e1e",
            "color": "white",
            "borderRadius": "8px"
        }
    }

    # ---------------------------
    # RENDER
    # ---------------------------
    layers = [cluster_layer, disaster_layer, resource_layer, drone_layer]

    if route_layer:
        layers.insert(0, route_layer) 

    st.pydeck_chart(pdk.Deck(
        map_style= None,  
        layers=layers,
        initial_view_state=view_state,
        tooltip=tooltip
    ))

    # ---------------------------
    # LEGEND
    # ---------------------------
    st.markdown("""
    <div style="
        background-color:#1e1e1e;
        padding:10px;
        border-radius:10px;
        margin-top:10px;
        color:white;
    ">
    <b>Legend:</b><br>
    🔴 High Severity &nbsp;&nbsp;
    🟠 Medium &nbsp;&nbsp;
    🟢 Low &nbsp;&nbsp;
    🔵 Resource Center &nbsp;&nbsp;
    ⚪ Drone &nbsp;&nbsp;
    ⚫ Route
    </div>
    """, unsafe_allow_html=True)
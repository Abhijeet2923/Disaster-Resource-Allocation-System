import streamlit as st
import pandas as pd
from map import render_map
from database import create_connection, get_incidents, get_drones, get_resources
from routes import generate_routes


# ---------------------------
# PAGE CONFIG
# ---------------------------
st.set_page_config(
    page_title="Disaster Response",
    layout="wide"
)

# ---------------------------
# GLOBAL UI STYLING
# ---------------------------
st.markdown("""
<style>
html, body, [class*="css"] {
    font-family: 'Segoe UI', sans-serif;
}

.section-title {
    font-size: 20px;
    font-weight: 600;
    margin-bottom: 8px;
}

.card {
    background-color: #ffffff;
    padding: 16px;
    border-radius: 10px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.05);
    margin-bottom: 15px;
}

div.stButton > button {
    width: 100%;
    border-radius: 6px;
    font-weight: 500;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------
# HEADER
# ---------------------------
st.markdown("<h2 style='margin-bottom:5px;'>Disaster Response Dashboard</h2>", unsafe_allow_html=True)
st.markdown("<p style='color:gray;'>Operational monitoring and resource allocation system</p>", unsafe_allow_html=True)


# ---------------------------
# SESSION STATE
# ---------------------------
if "routes_df" not in st.session_state:
    st.session_state.routes_df = None

if "allocation_df" not in st.session_state:
    st.session_state.allocation_df = None


# ---------------------------
# SIDEBAR
# ---------------------------
st.sidebar.markdown("### Controls")

with st.sidebar.expander("Add New Incident", expanded=False):
    location = st.text_input("Location")
    dtype = st.text_input("Type")
    severity = st.selectbox("Severity", ["Low", "Medium", "High"])
    resources = st.text_input("Resources Needed")
    quantity = st.number_input("Quantity", min_value=1)
    status = st.selectbox("Status", ["Pending", "In Progress", "Completed"])

    if st.button("Add Incident"):
        conn = create_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO incidents (location, type, severity, resources, quantity, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (location, dtype, severity, resources, quantity, status))

        conn.commit()
        conn.close()

        st.success("Incident added successfully")
        st.rerun()

with st.sidebar.expander("Add Resource", expanded=False):

    r_name = st.text_input("Resource Name", key="res_name")
    r_quantity = st.number_input("Quantity", min_value=1, key="res_quantity")
    r_location = st.text_input("Location", key="res_location")

    r_lat = st.number_input("Latitude", format="%.6f", key="res_lat")
    r_lon = st.number_input("Longitude", format="%.6f", key="res_lon")

    if st.button("Add Resource", key="add_res_btn"):
        conn = create_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO resources (name, quantity, location, latitude, longitude)
        VALUES (?, ?, ?, ?, ?)
        """, (r_name, r_quantity, r_location, r_lat, r_lon))

        conn.commit()
        conn.close()

        st.success("Resource added successfully!")
        st.rerun()

# ---------------------------
# LOAD DATA
# ---------------------------
disasters = get_incidents()
drones = get_drones()
resources = get_resources()


# ---------------------------
# METRICS
# ---------------------------
st.markdown("<div class='section-title'>Overview</div>", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Active Disasters", len(disasters))
col2.metric("Pending", len(disasters[disasters["status"] == "Pending"]))
col3.metric("Completed", len(disasters[disasters["status"] == "Completed"]))
col4.metric("Active Drones", len(drones))

st.divider()


# ---------------------------
# FILTERS
# ---------------------------
st.markdown("<div class='section-title'>Filters</div>", unsafe_allow_html=True)

col1, col2 = st.columns(2)

severity_filter = col1.multiselect(
    "Severity",
    disasters["severity"].unique(),
    default=disasters["severity"].unique()
)

status_filter = col2.multiselect(
    "Status",
    disasters["status"].unique(),
    default=disasters["status"].unique()
)


# ---------------------------
# MAP SECTION
# ---------------------------
st.markdown("<div class='section-title'>Geospatial View</div>", unsafe_allow_html=True)

st.markdown("<div class='card'>", unsafe_allow_html=True)

render_map(
    disasters,
    drones,
    severity_filter,
    status_filter,
    st.session_state.routes_df
)

st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------
# RESOURCE SECTION
# ---------------------------
st.markdown("<div class='section-title'>Resource Management</div>", unsafe_allow_html=True)

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Available Resources")
    st.dataframe(resources, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with col2:
    st.markdown("<div class='card'>", unsafe_allow_html=True)

    if st.button("Allocate Resources"):
        allocation_df, routes_df = generate_routes(disasters, resources)

        st.session_state.routes_df = routes_df
        st.session_state.allocation_df = allocation_df

        st.success("Resource allocation completed")

    st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------
# ALLOCATION RESULTS
# ---------------------------
if st.session_state.allocation_df is not None:
    st.markdown("<div class='section-title'>Allocation Results</div>", unsafe_allow_html=True)

    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.dataframe(st.session_state.allocation_df, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------
# DRONE SECTION
# ---------------------------
st.markdown("<div class='section-title'>Drone Operations</div>", unsafe_allow_html=True)

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.dataframe(drones, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with col2:
    st.markdown("<div class='card'>", unsafe_allow_html=True)

    if st.button("Deploy Drone"):
        st.success("Drone deployed")

    if st.button("Recall Drone"):
        st.warning("Drone returning")

    st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------
# PREDICTIONS
# ---------------------------
st.markdown("<div class='section-title'>Risk Predictions</div>", unsafe_allow_html=True)

predictions = [
    ("Zone X", "Flood Risk", "High"),
    ("Zone Y", "Heatwave", "Medium")
]

for zone, risk, prob in predictions:
    with st.expander(zone):
        st.write("Type:", risk)
        st.write("Probability:", prob)
        st.write("Suggested Action: Prepare resources in advance")
import pandas as pd
import streamlit as st

# --- distance (km) ---
import math

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat/2)**2 +
         math.cos(math.radians(lat1)) *
         math.cos(math.radians(lat2)) *
         math.sin(dlon/2)**2)
    return 2 * R * math.asin(math.sqrt(a))

# ---------------------------
# PRIORITY SORT
# ---------------------------
def priority_sort(disasters):
    priority_map = {"High": 3, "Medium": 2, "Low": 1}
    disasters = disasters.copy()
    disasters["priority"] = disasters["severity"].map(priority_map)
    return disasters.sort_values(by="priority", ascending=False)


# ---------------------------
# GENERATE ROUTES + ALLOCATION
# ---------------------------
def generate_routes(disasters, resources):
    routes = []
    allocations = []
    
    # Ensure disasters have coords (keep your existing guard)
    if "latitude" not in disasters.columns:
        disasters = disasters.copy()
        disasters["latitude"] = [19.3 + i*0.01 for i in range(len(disasters))]
        disasters["longitude"] = [84.8 + i*0.01 for i in range(len(disasters))]

    # Ensure resources have coords
    if "latitude" not in resources.columns or "longitude" not in resources.columns:
        raise ValueError("Resources must have latitude/longitude")

    disasters = priority_sort(disasters)

    for _, disaster in disasters.iterrows():
        needed = disaster["quantity"]

        # 🔥 sort resources by distance to this disaster
        resources = resources.copy()
        resources["dist"] = resources.apply(
            lambda r: haversine(r["latitude"], r["longitude"],
                                disaster["latitude"], disaster["longitude"]),
            axis=1
        )
        resources_sorted = resources.sort_values("dist")

        for idx, res in resources_sorted.iterrows():
            if needed <= 0:
                break
            if res["quantity"] <= 0:
                continue

            allocated = min(res["quantity"], needed)

            allocations.append({
                "disaster": disaster["location"],
                "resource": res["name"],
                "allocated": allocated,
                "distance_km": round(res["dist"], 2)
            })

            routes.append({
                "source": [res["longitude"], res["latitude"]],
                "target": [disaster["longitude"], disaster["latitude"]],
                "amount": allocated,
                "distance_km": res["dist"]
            })

            # update original resources DF (by id index)
            resources.loc[resources["id"] == res["id"], "quantity"] -= allocated
            needed -= allocated

        if needed > 0:
            allocations.append({
                "disaster": disaster["location"],
                "resource": "Shortage",
                "allocated": needed,
                "distance_km": None
            })
    return pd.DataFrame(allocations), pd.DataFrame(routes)
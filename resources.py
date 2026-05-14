import pandas as pd



# ---------------------------
# ALLOCATION LOGIC
# ---------------------------
def allocate_resources(disasters, resources):
    """
    Simple greedy allocation:
    Match resources to disasters based on availability
    """

    allocations = []

    for _, disaster in disasters.iterrows():
        needed = disaster["quantity"]

        for idx, res in resources.iterrows():
            if res["quantity"] > 0 and needed > 0:

                allocated = min(res["quantity"], needed)

                allocations.append({
                    "location": disaster["location"],
                    "resource": res["name"],
                    "allocated": allocated
                })

                # update locally
                resources.at[idx, "quantity"] -= allocated
                needed -= allocated

        if needed > 0:
            allocations.append({
                "location": disaster["location"],
                "resource": "Shortage",
                "allocated": needed
            })

    return pd.DataFrame(allocations)
import numpy as np
import pandas as pd
from scipy.optimize import linprog

# Approximate capital coordinates used only for planning distances.
COUNTRY_COORDS = {
    "AT": (48.21, 16.37), "BE": (50.85, 4.35), "BG": (42.70, 23.32),
    "HR": (45.81, 15.98), "CY": (35.19, 33.38), "CZ": (50.08, 14.44),
    "DK": (55.68, 12.57), "EE": (59.44, 24.75), "FI": (60.17, 24.94),
    "FR": (48.86, 2.35), "DE": (52.52, 13.41), "EL": (37.98, 23.73),
    "HU": (47.50, 19.04), "IE": (53.35, -6.26), "IT": (41.90, 12.50),
    "LV": (56.95, 24.11), "LT": (54.69, 25.28), "LU": (49.61, 6.13),
    "MT": (35.90, 14.51), "NL": (52.37, 4.90), "PL": (52.23, 21.01),
    "PT": (38.72, -9.14), "RO": (44.43, 26.10), "SK": (48.15, 17.11),
    "SI": (46.05, 14.51), "ES": (40.42, -3.70), "SE": (59.33, 18.07),
}

HUBS = pd.DataFrame([
    ("ITC4", "Lombardia", 45.46, 9.19, 0.18),
    ("ES51", "Cataluña", 41.39, 2.17, 0.16),
    ("FRK2", "Rhône-Alpes", 45.76, 4.84, 0.13),
    ("DEA1", "Düsseldorf", 51.23, 6.77, 0.15),
    ("NL36", "Zuid-Holland", 51.92, 4.48, 0.11),
    ("PL22", "Śląskie", 50.26, 19.02, 0.11),
    ("DE21", "Oberbayern", 48.14, 11.58, 0.08),
    ("FR10", "Ile de France", 48.86, 2.35, 0.08),
], columns=["hub_code", "hub_name", "lat", "lon", "capacity_share"])

def haversine(lat1, lon1, lat2, lon2):
    radius = 6371
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dlambda / 2) ** 2
    return 2 * radius * np.arcsin(np.sqrt(a))

forecast = pd.read_csv("outputs/regional_forecast_2025_2027.csv")

demand = (
    forecast[forecast["year"] == 2027]
    .nlargest(80, "forecast_thousand_tonnes")
    .reset_index(drop=True)
)
demand["country"] = demand["region_code"].str[:2]
demand["lat"] = demand["country"].map(lambda x: COUNTRY_COORDS[x][0])
demand["lon"] = demand["country"].map(lambda x: COUNTRY_COORDS[x][1])
demand["demand_share"] = (
    demand["forecast_thousand_tonnes"]
    / demand["forecast_thousand_tonnes"].sum()
)

distances = np.array([
    [
        haversine(row.lat, row.lon, hub.lat, hub.lon)
        for hub in HUBS.itertuples()
    ]
    for row in demand.itertuples()
])

def solve(demand_multiplier=1.0, capacity_multiplier=1.0):
    demand_values = demand["demand_share"].to_numpy() * demand_multiplier
    capacities = HUBS["capacity_share"].to_numpy() * 1.10 * capacity_multiplier

    # Variables are demand-region x hub allocation shares.
    cost = distances.flatten()
    a_eq = np.zeros((len(demand), len(demand) * len(HUBS)))
    for i in range(len(demand)):
        a_eq[i, i * len(HUBS):(i + 1) * len(HUBS)] = 1

    a_ub = np.zeros((len(HUBS), len(demand) * len(HUBS)))
    for j in range(len(HUBS)):
        a_ub[j, j::len(HUBS)] = 1

    result = linprog(
        cost,
        A_ub=a_ub,
        b_ub=capacities,
        A_eq=a_eq,
        b_eq=demand_values,
        bounds=(0, None),
        method="highs",
    )
    if not result.success:
        raise RuntimeError(result.message)

    allocation = result.x.reshape(len(demand), len(HUBS))
    utilization = allocation.sum(axis=0) / capacities * 100
    weighted_distance = float((allocation * distances).sum() / demand_values.sum())
    return allocation, utilization, weighted_distance

scenarios = [
    ("Base 2027", 1.00, 1.00),
    ("Demand +10%, same capacity", 1.10, 1.00),
    ("Capacity +10%", 1.00, 1.10),
]

summary = []
base_allocation = None
base_utilization = None

for name, demand_mult, capacity_mult in scenarios:
    allocation, utilization, weighted_distance = solve(demand_mult, capacity_mult)
    summary.append({
        "scenario": name,
        "weighted_avg_distance_km": weighted_distance,
        "max_hub_utilization_pct": utilization.max(),
    })
    if name == "Base 2027":
        base_allocation = allocation
        base_utilization = utilization

summary = pd.DataFrame(summary)
summary.to_csv("outputs/scenario_summary.csv", index=False)

hub_results = HUBS.copy()
hub_results["allocated_share_pct"] = base_allocation.sum(axis=0) * 100
hub_results["utilization_pct"] = base_utilization
hub_results.to_csv("outputs/hub_utilization.csv", index=False)

allocation_rows = []
for i, region in demand.iterrows():
    for j, hub in HUBS.iterrows():
        if base_allocation[i, j] > 0.0001:
            allocation_rows.append({
                "region_code": region["region_code"],
                "region_name": region["region_name"],
                "hub_code": hub["hub_code"],
                "hub_name": hub["hub_name"],
                "allocated_share_pct": base_allocation[i, j] * 100,
                "distance_km": distances[i, j],
            })

pd.DataFrame(allocation_rows).to_csv("outputs/hub_allocation.csv", index=False)

print(summary.to_string(index=False))
print("\nHub utilization")
print(hub_results.to_string(index=False))
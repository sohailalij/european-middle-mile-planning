import pandas as pd

df = pd.read_csv("data/clean_regional_freight.csv")
latest = df[df["year"] == 2024].copy()

for flow in ["loading", "unloading"]:
    part = latest[latest["flow"] == flow]
    print(f"\nTop 15 {flow} regions, 2024")
    print(
        part.nlargest(15, "thousand_tonnes")[
            ["region_code", "region_name", "thousand_tonnes",
             "million_tonne_km", "avg_haul_km", "tonnes_per_journey"]
        ].to_string(index=False)
    )

pivot = latest.pivot_table(
    index=["region_code", "region_name"],
    columns="flow",
    values="thousand_tonnes",
    aggfunc="sum",
).fillna(0)
pivot["net_loading"] = pivot["loading"] - pivot["unloading"]
pivot["imbalance_pct"] = pivot["net_loading"] / pivot[["loading", "unloading"]].max(axis=1) * 100

print("\nLargest net-loading regions")
print(pivot.nlargest(15, "net_loading").to_string())

print("\nLargest net-unloading regions")
print(pivot.nsmallest(15, "net_loading").to_string())

pivot.reset_index().to_csv("outputs/regional_imbalance_2024.csv", index=False)
import matplotlib.pyplot as plt
import pandas as pd

clean = pd.read_csv("data/clean_regional_freight.csv")
forecast = pd.read_csv("outputs/regional_forecast_2025_2027.csv")
imbalance = pd.read_csv("outputs/regional_imbalance_2024.csv")
hubs = pd.read_csv("outputs/hub_utilization.csv")
allocation = pd.read_csv("outputs/hub_allocation.csv")
scenarios = pd.read_csv("outputs/scenario_summary.csv")

latest = clean[(clean["year"] == 2024) & (clean["flow"] == "loading")]
top = latest.nlargest(12, "thousand_tonnes").sort_values("thousand_tonnes")

plt.figure(figsize=(10, 6))
plt.barh(top["region_name"], top["thousand_tonnes"] / 1000)
plt.xlabel("Million tonnes loaded, 2024")
plt.title("Top European freight-loading regions")
plt.tight_layout()
plt.savefig("outputs/top_loading_regions.png", dpi=200)
plt.close()

net = pd.concat([
    imbalance.nlargest(8, "net_loading"),
    imbalance.nsmallest(8, "net_loading"),
]).sort_values("net_loading")

plt.figure(figsize=(10, 7))
colors = ["#c0392b" if x < 0 else "#2471a3" for x in net["net_loading"]]
plt.barh(net["region_name"], net["net_loading"] / 1000, color=colors)
plt.axvline(0, color="black", linewidth=1)
plt.xlabel("Net loading, million tonnes")
plt.title("Regional freight imbalance, 2024")
plt.tight_layout()
plt.savefig("outputs/regional_imbalance.png", dpi=200)
plt.close()

plt.figure(figsize=(10, 5))
plt.barh(hubs["hub_name"], hubs["utilization_pct"])
plt.axvline(90, color="red", linestyle="--", label="90% risk threshold")
plt.xlabel("Hub utilization (%)")
plt.title("Base 2027 hub utilization")
plt.legend()
plt.tight_layout()
plt.savefig("outputs/hub_utilization.png", dpi=200)
plt.close()

with pd.ExcelWriter(
    "outputs/european_middle_mile_planning_workbook.xlsx",
    engine="openpyxl",
) as writer:
    clean.to_excel(writer, sheet_name="Clean regional freight", index=False)
    imbalance.to_excel(writer, sheet_name="Imbalance 2024", index=False)
    forecast.to_excel(writer, sheet_name="Forecast 2025-2027", index=False)
    hubs.to_excel(writer, sheet_name="Hub utilization", index=False)
    allocation.to_excel(writer, sheet_name="Hub allocation", index=False)
    scenarios.to_excel(writer, sheet_name="Scenarios", index=False)

print("Created 3 charts and the Excel workbook in outputs/")
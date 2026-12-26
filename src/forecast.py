import numpy as np
import pandas as pd

df = pd.read_csv("data/clean_regional_freight.csv")
df = df[~df["region_code"].str.endswith("XX")]

demand = (
    df.pivot_table(
        index=["year", "region_code", "region_name"],
        columns="flow",
        values="thousand_tonnes",
        aggfunc="sum",
    )
    .fillna(0)
    .reset_index()
)

demand["total_handled_thousand_tonnes"] = (
    demand["loading"] + demand["unloading"]
)

rows = []

for (code, name), group in demand.groupby(["region_code", "region_name"]):
    group = group.sort_values("year")

    if len(group) < 3:
        continue
    if group["total_handled_thousand_tonnes"].min() <= 0:
        continue

    x = group["year"].to_numpy(dtype=float)
    y = np.log(group["total_handled_thousand_tonnes"].to_numpy(dtype=float))

    slope, _ = np.polyfit(x, y, 1)
    slope = np.clip(slope, -0.05, 0.05)  # cap annual trend at +/-5%

    base_year = group["year"].max()
    base_value = group.loc[
        group["year"] == base_year,
        "total_handled_thousand_tonnes",
    ].iloc[0]

    for year in [2025, 2026, 2027]:
        rows.append(
            {
                "region_code": code,
                "region_name": name,
                "year": year,
                "forecast_thousand_tonnes": base_value
                * np.exp(slope * (year - base_year)),
                "annual_trend_pct": (np.exp(slope) - 1) * 100,
            }
        )

forecast = pd.DataFrame(rows)
forecast.to_csv("outputs/regional_forecast_2025_2027.csv", index=False)

print(forecast.groupby("year")["forecast_thousand_tonnes"].sum().to_string())
print("\nTop 15 forecast regions, 2027")
print(
    forecast[forecast["year"] == 2027]
    .nlargest(15, "forecast_thousand_tonnes")
    .to_string(index=False)
)
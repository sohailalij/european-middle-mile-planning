import pandas as pd

EU_COUNTRIES = {
    "AT","BE","BG","HR","CY","CZ","DK","EE","FI","FR","DE","EL","HU",
    "IE","IT","LV","LT","LU","MT","NL","PL","PT","RO","SK","SI","ES","SE"
}

def clean(filename, region_col, region_name_col, flow):
    df = pd.read_csv(f"data/raw/{filename}", low_memory=False)
    df = df[
        df["geo"].isin(EU_COUNTRIES)
        & df[region_col].astype(str).str.len().eq(4)
        & df[region_col].astype(str).str[:2].isin(EU_COUNTRIES)
        & df["TIME_PERIOD"].between(2015, 2024)
        & df["unit"].isin(["THS_T", "MIO_TKM", "THS_JRNY"])
    ].copy()

    grouped = (
        df.groupby(
            ["TIME_PERIOD", region_col, region_name_col, "unit"],
            as_index=False,
        )["OBS_VALUE"]
        .sum(min_count=1)
        .pivot_table(
            index=["TIME_PERIOD", region_col, region_name_col],
            columns="unit",
            values="OBS_VALUE",
            aggfunc="sum",
        )
        .reset_index()
        .rename(columns={
            "TIME_PERIOD": "year",
            region_col: "region_code",
            region_name_col: "region_name",
            "THS_T": "thousand_tonnes",
            "MIO_TKM": "million_tonne_km",
            "THS_JRNY": "thousand_journeys",
        })
    )
    grouped["flow"] = flow
    return grouped

loading = clean(
    "road_go_ta_rl.csv",
    "c_load",
    "Country/region of loading/embarking",
    "loading",
)
unloading = clean(
    "road_go_ta_ru.csv",
    "c_unload",
    "Country/region of unloading/disembarking",
    "unloading",
)

cleaned = pd.concat([loading, unloading], ignore_index=True)
cleaned["avg_haul_km"] = (
    cleaned["million_tonne_km"] * 1_000_000
    / (cleaned["thousand_tonnes"] * 1_000)
)
cleaned["tonnes_per_journey"] = (
    cleaned["thousand_tonnes"] / cleaned["thousand_journeys"]
)

cleaned.to_csv("data/clean_regional_freight.csv", index=False)
print(cleaned.shape)
print(cleaned.groupby(["flow", "year"]).size().to_string())
print(cleaned.head().to_string(index=False))
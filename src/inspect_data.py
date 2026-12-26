import pandas as pd

df = pd.read_csv("data/raw/road_go_ta_rl.csv", low_memory=False)
df = df[(df["TIME_PERIOD"] == 2024) & (df["unit"] == "THS_T")]

print(
    df.groupby(["geo", "Geopolitical entity (reporting)"], as_index=False)["OBS_VALUE"]
    .sum()
    .sort_values("OBS_VALUE", ascending=False)
    .to_string(index=False)
)
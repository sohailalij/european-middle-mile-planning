# European Middle Mile Network Planning

## Objective
Use real Eurostat road-freight data to identify major European freight regions,
measure loading/unloading imbalance, forecast regional handled volume to 2027,
and test how hub capacity affects weighted planning distance.

## Data
- Eurostat `road_go_ta_rl`: annual road freight by region of loading
- Eurostat `road_go_ta_ru`: annual road freight by region of unloading
- Analysis period: 2022-2024
- Geography: EU NUTS2 regions
- Measures: thousand tonnes, million tonne-kilometres, thousand journeys

The EU aggregate and NUTS1/NUTS3 levels were removed to prevent double counting.
Loading plus unloading is reported as handled volume because the same freight can
appear in both flows.

## Method
1. Cleaned 2.8 million raw Eurostat records into regional loading and unloading KPIs.
2. Calculated average haul distance and tonnes per journey.
3. Measured net loading imbalance by region for 2024.
4. Forecast 2025-2027 handled volume using region-level log-trend models,
   with annual trend capped at +/-5%.
5. Allocated the top 80 forecast demand regions across 8 candidate hubs using
   Python linear programming under hub-capacity constraints.
6. Compared base, demand +10% with unchanged capacity, and capacity +10% scenarios.

## Key findings
- Lombardia, Cataluña, Andalucía, and Comunitat Valenciana were the largest
  freight-loading regions in 2024.
- Warszawski stołeczny, Comunidad de Madrid, and Ile de France were major
  net-unloading regions, indicating stronger inbound than outbound freight.
- Base 2027 weighted planning distance was 464 km.
- Demand +10% with unchanged capacity increased weighted distance to 496 km.
- Capacity +10% reduced weighted distance to 441 km.
- Cataluña, Düsseldorf, Zuid-Holland, Śląskie, Oberbayern, and Ile de France
  reached 100% modeled utilization in the base plan, while Lombardia and
  Rhône-Alpes retained spare capacity.

## Planning assumptions and limitations
- Eurostat publishes loading and unloading regions separately, not linked
  origin-destination lanes for road freight.
- Candidate hubs, capacity shares, and capital-coordinate distances are planning
  assumptions, not observed Amazon network data.
- The forecast uses only 2022-2024 regional history, so it is a trend scenario,
  not a long-term causal forecast.
- Results support network-planning discussion and sensitivity analysis; they do
  not represent professional Amazon or carrier operations.

## Tools
Python, pandas, NumPy, SciPy, Matplotlib, Excel

## Visuals
![Top loading regions](outputs/top_loading_regions.png)

![Regional imbalance](outputs/regional_imbalance.png)

![Hub utilization](outputs/hub_utilization.png)


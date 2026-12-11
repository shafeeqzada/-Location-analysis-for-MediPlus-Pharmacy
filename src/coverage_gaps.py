import os , sys
import pandas as pd
import math
path = "output/demand_by_area.csv"

if not os.path.exists(path):
    print("ERROR: file nahi mili - >", path , "(pehle pyhton src/demand.map.py chalao)")
    sys.exit(1)

demand = pd.read_csv(path) 

for col in ["area", "lon", "lat", "monthly_orders", "chronic_share_pct", "distance_km", "status"]:
    if col not in demand.columns:
        print("ERROR: column nahi hai ->", col)
        sys.exit(1)
        
if len(demand) == 0:
    print("ERROR: Demand file khali hai")
    sys.exit(1)

gaps = demand[demand.status == "gap"].copy()

total_orders = demand.monthly_orders.sum()
gap_order =  gaps.monthly_orders.sum()

print("gaps", len(gaps))
print("gap order", gap_order)
print("gap share", round(gap_order/total_orders * 100, 1))

chronic_list = []
for _ , row in gaps.iterrows():
    value = row.monthly_orders * row.chronic_share_pct / 100
    chronic_list.append(round(value))

gaps["chronic_orders"] = chronic_list
gaps = gaps.sort_values("chronic_orders",ascending = False)
print(gaps[["area", "monthly_orders", "chronic_share_pct", "chronic_orders"]])

tiers = []
action = []

for _ , row in gaps.iterrows():
    if row.distance_km <= 1.5:
        tiers.append("near")
        action.append("home delivery or promotion")

    elif row.distance_km <=5:
        tiers.append("far")
        action.append("consider new branch or delivery points")

    else:
        tiers.append("remote")
        action.append("strong case for new branch")

gaps["tiers"] = tiers 
gaps["suggested_action"] = action

os.makedirs("output", exist_ok = True)
gaps.to_csv("output/coverage_gaps.csv", index = False)

print(gaps[["area", "distance_km", "tiers", "suggested_action"]])


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = p2-p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))

COVERAGE_KM = 0.8
covered_orders =demand.loc[demand.status != "gap", "monthly_orders"].sum()
before_share = covered_orders / total_orders * 100
print("covered share in %:", round(before_share, 1))


results = []

for _, site in gaps.iterrows():
    gained = 0

    for _, other in gaps.iterrows():
        d = haversine_km(site["lat"], site["lon"], other["lat"], other["lon"])
        if d <= COVERAGE_KM:
            gained = gained + other["monthly_orders"]

    after_share = (covered_orders + gained) / total_orders * 100

    results.append({
        "site": site["area"],
        "orders_gained": gained,
        "covered_share_after": round(after_share, 1)
    })


whatif = pd.DataFrame(results)
whatif = whatif.sort_values("orders_gained", ascending=False)
whatif.to_csv("output/new_branch_whatif.csv", index=False)

print(whatif)                                    

import matplotlib.pyplot as plt

tier_colors = {"near": "gold", "far": "orange", "remote": "red"}

bar_colors = []
for tier in gaps["tiers"]:
    bar_colors.append(tier_colors[tier])

plt.figure(figsize=(9, 5))
plt.bar(gaps["area"], gaps["chronic_orders"], color=bar_colors)   
plt.xticks(rotation=30, ha="right")                    
plt.ylabel("chronic orders per month")
plt.title("MediPlus coverage gaps - priority")
plt.tight_layout()


plt.savefig("output/coverage_gaps.png", dpi=130)
print("chart save ho gaya")
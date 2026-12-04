import pandas as pd
import os , sys
import matplotlib.pyplot as plt
import subprocess
import tempfile

# agar input file na mile to saaf message do, crash nahi
for path in ["output/geocoded.csv", "data/demand_sample.csv"]:
    if not os.path.exists(path):
        print("ERROR: file nahi mili ->", path)
        sys.exit(1)

branches = pd.read_csv("output/geocoded.csv")

demand = pd.read_csv("data/demand_sample.csv")
# agar demand file khaali ho to rok do
if len(demand) == 0:
    print("ERROR: demand file khaali hai")
    sys.exit(1)

demand["reason"] = ""
demand.loc[demand["lat"].isna() | demand["lon"].isna(), "reason"] = "missing coordinates"
demand.loc[demand["monthly_orders"].isna() | (demand["monthly_orders"] <= 0), "reason"] = "orders missing or <=0"

rejected = demand[demand["reason"] != ""]
good = demand[demand["reason"] == ""].copy()

print("rejected:", len(rejected))
print("good:", len(good))
print(rejected[["area", "reason"]])

import math
def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))

branches = branches.dropna(subset = ["lat", "lon"])   
name = []
dists = []
for _, row in good.iterrows():
    best_name = None
    best_dist = 999999
    for _, b in branches.iterrows():
        d = haversine_km(row["lat"], row["lon"], b["lat"], b["lon"])
        if d < best_dist:
            best_dist = d
            best_name = b["branch_name"]

    name.append(best_name)
    dists.append(round(best_dist, 2))
    
good["nearest_branch"] = name
good["distance_km"] = dists

print(good[["area", "nearest_branch", "distance_km"]])

Coverage_km = 0.8
statuses = []
for _, row in good.iterrows():
    match = branches[branches["branch_name"] == row["nearest_branch"]]
    precision = match["precision"].iloc[0]

    if row.distance_km > Coverage_km:
        status = "gap"
    elif precision == "area":
        status = "covered_uncertain"
    else:
        status = "covered"


    statuses.append(status)

good["status"] = statuses

print(good["status"].value_counts())
print(good[["area", "distance_km", "status"]])


os.makedirs("output", exist_ok = True)

good.to_csv("output/demand_by_area.csv", index = False)
rejected.to_csv("output/demand_rejected.csv", index = False)

plt.figure(figsize=(10,8))
colors = {"covered": "green", "covered uncertain" : "orange", "gap": "red"}

for status in colors:
    part = good[good["status"] == status]
    plt.scatter(part["lon"], part["lat"],
    s = part["monthly_orders"] /12,
    c = colors[status], alpha = 0.5 , label = status )

plt.scatter(branches["lon"], branches["lat"], marker = "^", s = 70 , c = "black" , label = "branch")  

for _, row in good.iterrows():
    plt.annotate(row["area"] ,( row["lat"], row["lon"]), fontsize = 7)

plt.title("MediPlus Pharmacy - demand vs branches")  
plt.xlabel("longitude")
plt.ylabel("latitude")
plt.legend()

# map ko PNG file mein save kiya
plt.savefig("output/demand_map.png", dpi=130)
print("map save ho gaya")
print(good[good["area"] == "Orangi Town"][["area", "lat", "lon", "nearest_branch", "distance_km", "status"]])





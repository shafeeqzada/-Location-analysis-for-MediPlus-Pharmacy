import os , sys
import pandas as pd
import math

gaps_path = "output/coverage_gaps.csv"
sites_path = "data/candidate_sites.csv"

for path in [gaps_path , sites_path]:
    if not os.path.exists(path):
        print("ERROR: file nahi mili", path)
        sys.exit(1)

gaps = pd.read_csv(gaps_path)
sites = pd.read_csv(sites_path)        

required_columns = [
    "site_name", "lat", "lon", "monthly_rent_pkr", "near_clinic", "competitors_500m"
]
for col in required_columns:
    if col not in sites.columns:
        print("ERROR: candidate file me column nahi mili->", col)
        sys.exit(1)

if gaps.empty or sites.empty:
    print("ERROR: csv file empty hai")
    sys.exit(1)

rejected = sites[
    sites["lat"].isna() |
    sites["lon"].isna() |
    sites["monthly_rent_pkr"].isna() |
    (sites["monthly_rent_pkr"]<=0)
    ].copy()             

good = sites.drop(rejected.index).copy()

print("Gap areas:", len(gaps))
print("Candidates:", len(sites))
print("Rejected:", len(rejected))
print("Good:", len(good))

print(rejected[["site_name"]])

def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp/2) **2 + math.cos(p1) * math.cos(p2) * math.sin(dl/2) ** 2
    return 2 * r * math.asin(math.sqrt(a))

COVERAGE_KM = 0.8
gained_list = []
for _, site in good.iterrows():
    gained = 0

    for _ , g in gaps.iterrows():
        d = haversine_km(site["lat"], site["lon"], g["lat"], g["lon"])
        if d <= COVERAGE_KM:
            gained = gained + g["monthly_orders"]

    gained_list.append(gained)    

good["gap_orders_in_reach"] = gained_list
print(good[["candidate_id", "site_name", "gap_orders_in_reach"]])


BASE_CAPTURE = 0.25        # gap orders ka kitna hissa MediPlus jeetegi
CLINIC_BONUS = 0.05        # clinic paas ho to zyada
COMPETITOR_PENALTY = 0.02  # har competitor par kam
MIN_CAPTURE = 0.05         # capture is se neeche nahi jayega
AVG_ORDER_PKR = 1500       # ek order ki average qeemat
MARGIN = 0.18              # gross profit (18%)
FIXED_COST_PKR = 100000    # staff + bijli, har mahine
SETUP_COST_PKR = 2500000   # dukaan banane ka kharcha

capture_list = []
new_orders_list = []
profit_list = []
payback_list = []

for _ , site in good.iterrows():
    # 1. Capture rate
    capture = BASE_CAPTURE
    if site["near_clinic"] == "yes":
        capture = capture + CLINIC_BONUS
    capture = capture - COMPETITOR_PENALTY  * site["competitors_500m"]
    if capture < MIN_CAPTURE:
        capture = MIN_CAPTURE

    
    # 2. naye orders, revenue, gross profit
    new_orders = site["gap_orders_in_reach"] * capture 
    revenue = new_orders * AVG_ORDER_PKR
    gross_profit = revenue * MARGIN

    # 3. munafa = gross profit - kiraya - fixed kharcha
    profit = gross_profit - site["monthly_rent_pkr"] - FIXED_COST_PKR

    # 4. payback (sirf tab jab munafa positive ho)
    if profit > 0:
        payback = round(SETUP_COST_PKR /profit, 1) 

    else:
        payback  = None

    capture_list.append(round(capture, 2))
    new_orders_list.append(round(new_orders,2))
    profit_list.append(round(profit))
    payback_list.append(payback)

good["capture_rate"] = capture_list
good["new_orders"] = new_orders
good["monthly_profit_pkr"] = profit_list
good["payback_months"] = payback_list

print(good[["candidate_id", "capture_rate", "new_orders", "monthly_profit_pkr", "payback_months"]])

PAYBACK_LIMIT_MONTHS = 24
ranked = good.sort_values("monthly_profit_pkr", ascending = False)

seen_areas = []
roles = []
verdicts = []
for _, row in ranked.iterrows():
    # is area ka pehla (sab se munafe wala) "best", baqi "alternative"
    if row["area"] in seen_areas:
        roles.append("alternative")
    else:
        roles.append("best_in_area")
        seen_areas.append(row["area"])

    # faisla: reject / recommend / hold
    if row["monthly_profit_pkr"] <=0:
        verdicts.append("reject")
    elif row["payback_months"] <= PAYBACK_LIMIT_MONTHS:
        verdicts.append("recommend")
    else:
        verdicts.append("hold")

ranked["roles"] = roles
ranked["verdicts"] = verdicts

os.makedirs("output", exist_ok = True)
ranked.to_csv("output/new_location_options.csv", index = False)

print(ranked[["candidate_id", "area", "monthly_profit_pkr", "payback_months", "roles", "verdicts"]])

import matplotlib.pyplot as plt

colors = { "recommend" : "green", "hold" : "orange", "reject":"red"}
bar_colors = []
for verdicts in ranked["verdicts"]:
    bar_colors.append(colors[verdicts])

plt.figure(figsize=(9,5))
plt.bar(ranked["candidate_id"], ranked["monthly_profit_pkr"], color = bar_colors)
plt.axhline(0, color = "black", linewidth = 0.8)
plt.ylabel("monthly profit(PKR)")
plt.title("MediPlus New Location Opion")
plt.tight_layout()
plt.savefig("output/new_location_options.png", dpi = 30)
print("chart saved")    

def profit_at(site, base):
    capture = base
    if site["near_clinic"] == "yes":
        capture = capture + CLINIC_BONUS
    capture = capture - COMPETITOR_PENALTY * site["competitors_500m"]
    if capture <= MIN_CAPTURE:
        capture = MIN_CAPTURE
    revenue = site["gap_orders_in_reach"] * capture * AVG_ORDER_PKR
    return revenue * MARGIN - site["monthly_rent_pkr"] - FIXED_COST_PKR

print("----SENSITIVITY----") 
# 3 alag andaze: kam, beech wala, zyada 
for base in [0.15, 0.25, 0.35]:
    # is base par har dukaan ka munafa
    profits = []
    for _, site in good.iterrows():
        profits.append(profit_at(site, base))
    good["profit"] = profits
    # sab se zyada munafa wali dukaan
    top = good.sort_values("profit", ascending = False).iloc[0]

    # kitni dukaanein "recommend" hain (munafa positive, payback 24 mahine ya kam)
    recommend = 0
    for p in profits:
        if p > 0 and SETUP_COST_PKR / p <= PAYBACK_LIMIT_MONTHS:
            recommend = recommend + 1

    print("base", base, "| top:", top["candidate_id"], "| profit:", round(top["profit"]), "| recommend:", recommend)        
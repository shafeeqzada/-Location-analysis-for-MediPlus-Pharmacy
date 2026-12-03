import pandas as pd

result = pd.read_csv("output/demand_by_area.csv")
rejected = pd.read_csv("output/demand_rejected.csv")

orangi = result[result["area"] == "Orangi Town"].iloc[0]
assert orangi["status"] == "gap"
assert orangi["distance_km"] > 0.8
print(len(rejected))
print(rejected[["area", "reason"]])
pechs= result[result["area"] == "PECHS"].iloc[0]
assert pechs["status"] == "covered"

assert len(rejected) == 2
assert "Test Bad Orders" in rejected["area"].values

print("sare test pass")

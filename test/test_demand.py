import pandas as pd
import os
import sys
import subprocess
import tempfile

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

script = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src", "demand_map.py"))


with tempfile.TemporaryDirectory() as empty_folder:
    r = subprocess.run([sys.executable, script], cwd=empty_folder, capture_output=True, text=True)

output = r.stdout + r.stderr
assert r.returncode == 1                  
assert "file nahi mili" in output     
assert "Traceback" not in output 


print("sare test pass")

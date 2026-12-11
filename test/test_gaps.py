import os
import sys
import subprocess
import tempfile
import pandas as pd

# coverage_gaps.py ke output files padho
gaps = pd.read_csv("output/coverage_gaps.csv")
whatif = pd.read_csv("output/new_branch_whatif.csv")

# TEST 1 (main path): sab se zyada priority Orangi Town ki honi chahiye
assert gaps.iloc[0]["area"] == "Orangi Town"

# TEST 2 (main path): Saddar sirf 0.91 km door hai, to tier near; Surjani 8 km door, to remote
saddar = gaps[gaps["area"] == "Saddar"].iloc[0]
assert saddar["tiers"] == "near"
surjani = gaps[gaps["area"] == "Surjani Town"].iloc[0]
assert surjani["tiers"] == "remote"

# TEST 3 (main path): nayi branch ka best what-if Orangi Town ho, aur covered share 71.8% se badhe
assert whatif.iloc[0]["site"] == "Orangi Town"
assert whatif.iloc[0]["covered_share_after"] > 71.8

# chart file ban chuki ho
assert os.path.exists("output/coverage_gaps.png")

# TEST 4 (failure path): input file na ho to saaf ERROR message aaye, traceback nahi
script = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src", "coverage_gaps.py"))
with tempfile.TemporaryDirectory() as empty_folder:
    r = subprocess.run([sys.executable, script], cwd=empty_folder, capture_output=True, text=True)

output = r.stdout + r.stderr
assert r.returncode == 1
assert "file nahi mili" in output
assert "Traceback" not in output

print("Saare tests pass")
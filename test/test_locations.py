import os
import sys
import subprocess
import tempfile
import pandas as pd

options = pd.read_csv("output/new_location_options.csv")
# TEST 1 (main path): sab se zyada munafe wali dukaan C01 (Orangi) ho, aur faisla recommend
top = options.iloc[0]
assert top["candidate_id"] == "C01"
assert top["verdicts"] == "recommend"

# TEST 2 (main path): Saddar (C06) mehnga hai, to reject
saddar = options[options["candidate_id"] == "C06"].iloc[0]
assert saddar["verdicts"] == "reject"

# TEST 3 (main path): Orangi Town mein 2 options hain, magar "best" sirf 1 ho
orangi = options[options["area"] == "Orangi Town"]
assert len(orangi) == 2
assert (orangi["roles"] == "best_in_area").sum() == 1

# TEST 4 (failure path): ghalat rows (C10 kiraya -1, C11 coordinates nahi) result mein na hon
assert "C10" not in options["candidate_id"].values
assert "C11" not in options["candidate_id"].values

# TEST 5 (failure path): input file na ho to saaf ERROR message aaye, traceback nahi
script = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src", "new_locations.py"))
with tempfile.TemporaryDirectory() as empty_folder:
    r = subprocess.run([sys.executable, script], cwd = empty_folder, capture_output = True , text = True)

output = r.stdout + r.stderr
assert r.returncode == 1
assert "file nahi mili" in output
assert "Tracebcak" not in output

print("sare test pass")
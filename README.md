# MediPlus Pharmacy - Task 1: Geocode Addresses

Branch addresses (Karachi) ko latitude/longitude mein badalta hai, aur har result ke saath precision likhta hai.

## How to run

    pip install -r requirements.txt
    python src/geocode.py
    python test/test_geocode.py

Input files: data/branches_sample.csv and data/gazetteer_karachi.csv
Output files: output/geocoded.csv and output/rejected.csv

## Result (sample data)

- 23 rows in file: 4 rejected (empty id, empty address, duplicate id, too short address)
- 19 valid rows: street-level 10, area-level 7, no match 2

## Decision and trade-off

Decision: every result gets a precision tag (street, area or none).

Why: pharmacy catchments are small (about 500-800 m), and an area centre can be several km away from the real branch.

Trade-off: area-level branches cannot be used for precise analysis until a GPS pin is added.

## Tests

- Main path: Tariq Road branch gets street-level coordinates inside Karachi.
- Failure path: empty address row is rejected, and the Lahore branch gets no match.
- Missing input file gives a clear error message instead of a crash.

## Limitations

Coordinates are approximate, and misspelled addresses will not match.



## Task 2: Maps of demand

Compares monthly orders per Karachi area with the nearest MediPlus branch from Task 1, and draws a bubble map showing where demand is far from a branch.

### How to run

    pip install -r requirements.txt
    python src/demand_map.py
    python test/test_demand.py

Input: output/geocoded.csv (from Task 1) and data/demand_sample.csv
Output: output/demand_by_area.csv, output/demand_rejected.csv, output/demand_map.png

### Result (sample data)

- 18 rows: 2 rejected (negative orders, missing coordinates), 16 valid
- Status: covered 4, covered_uncertain 6, gap 6
- Biggest gaps (by orders): Orangi Town, Baldia Town, Surjani Town

### Decision and trade-off

Decision: an area is "covered" only if a branch is within 0.8 km (about a 10 minute walk). If that branch has only area-level precision from Task 1, the status is "covered_uncertain", not "covered".

Why: an area-level branch location can be off by several km, so calling it covered would be misleading.

Trade-off: straight-line distance is shorter than the real road distance, so real coverage is a bit lower. The static PNG works offline but has no street background or zoom.

### Tests

- Main path: Orangi Town is a gap (far from every branch), PECHS is covered (street-level branch within 0.8 km).
- Failure path: rows with negative orders or missing coordinates are rejected.
- A missing input file gives a clear error message instead of a crash.

### Limitations

Demand numbers are synthetic (not real sales data), and area coordinates are approximate.


## Task 3: Coverage gaps

Takes the "gap" areas from Task 2, ranks them by value, groups them by distance, and tests what one new branch would change.

### How to run

    pip install -r requirements.txt
    python src/coverage_gaps.py
    python test/test_gaps.py

Input: output/demand_by_area.csv (from Task 2)
Output: output/coverage_gaps.csv, output/new_branch_whatif.csv, output/coverage_gaps.png

### Result (sample data)

- 6 gap areas, 25,100 monthly orders (28.2% of all orders)
- Priority order: Orangi Town, Baldia Town, Surjani Town, Saddar, Landhi, Gulshan-e-Maymar
- Tiers: 1 near (Saddar), 1 far (Orangi Town), 4 remote
- What-if: one new branch in Orangi Town raises covered orders from 71.8% to 79.9%

### Decision and trade-off

Decision: gaps are ranked by chronic orders (monthly orders x chronic share), not by raw orders. Each gap also gets a tier: near (up to 1.5 km) suggests home delivery or promotion, far and remote suggest a new branch.

Why: chronic customers (blood pressure, diabetes) come back every month, so they are worth more to a neighbourhood pharmacy than one-off purchases. A gap only 0.9 km away may not need a new branch at all.

Trade-off: acute and over-the-counter demand is ignored in the ranking, there is no competitor data, and the tier limits (1.5 km and 5 km) are judgement calls.

### Tests

- Main path: Orangi Town ranks first, Saddar is near, Surjani Town is remote, and the best what-if site is Orangi Town.
- Failure path: a missing input file gives a clear error message instead of a crash.

### Limitations

Demand numbers are synthetic. Areas marked "covered_uncertain" in Task 2 are not counted as gaps, but could be real gaps if their branch location is wrong.

## Task 4: New location options

Compares real candidate shops for new branches in the gap areas from Task 3, estimates monthly profit and payback for each, and gives a verdict.

### How to run

    pip install -r requirements.txt
    python src/new_locations.py
    python test/test_locations.py

Input: output/coverage_gaps.csv (from Task 3) and data/candidate_sites.csv
Output: output/new_location_options.csv, output/new_location_options.png

### Result (sample data)

- 11 candidate shops: 2 rejected (negative rent, missing coordinates), 9 valid
- Verdicts: 3 recommend, 3 hold, 3 reject
- Best option: Orangi Sector 11-1/2 Market (C01): about PKR 281,560 profit per month, payback 8.9 months
- Second area to open: Baldia Sector 5 Main Road (C03): about PKR 127,820 per month, payback 19.6 months
- Saddar has high demand but the rent (PKR 150,000) makes it a loss, so it is rejected

### Assumptions (illustrative, not measured)

Base capture rate 25% of gap orders (+5% near a clinic, -2% per competitor), average order PKR 1,500, margin 18%, fixed cost PKR 100,000 per month, setup cost PKR 2,500,000. A real client should replace these with their own numbers; they are constants at the top of the script.

### Decision and trade-off

Decision: candidate shops are ranked by estimated monthly profit, not by orders in reach. Only the best shop per area is kept as "best_in_area", and the verdict is recommend (payback up to 24 months), hold, or reject.

Why: more orders do not always mean a better shop. Saddar has 3,500 orders in reach but rent and competitors make it lose money. Keeping one shop per area stops the same orders being counted twice.

Trade-off: the ranking depends on assumptions that were not measured. A sensitivity check at 15%, 25% and 35% capture shows Orangi stays the top choice every time, but the number of recommended shops goes from 0 to 6. So the location choice is stable, while how many branches to open is not. Start with one branch and measure the real capture rate.

### Tests

- Main path: C01 ranks first and is recommended, Saddar is rejected, and only one Orangi Town shop is marked best.
- Failure path: shops with bad rent or missing coordinates are left out, and a missing input file gives a clear error message instead of a crash.

### Limitations

Rents, competitor counts and demand are synthetic sample data. Distances are straight-line.
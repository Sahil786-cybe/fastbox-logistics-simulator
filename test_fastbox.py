"""
FastBox - Full Test Suite
Tests every function, edge case, and requirement from the assignment.
"""

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from main import (
    calculate_distance,
    find_nearest_agent,
    load_data,
    generate_report,
    simulate_delivery,
    save_report,
    save_best_agent_csv,
    save_delivery_log,
)

passed = 0
failed = 0


def check(name, condition, detail=""):
    global passed, failed
    if condition:
        print(f"  [PASS] {name}")
        passed += 1
    else:
        print(f"  [FAIL] {name}" + (f" -- {detail}" if detail else ""))
        failed += 1


# ─────────────────────────────────────────────
# SECTION 1: calculate_distance
# ─────────────────────────────────────────────
print("\n[1] calculate_distance")

check("3-4-5 right triangle",
      calculate_distance([0, 0], [3, 4]) == 5.0)

check("Same point = 0",
      calculate_distance([5, 5], [5, 5]) == 0.0)

check("Diagonal unit square",
      calculate_distance([0, 0], [1, 1]) == round(math.sqrt(2), 2))

check("Negative coordinates",
      calculate_distance([-3, -4], [0, 0]) == 5.0)

check("Rounded to 2 decimal places",
      calculate_distance([0, 0], [1, 2]) == round(math.sqrt(5), 2))

check("Float coordinates",
      calculate_distance([0.0, 0.0], [3.0, 4.0]) == 5.0)

# ─────────────────────────────────────────────
# SECTION 2: find_nearest_agent
# ─────────────────────────────────────────────
print("\n[2] find_nearest_agent")

agents = {"A1": [0, 0], "A2": [100, 100], "A3": [50, 50]}

check("Nearest to origin is A1",
      find_nearest_agent([1, 1], agents) == "A1")

check("Nearest to [99,99] is A2",
      find_nearest_agent([99, 99], agents) == "A2")

check("Nearest to [51,51] is A3",
      find_nearest_agent([51, 51], agents) == "A3")

check("Single agent always selected",
      find_nearest_agent([999, 999], {"A1": [0, 0]}) == "A1")

try:
    find_nearest_agent([0, 0], {})
    check("Empty agents raises ValueError", False)
except ValueError:
    check("Empty agents raises ValueError", True)

# ─────────────────────────────────────────────
# SECTION 3: load_data
# ─────────────────────────────────────────────
print("\n[3] load_data")

data = load_data("data.json")
check("Loads warehouses",  "warehouses" in data)
check("Loads agents",      "agents"     in data)
check("Loads packages",    "packages"   in data)
check("Correct package count",   len(data["packages"])   == 5)
check("Correct agent count",     len(data["agents"])     == 3)
check("Correct warehouse count", len(data["warehouses"]) == 3)

# Missing file
try:
    load_data("no_such_file.json")
    check("Missing file raises FileNotFoundError", False)
except FileNotFoundError:
    check("Missing file raises FileNotFoundError", True)

# Invalid JSON
with open("_bad.json", "w") as f:
    f.write("{invalid json}")
try:
    load_data("_bad.json")
    check("Invalid JSON raises ValueError", False)
except ValueError:
    check("Invalid JSON raises ValueError", True)
finally:
    os.remove("_bad.json")

# Missing key
with open("_missing.json", "w") as f:
    json.dump({"warehouses": {}, "agents": {}}, f)   # no 'packages'
try:
    load_data("_missing.json")
    check("Missing 'packages' key raises ValueError", False)
except ValueError:
    check("Missing 'packages' key raises ValueError", True)
finally:
    os.remove("_missing.json")

# Empty agents
with open("_noagents.json", "w") as f:
    json.dump({"warehouses": {"W1": [0,0]}, "agents": {}, "packages": [{"id":"P1","warehouse":"W1","destination":[1,1]}]}, f)
try:
    load_data("_noagents.json")
    check("Empty agents raises ValueError", False)
except ValueError:
    check("Empty agents raises ValueError", True)
finally:
    os.remove("_noagents.json")

# Empty packages
with open("_nopkg.json", "w") as f:
    json.dump({"warehouses": {"W1": [0,0]}, "agents": {"A1": [0,0]}, "packages": []}, f)
try:
    load_data("_nopkg.json")
    check("Empty packages raises ValueError", False)
except ValueError:
    check("Empty packages raises ValueError", True)
finally:
    os.remove("_nopkg.json")

# Invalid coordinates
with open("_badcoords.json", "w") as f:
    json.dump({"warehouses": {"W1": "bad"}, "agents": {"A1": [0,0]}, "packages": [{"id":"P1","warehouse":"W1","destination":[1,1]}]}, f)
try:
    load_data("_badcoords.json")
    check("Invalid warehouse coords raises ValueError", False)
except ValueError:
    check("Invalid warehouse coords raises ValueError", True)
finally:
    os.remove("_badcoords.json")

# ─────────────────────────────────────────────
# SECTION 4: simulate_delivery
# ─────────────────────────────────────────────
print("\n[4] simulate_delivery")

sim_data = {
    "warehouses": {"W1": [0, 0], "W2": [10, 10]},
    "agents":     {"A1": [1, 1], "A2": [9, 9]},
    "packages": [
        {"id": "P1", "warehouse": "W1", "destination": [5, 0]},
        {"id": "P2", "warehouse": "W2", "destination": [15, 15]},
    ]
}
stats = {
    "A1": {"packages_delivered": 0, "total_distance": 0.0},
    "A2": {"packages_delivered": 0, "total_distance": 0.0},
}
agent_positions = {"A1": [1, 1], "A2": [9, 9]}
log_lines = []

simulate_delivery(sim_data, stats, agent_positions, log_lines)

total_delivered = sum(s["packages_delivered"] for s in stats.values())
check("All 2 packages delivered", total_delivered == 2)
check("Log has 2 entries", len(log_lines) == 2)
check("Agent positions updated (not original)",
      agent_positions["A1"] != [1, 1] or agent_positions["A2"] != [9, 9])
check("Total distance > 0 for active agents",
      all(s["total_distance"] > 0 for s in stats.values() if s["packages_delivered"] > 0))

# Unknown warehouse - should skip with warning, not crash
sim_data_bad_wh = {
    "warehouses": {"W1": [0, 0]},
    "agents":     {"A1": [0, 0]},
    "packages":   [{"id": "P_BAD", "warehouse": "W_UNKNOWN", "destination": [1, 1]}]
}
stats_bw = {"A1": {"packages_delivered": 0, "total_distance": 0.0}}
pos_bw   = {"A1": [0, 0]}
log_bw   = []
simulate_delivery(sim_data_bad_wh, stats_bw, pos_bw, log_bw)
check("Unknown warehouse skipped (no crash, 0 delivered)",
      stats_bw["A1"]["packages_delivered"] == 0)

# Invalid destination - should skip with warning, not crash
sim_data_bad_dest = {
    "warehouses": {"W1": [0, 0]},
    "agents":     {"A1": [0, 0]},
    "packages":   [{"id": "P_BAD2", "warehouse": "W1", "destination": "invalid"}]
}
stats_bd = {"A1": {"packages_delivered": 0, "total_distance": 0.0}}
pos_bd   = {"A1": [0, 0]}
log_bd   = []
simulate_delivery(sim_data_bad_dest, stats_bd, pos_bd, log_bd)
check("Invalid destination skipped (no crash, 0 delivered)",
      stats_bd["A1"]["packages_delivered"] == 0)

# ─────────────────────────────────────────────
# SECTION 5: generate_report
# ─────────────────────────────────────────────
print("\n[5] generate_report")

stats_r = {
    "A1": {"packages_delivered": 2, "total_distance": 100.0},
    "A2": {"packages_delivered": 4, "total_distance": 80.0},
    "A3": {"packages_delivered": 0, "total_distance": 0.0},
}
report = generate_report(stats_r)

check("A1 efficiency = 50.0",       report["A1"]["efficiency"] == 50.0)
check("A2 efficiency = 20.0",       report["A2"]["efficiency"] == 20.0)
check("A3 excluded (0 deliveries)", "A3" not in report)
check("best_agent is A2",           report["best_agent"] == "A2")
check("packages_delivered correct", report["A1"]["packages_delivered"] == 2)
check("total_distance correct",     report["A2"]["total_distance"] == 80.0)

# All zero
report_zero = generate_report({"A1": {"packages_delivered": 0, "total_distance": 0.0}})
check("All-zero stats: no best_agent key", "best_agent" not in report_zero)

# Single agent
report_single = generate_report({"A1": {"packages_delivered": 1, "total_distance": 10.0}})
check("Single agent: best_agent = A1", report_single["best_agent"] == "A1")
check("Single agent efficiency = 10.0", report_single["A1"]["efficiency"] == 10.0)

# ─────────────────────────────────────────────
# SECTION 6: save_report
# ─────────────────────────────────────────────
print("\n[6] save_report")

test_report = {"A1": {"packages_delivered": 1, "total_distance": 10.0, "efficiency": 10.0}, "best_agent": "A1"}
save_report(test_report, "_test_report.json")
with open("_test_report.json") as f:
    loaded = json.load(f)
check("report.json written correctly",   loaded["A1"]["efficiency"] == 10.0)
check("best_agent written to JSON",      loaded["best_agent"] == "A1")
os.remove("_test_report.json")

# ─────────────────────────────────────────────
# SECTION 7: save_best_agent_csv
# ─────────────────────────────────────────────
print("\n[7] save_best_agent_csv")

import csv
csv_report = {
    "A1": {"packages_delivered": 3, "total_distance": 60.0, "efficiency": 20.0},
    "best_agent": "A1"
}
save_best_agent_csv(csv_report, "_test_best.csv")
with open("_test_best.csv") as f:
    rows = list(csv.DictReader(f))
check("CSV has 1 data row",              len(rows) == 1)
check("CSV agent column correct",        rows[0]["agent"] == "A1")
check("CSV efficiency column correct",   rows[0]["efficiency"] == "20.0")
check("CSV packages_delivered correct",  rows[0]["packages_delivered"] == "3")
os.remove("_test_best.csv")

# No best agent
save_best_agent_csv({}, "_no_best.csv")
check("No best_agent: CSV not created",  not os.path.exists("_no_best.csv"))

# ─────────────────────────────────────────────
# SECTION 8: save_delivery_log
# ─────────────────────────────────────────────
print("\n[8] save_delivery_log")

lines = ["line1\n", "line2\n", "line3\n"]
save_delivery_log(lines, "_test_log.txt")
with open("_test_log.txt") as f:
    content = f.read()
check("Log contains header",    "FastBox Delivery Log" in content)
check("Log contains Generated", "Generated:" in content)
check("Log contains separator", "=" * 10 in content)
check("Log contains all lines", "line1" in content and "line2" in content and "line3" in content)
os.remove("_test_log.txt")

# ─────────────────────────────────────────────
# SECTION 9: Full end-to-end simulation
# ─────────────────────────────────────────────
print("\n[9] End-to-end simulation with data.json")

from main import main
import io
from contextlib import redirect_stdout

f_out = io.StringIO()
with redirect_stdout(f_out):
    main()
output = f_out.getvalue()

check("Simulation runs without exception",   True)   # reaching here means no crash
check("Output contains FINAL REPORT",        "[FINAL REPORT SUMMARY]" in output)
check("Output contains BEST AGENT",          "[BEST AGENT]" in output)
check("Output contains Simulation Complete", "Simulation Complete" in output)
check("report.json generated",               os.path.exists("report.json"))
check("best_agent.csv generated",            os.path.exists("best_agent.csv"))
check("delivery_log.txt generated",          os.path.exists("delivery_log.txt"))

with open("report.json") as f:
    final_report = json.load(f)
check("report.json has best_agent key",      "best_agent" in final_report)
check("All active agents in report",         all(k in final_report for k in ["A1","A2","A3"]))
check("Efficiency values are floats",
      all(isinstance(final_report[a]["efficiency"], float) for a in ["A1","A2","A3"]))
check("Distances rounded to 2 decimals",
      all(round(final_report[a]["total_distance"], 2) == final_report[a]["total_distance"]
          for a in ["A1","A2","A3"]))

# ─────────────────────────────────────────────
# SUMMARY
# ─────────────────────────────────────────────
print("\n" + "=" * 55)
print(f"  RESULTS: {passed} passed, {failed} failed out of {passed+failed} tests")
print("=" * 55)
if failed == 0:
    print("  ALL TESTS PASSED.")
else:
    print("  SOME TESTS FAILED. See [FAIL] lines above.")

# FastBox Logistics Delivery Simulator

A Python-based logistics delivery simulation for the fictional company **FastBox**.
The program reads delivery data from a JSON file, assigns the nearest agent to each
package using Euclidean distance, simulates the deliveries, and generates a full
statistical report.

---

## Features

- Reads warehouses, agents, and packages from `data.json`
- Assigns the **nearest available agent** to each package (Euclidean distance)
- Simulates two-leg delivery: agent → warehouse → destination
- Tracks per-agent statistics: packages delivered, total distance, efficiency
- Identifies the **best performing agent** (lowest distance per package)
- Generates `report.json` with full statistics
- Exports best agent data to `best_agent.csv`
- Saves a timestamped delivery log to `delivery_log.txt`
- Prints ASCII route visualization in the terminal
- Simulates random delivery delays
- Full error handling for missing files, bad data, and edge cases

---

## Technologies Used

| Module     | Purpose                          |
|------------|----------------------------------|
| `json`     | Read input data, write report    |
| `math`     | Euclidean distance calculation   |
| `csv`      | Export best agent statistics     |
| `random`   | Simulate delivery delays         |
| `datetime` | Timestamp each delivery          |

> No third-party packages required. Pure Python standard library.

---

## Project Structure

```
FastBox_Project/
│
├── main.py            # Main simulation program
├── data.json          # Input: warehouses, agents, packages
├── report.json        # Output: per-agent statistics + best agent
├── best_agent.csv     # Output: best agent CSV export
├── delivery_log.txt   # Output: timestamped delivery log
├── README.md          # Project documentation
└── requirements.txt   # Dependency notes (stdlib only)
```

---

## How to Run

**Requirements:** Python 3.8 or higher

**Step 1 — Navigate to the project folder:**
```bash
cd FastBox_Project
```

**Step 2 — Run the simulation:**
```bash
python main.py
```

All output files (`report.json`, `best_agent.csv`, `delivery_log.txt`) are
generated automatically in the same folder.

---

## Example Input (`data.json`)

```json
{
  "warehouses": {
    "W1": [0, 0],
    "W2": [50, 75],
    "W3": [100, 25]
  },
  "agents": {
    "A1": [5, 5],
    "A2": [60, 60],
    "A3": [95, 30]
  },
  "packages": [
    { "id": "P1", "warehouse": "W1", "destination": [30, 40] },
    { "id": "P2", "warehouse": "W2", "destination": [70, 90] },
    { "id": "P3", "warehouse": "W3", "destination": [85, 10] },
    { "id": "P4", "warehouse": "W1", "destination": [20, 15] },
    { "id": "P5", "warehouse": "W2", "destination": [55, 80] }
  ]
}
```

---

## Example Output (`report.json`)

```json
{
  "A1": {
    "packages_delivered": 2,
    "total_distance": 85.32,
    "efficiency": 42.66
  },
  "A2": {
    "packages_delivered": 2,
    "total_distance": 44.10,
    "efficiency": 22.05
  },
  "A3": {
    "packages_delivered": 1,
    "total_distance": 21.21,
    "efficiency": 21.21
  },
  "best_agent": "A3"
}
```

> Efficiency = total_distance / packages_delivered. Lower is better.

---

## Expected Terminal Output

```
============================================================
       FastBox Logistics Delivery Simulator
============================================================

[✔] Data loaded: 5 packages, 3 agents, 3 warehouses.

Starting deliveries...
────────────────────────────────────────────────────────────

  Route for P1:
  Agent(5, 5) ──► Warehouse(0, 0) ──► Destination(30, 40)
  ───────────────────────────────────────────────────────
  [2025-07-10 14:22:01] Package P1 | Warehouse: W1 | Assigned: A1 | Trip: 57.18 km | Delay: 1.73s
  ✔ Delivery completed for P1. Agent A1 now at [30, 40]. Total trip: 57.18 km

  ...

────────────────────────────────────────────────────────────

[FINAL REPORT SUMMARY]
  A1: 2 pkg(s) | 85.32 km | Efficiency: 42.66
  A2: 2 pkg(s) | 44.10 km | Efficiency: 22.05
  A3: 1 pkg(s) | 21.21 km | Efficiency: 21.21

  🏆 Best Agent: A3

[✔] Report saved to 'report.json'
[✔] Best agent CSV saved to 'best_agent.csv'
[✔] Delivery log saved to 'delivery_log.txt'

============================================================
       Simulation Complete. All files generated.
============================================================
```

---

## Efficiency Formula

```
efficiency = total_distance / packages_delivered
```

A **lower efficiency value** means the agent covered less distance per package —
indicating better performance.

---

## Error Handling

| Scenario                    | Behaviour                              |
|-----------------------------|----------------------------------------|
| `data.json` not found       | Prints error message and exits cleanly |
| Invalid JSON format         | Prints parse error and exits cleanly   |
| Missing `warehouses` key    | Raises descriptive `ValueError`        |
| Empty packages list         | Raises descriptive `ValueError`        |
| Unknown warehouse in package| Prints warning and skips that package  |
| Invalid destination coords  | Prints warning and skips that package  |
| No agents available         | Raises descriptive `ValueError`        |

---

## Future Improvements

- Add vehicle capacity limits per agent
- Support multi-warehouse routing (TSP-style optimisation)
- Interactive map visualisation using `matplotlib`
- REST API interface using `Flask`
- Priority queue for urgent packages
- Real-time tracking dashboard

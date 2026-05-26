"""
FastBox Logistics Delivery Simulator
=====================================
Simulates package deliveries by assigning the nearest agent to each package,
tracking statistics, and generating a final report.
"""

import json
import math
import csv
import random
from datetime import datetime


# ─────────────────────────────────────────────
# 1. LOAD DATA
# ─────────────────────────────────────────────

def load_data(filepath: str) -> dict:
    """
    Load and validate delivery data from a JSON file.

    Args:
        filepath: Path to the JSON input file.

    Returns:
        Parsed dictionary with warehouses, agents, and packages.

    Raises:
        FileNotFoundError: If the JSON file does not exist.
        ValueError: If required keys are missing or data is invalid.
    """
    try:
        with open(filepath, "r") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(f"[ERROR] Data file not found: '{filepath}'")
    except json.JSONDecodeError as e:
        raise ValueError(f"[ERROR] Invalid JSON format: {e}")

    # Validate required top-level keys
    for key in ("warehouses", "agents", "packages"):
        if key not in data:
            raise ValueError(f"[ERROR] Missing required key in JSON: '{key}'")

    if not data["agents"]:
        raise ValueError("[ERROR] No agents defined in data.")

    if not data["packages"]:
        raise ValueError("[ERROR] Packages list is empty - nothing to deliver.")

    # Validate coordinate format for warehouses and agents
    for section in ("warehouses", "agents"):
        for name, coords in data[section].items():
            if not (isinstance(coords, list) and len(coords) == 2 and
                    all(isinstance(c, (int, float)) for c in coords)):
                raise ValueError(f"[ERROR] Invalid coordinates for '{name}' in '{section}'.")

    return data


# ─────────────────────────────────────────────
# 2. CALCULATE DISTANCE
# ─────────────────────────────────────────────

def calculate_distance(point_a: list, point_b: list) -> float:
    """
    Calculate Euclidean distance between two 2D points.

    Args:
        point_a: [x1, y1]
        point_b: [x2, y2]

    Returns:
        Rounded Euclidean distance (2 decimal places).
    """
    return round(math.sqrt((point_b[0] - point_a[0]) ** 2 +
                           (point_b[1] - point_a[1]) ** 2), 2)


# ─────────────────────────────────────────────
# 3. FIND NEAREST AGENT
# ─────────────────────────────────────────────

def find_nearest_agent(warehouse_coords: list, agent_positions: dict) -> str:
    """
    Find the agent closest to the given warehouse coordinates.

    Args:
        warehouse_coords: [x, y] of the warehouse.
        agent_positions:  Dict of {agent_id: [x, y]} current positions.

    Returns:
        Agent ID of the nearest agent.

    Raises:
        ValueError: If no agents are available.
    """
    if not agent_positions:
        raise ValueError("[ERROR] No agents available for assignment.")

    nearest = min(
        agent_positions,
        key=lambda agent_id: calculate_distance(warehouse_coords, agent_positions[agent_id])
    )
    return nearest


# ─────────────────────────────────────────────
# 4. ASCII ROUTE VISUALIZATION (BONUS)
# ─────────────────────────────────────────────

def visualize_route(agent_pos: list, warehouse: list, destination: list, package_id: str):
    """
    Print a simple ASCII visualization of the delivery route.

    Args:
        agent_pos:   Agent's starting position.
        warehouse:   Warehouse coordinates.
        destination: Delivery destination coordinates.
        package_id:  Package identifier for labeling.
    """
    print(f"\n  Route for {package_id}:")
    print(f"  Agent{tuple(agent_pos)} --> Warehouse{tuple(warehouse)} --> Destination{tuple(destination)}")
    print(f"  {'-' * 55}")


# ─────────────────────────────────────────────
# 5. SIMULATE DELIVERY
# ─────────────────────────────────────────────

def simulate_delivery(data: dict, stats: dict, agent_positions: dict, log_lines: list) -> None:
    """
    Simulate all package deliveries, updating agent stats and positions.

    Args:
        data:            Loaded JSON data (warehouses, agents, packages).
        stats:           Dict tracking per-agent delivery statistics.
        agent_positions: Dict of current agent positions (mutated in place).
        log_lines:       List to accumulate delivery log entries.
    """
    warehouses = data["warehouses"]
    packages   = data["packages"]

    for pkg in packages:
        pkg_id      = pkg["id"]
        wh_key      = pkg["warehouse"]
        destination = pkg["destination"]

        # Validate warehouse reference
        if wh_key not in warehouses:
            print(f"[WARNING] Package '{pkg_id}' references unknown warehouse '{wh_key}'. Skipping.")
            continue

        # Validate destination coordinates
        if not (isinstance(destination, list) and len(destination) == 2 and
                all(isinstance(c, (int, float)) for c in destination)):
            print(f"[WARNING] Package '{pkg_id}' has invalid destination. Skipping.")
            continue

        warehouse_coords = warehouses[wh_key]

        # Assign nearest agent
        assigned_agent = find_nearest_agent(warehouse_coords, agent_positions)
        agent_pos      = agent_positions[assigned_agent]

        # Calculate leg distances
        dist_to_warehouse   = calculate_distance(agent_pos, warehouse_coords)
        dist_to_destination = calculate_distance(warehouse_coords, destination)
        total_trip          = round(dist_to_warehouse + dist_to_destination, 2)

        # Simulate random delay (bonus)
        delay = round(random.uniform(0.5, 3.0), 2)

        # Timestamp (bonus)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # ASCII visualization (bonus)
        visualize_route(agent_pos, warehouse_coords, destination, pkg_id)

        # Console output
        print(f"  [{timestamp}] Package {pkg_id} | Warehouse: {wh_key} | "
              f"Assigned: {assigned_agent} | Trip: {total_trip} km | Delay: {delay}s")

        # Update stats
        stats[assigned_agent]["packages_delivered"] += 1
        stats[assigned_agent]["total_distance"]     = round(
            stats[assigned_agent]["total_distance"] + total_trip, 2
        )

        # Update agent position to destination
        agent_positions[assigned_agent] = destination

        # Log entry (bonus)
        log_lines.append(
            f"{timestamp} | {pkg_id} | Warehouse: {wh_key} | Agent: {assigned_agent} | "
            f"Distance: {total_trip} km | Delay: {delay}s | Delivered to: {destination}\n"
        )

        print(f"  [OK] Delivery completed for {pkg_id}. "
              f"Agent {assigned_agent} now at {destination}. Total trip: {total_trip} km\n")


# ─────────────────────────────────────────────
# 6. GENERATE REPORT
# ─────────────────────────────────────────────

def generate_report(stats: dict) -> dict:
    """
    Compute efficiency for each agent and identify the best agent.

    Args:
        stats: Per-agent delivery statistics.

    Returns:
        Report dictionary ready for JSON serialization.
    """
    report = {}

    for agent_id, s in stats.items():
        delivered = s["packages_delivered"]
        distance  = s["total_distance"]

        if delivered == 0:
            # Agent was never assigned - skip from report
            continue

        efficiency = round(distance / delivered, 2)
        report[agent_id] = {
            "packages_delivered": delivered,
            "total_distance":     distance,
            "efficiency":         efficiency
        }

    # Best agent = lowest efficiency value (least distance per package)
    if report:
        best_agent = min(report, key=lambda a: report[a]["efficiency"])
        report["best_agent"] = best_agent

    return report


# ─────────────────────────────────────────────
# 7. SAVE REPORT
# ─────────────────────────────────────────────

def save_report(report: dict, filepath: str) -> None:
    """
    Save the final report dictionary to a JSON file.

    Args:
        report:   Report dictionary.
        filepath: Output file path.
    """
    with open(filepath, "w") as f:
        json.dump(report, f, indent=2)
    print(f"\n[OK] Report saved to '{filepath}'")


# ─────────────────────────────────────────────
# 8. SAVE CSV FOR BEST AGENT (BONUS)
# ─────────────────────────────────────────────

def save_best_agent_csv(report: dict, filepath: str) -> None:
    """
    Export the best agent's statistics to a CSV file.

    Args:
        report:   Final report dictionary.
        filepath: Output CSV file path.
    """
    best = report.get("best_agent")
    if not best:
        print("[WARNING] No best agent found. CSV not generated.")
        return

    agent_data = report[best]
    with open(filepath, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["agent", "packages_delivered",
                                               "total_distance", "efficiency"])
        writer.writeheader()
        writer.writerow({
            "agent":              best,
            "packages_delivered": agent_data["packages_delivered"],
            "total_distance":     agent_data["total_distance"],
            "efficiency":         agent_data["efficiency"]
        })
    print(f"[OK] Best agent CSV saved to '{filepath}'")


# ─────────────────────────────────────────────
# 9. SAVE DELIVERY LOG (BONUS)
# ─────────────────────────────────────────────

def save_delivery_log(log_lines: list, filepath: str) -> None:
    """
    Write all delivery log entries to a text file.

    Args:
        log_lines: List of log entry strings.
        filepath:  Output log file path.
    """
    with open(filepath, "w") as f:
        f.write("FastBox Delivery Log\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 70 + "\n")
        f.writelines(log_lines)
    print(f"[OK] Delivery log saved to '{filepath}'")


# ─────────────────────────────────────────────
# 10. MAIN ENTRY POINT
# ─────────────────────────────────────────────

def main():
    """Main orchestrator for the FastBox delivery simulation."""

    print("=" * 60)
    print("       FastBox Logistics Delivery Simulator")
    print("=" * 60)

    # File paths
    DATA_FILE   = "data.json"
    REPORT_FILE = "report.json"
    CSV_FILE    = "best_agent.csv"
    LOG_FILE    = "delivery_log.txt"

    # Load data
    try:
        data = load_data(DATA_FILE)
    except (FileNotFoundError, ValueError) as e:
        print(e)
        return

    print(f"\n[OK] Data loaded: {len(data['packages'])} packages, "
          f"{len(data['agents'])} agents, {len(data['warehouses'])} warehouses.\n")

    # Initialise mutable agent positions and stats
    agent_positions = {aid: list(coords) for aid, coords in data["agents"].items()}

    stats = {
        aid: {"packages_delivered": 0, "total_distance": 0.0}
        for aid in data["agents"]
    }

    log_lines = []

    # Run simulation
    print("Starting deliveries...\n" + "-" * 60)
    try:
        simulate_delivery(data, stats, agent_positions, log_lines)
    except ValueError as e:
        print(e)
        return

    # Generate and save report
    report = generate_report(stats)

    print("-" * 60)
    print("\n[FINAL REPORT SUMMARY]")
    for agent_id, info in report.items():
        if agent_id == "best_agent":
            continue
        print(f"  {agent_id}: {info['packages_delivered']} pkg(s) | "
              f"{info['total_distance']} km | Efficiency: {info['efficiency']}")
    print(f"\n  [BEST AGENT] --> {report.get('best_agent', 'N/A')}")

    save_report(report, REPORT_FILE)
    save_best_agent_csv(report, CSV_FILE)
    save_delivery_log(log_lines, LOG_FILE)

    print("\n" + "=" * 60)
    print("       Simulation Complete. All files generated.")
    print("=" * 60)


if __name__ == "__main__":
    main()

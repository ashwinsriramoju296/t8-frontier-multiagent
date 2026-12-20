"""P1 - Orbit/Object conjunction + impact screening board (prototype).

Source data: NASA NeoWs API (near-earth-object feed), dataset #5 in inventory.md.
Pure stdlib. All numbers are computed from the feed; no values are hard-coded.

Model logic:
  diameter (km) -> mass (sphere, density rho) -> impact energy (J) -> TNT Mt.
  Risk index = log10(energy_Mt) - log10(miss distance in Earth radii).
  Two operator actions are derived from the same ranking:
    - radar follow-up when the object is large and the miss distance is small
      (an optical arc is not good enough for a precise orbit);
    - TLE refresh when the object is small but passes close, because the cheap
      fix is a fresh element set, not a radar tasking.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, asdict

EARTH_RADIUS_KM = 6371.0
J_PER_MEGATON = 4.184e15
DEFAULT_DENSITY_KG_M3 = 3000.0  # stony asteroid assumption, stated in output


@dataclass
class Approach:
    neo_id: str
    name: str
    date: str
    diameter_km: float
    velocity_kms: float
    miss_km: float
    energy_mt: float
    risk_index: float
    action: str


def load_feed(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _mean_diameter_km(obj: dict) -> float:
    d = obj["estimated_diameter"]["kilometers"]
    return (d["estimated_diameter_min"] + d["estimated_diameter_max"]) / 2.0


def impact_energy_mt(diameter_km: float, velocity_kms: float,
                     density_kg_m3: float = DEFAULT_DENSITY_KG_M3) -> float:
    """Kinetic energy of a sphere in megatons of TNT."""
    radius_m = diameter_km * 1000.0 / 2.0
    volume_m3 = 4.0 / 3.0 * math.pi * radius_m ** 3
    mass_kg = density_kg_m3 * volume_m3
    energy_j = 0.5 * mass_kg * (velocity_kms * 1000.0) ** 2
    return energy_j / J_PER_MEGATON


def risk_index(energy_mt: float, miss_km: float) -> float:
    """Log energy minus log miss distance. Bigger is worse."""
    return math.log10(max(energy_mt, 1e-12)) - math.log10(max(miss_km, 1.0) / EARTH_RADIUS_KM)


def classify(risk: float, diameter_km: float, rank: int, n_rows: int,
             top_frac: float = 0.25, large_km: float = 0.05) -> str:
    """Tier the day's feed. Absolute risk thresholds do not work on a benign
    day (every miss distance is tens of millions of km), so triage is rank
    based: the top quarter of the day gets an operator action.
    """
    cut = max(1, int(round(top_frac * max(n_rows, 1))))
    if rank >= cut:
        return "MONITOR"
    return "RADAR-FOLLOWUP" if diameter_km >= large_km else "TLE-REFRESH"


def screen(feed: dict) -> list[Approach]:
    out: list[Approach] = []
    for date, objects in sorted(feed.get("near_earth_objects", {}).items()):
        for obj in objects:
            for ca in obj.get("close_approach_data", []):
                if ca.get("orbiting_body") != "Earth":
                    continue
                diameter = _mean_diameter_km(obj)
                velocity = float(ca["relative_velocity"]["kilometers_per_second"])
                miss = float(ca["miss_distance"]["kilometers"])
                energy = impact_energy_mt(diameter, velocity)
                risk = risk_index(energy, miss)
                out.append(Approach(
                    neo_id=obj["id"], name=obj["name"], date=date,
                    diameter_km=round(diameter, 6), velocity_kms=round(velocity, 3),
                    miss_km=round(miss, 1), energy_mt=energy, risk_index=round(risk, 4),
                    action="MONITOR",
                ))
    out.sort(key=lambda a: a.risk_index, reverse=True)
    for rank, row in enumerate(out):
        row.action = classify(row.risk_index, row.diameter_km, rank, len(out))
    return out


def report(feed: dict) -> dict:
    rows = screen(feed)
    actions = {"MONITOR": 0, "RADAR-FOLLOWUP": 0, "TLE-REFRESH": 0}
    for row in rows:
        actions[row.action] += 1
    top = rows[0] if rows else None
    return {
        "piece": "P1",
        "dataset": "NASA NeoWs API (Asteroid Threat), inventory #5",
        "element_count": feed.get("element_count"),
        "approaches_scored": len(rows),
        "actions": actions,
        "density_kg_m3": DEFAULT_DENSITY_KG_M3,
        "top": asdict(top) if top else None,
        "watchlist": [asdict(r) for r in rows[:5]],
    }


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "data/neows_feed.json"
    print(json.dumps(report(load_feed(path)), indent=2))

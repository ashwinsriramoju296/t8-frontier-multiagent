"""P5 (Track 8) - EU water utility drought and fire risk around a catchment.

Source data: NASA FIRMS MODIS C6.1 (inventory #6), 7-day global CSV filtered to
EU bbox 35-50N, -10 to 25E. Pure stdlib.
"""
from __future__ import annotations

import csv
import json
import math
from dataclasses import dataclass, asdict

DEFAULT_CATCHMENT = {"name": "EU catchment (archetype)", "lat": 45.0, "lon": 10.0}
DEFAULT_RADIUS_KM = 100.0


def load(path="data/firms_eu.csv"):
    # allow relative to cwd or module; caller passes full path usually
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


@dataclass
class Hotspot:
    lat: float
    lon: float
    acq_date: str
    confidence: int
    frp: float


def parse(rows):
    out = []
    for r in rows:
        try:
            out.append(Hotspot(
                lat=float(r["latitude"]), lon=float(r["longitude"]),
                acq_date=r["acq_date"],
                confidence=int(float(r["confidence"])),
                frp=float(r["frp"]),
            ))
        except (ValueError, KeyError):
            continue
    return out


def catchment_risk(rows, catchment=DEFAULT_CATCHMENT, radius_km=DEFAULT_RADIUS_KM):
    hs = parse(rows)
    nearby = []
    for h in hs:
        d = haversine_km(catchment["lat"], catchment["lon"], h.lat, h.lon)
        if d <= radius_km:
            nearby.append({"distance_km": round(d, 2), "hotspot": asdict(h)})
    nearby.sort(key=lambda x: x["distance_km"])
    total_frp = round(sum(h["hotspot"]["frp"] for h in nearby), 2)
    risk = "HIGH" if len(nearby) >= 5 else ("MEDIUM" if nearby else "LOW")
    return {
        "piece": "P5",
        "dataset": "NASA FIRMS (inventory #6), EU bbox, 7-day",
        "client": "EU water utility (archetype)",
        "catchment": catchment,
        "radius_km": radius_km,
        "hotspots_total": len(hs),
        "hotspots_nearby": len(nearby),
        "total_frp_mw": total_frp,
        "risk_level": risk,
        "nearby": nearby[:10],
    }


def report(path="data/firms_eu.csv", catchment=DEFAULT_CATCHMENT, radius_km=DEFAULT_RADIUS_KM):
    rows = load(path)
    return catchment_risk(rows, catchment, radius_km)


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "data/firms_eu.csv"
    print(json.dumps(report(path), indent=2))
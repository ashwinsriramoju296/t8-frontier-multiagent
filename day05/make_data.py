"""Materialise Track 8 day 5 data from the real sources.

  curl -sfL -o raw/neows.json "https://api.nasa.gov/neo/rest/v1/feed?start_date=2026-12-24&end_date=2026-12-25&api_key=DEMO_KEY"
  for r in 101 102; do
    curl -sfL -o raw/$r.hea https://physionet.org/files/mitdb/1.0.0/$r.hea
    curl -sfL -o raw/$r.atr https://physionet.org/files/mitdb/1.0.0/$r.atr
  done
  curl -sfL -o raw/tox21.csv.gz https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/tox21.csv.gz
  python3 make_data.py raw data
"""
import gzip
import json
import os
import sys


def beats_from_atr(path):
    raw = open(path, "rb").read()
    t, beats, i = 0, [], 0
    while i + 1 < len(raw):
        a, b = raw[i], raw[i + 1]
        i += 2
        typ, interval = a >> 2, ((a & 0x03) << 8) | b
        t += interval
        if typ:
            beats.append(t)
    return beats


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "raw"
    dst = sys.argv[2] if len(sys.argv) > 2 else "data"
    os.makedirs(dst, exist_ok=True)

    out = {}
    for r in ("101", "102"):
        hea = open(os.path.join(src, f"{r}.hea")).read().split()[0:4]
        fs, sig_len = int(hea[2]), int(hea[3])
        beats = beats_from_atr(os.path.join(src, f"{r}.atr"))
        deltas = ",".join(str(b - (beats[i - 1] if i else 0)) for i, b in enumerate(beats))
        out[r] = {"source": f"https://physionet.org/files/mitdb/1.0.0/{r}.hea",
                  "fs": fs, "sig_len": sig_len, "beats_delta": deltas}
    json.dump(out, open(os.path.join(dst, "mitdb_beats_101_102.json"), "w"))

    feed = json.load(open(os.path.join(src, "neows.json")))
    objs = []
    for day in feed["near_earth_objects"].values():
        for o in day:
            ca = o["close_approach_data"][0]
            objs.append({"id": o["id"], "name": o["name"], "h": o["absolute_magnitude_h"],
                         "diameter_km_min": o["estimated_diameter"]["kilometers"]["estimated_diameter_min"],
                         "diameter_km_max": o["estimated_diameter"]["kilometers"]["estimated_diameter_max"],
                         "miss_km": float(ca["miss_distance"]["kilometers"]),
                         "lunar": float(ca["miss_distance"]["lunar"]),
                         "velocity_kph": float(ca["relative_velocity"]["kilometers_per_hour"]),
                         "hazardous": o["is_potentially_hazardous_asteroid"],
                         "approach_full": ca["close_approach_date_full"]})
    json.dump({"source": "https://api.nasa.gov/neo/rest/v1/feed", "date": "2026-12-24",
               "fetched": "2026-12-24T02:32Z", "count": len(objs), "objects": objs},
              open(os.path.join(dst, "neows_2026-12-24.json"), "w"))

    rows = gzip.decompress(open(os.path.join(src, "tox21.csv.gz"), "rb").read()).decode().splitlines()
    open(os.path.join(dst, "tox21_100.csv"), "w").write("\n".join(rows[:101]) + "\n")
    print("wrote 3 files into", dst)


if __name__ == "__main__":
    main()

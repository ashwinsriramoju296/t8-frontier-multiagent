#!/usr/bin/env python3
import json, os, time, urllib.request
from datetime import datetime, timezone
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "d10")
WB = ("https://api.worldbank.org/v2/country/KWT/indicator/EG.USE.ELEC.KH.PC"
      "?format=json&per_page=100")
WX = ("https://archive-api.open-meteo.com/v1/archive?latitude=26.0667"
      "&longitude=50.5577&start_date=2026-11-01&end_date=2026-12-20"
      "&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,"
      "wind_speed_10m_max&timezone=auto")
EU = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/"
      "data/nrg_ind_ren?format=JSON&lang=EN&geo=EU27_2020")


def get(url, attempts=4):
    last = None
    for i in range(attempts):
        req = urllib.request.Request(url, headers={"User-Agent": "t8-d10/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception as exc:
            last = exc
            time.sleep(1.5 * (i + 1))
    raise RuntimeError("fetch failed %s: %s" % (url, last))


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def write(name, data):
    with open(os.path.join(OUT, name), "wb") as fh:
        fh.write(data)


def main():
    os.makedirs(OUT, exist_ok=True)
    prov = {"day": 10, "date": "2026-12-28", "datasets": {}}
    raw = get(WB)
    wb = json.loads(raw)
    write("kuwait_electricity.json", raw)
    rows = [r for r in wb[1] if r.get("value") is not None]
    print("kuwait_electricity", len(rows))
    prov["datasets"]["kuwait_electricity"] = {
        "name": "World Bank indicator EG.USE.ELEC.KH.PC, electric power consumption per capita, Kuwait",
        "licence": "World Bank Open Data, CC BY 4.0", "url": WB, "rows": len(rows),
        "pulled_utc": stamp()}
    raw = get(WX)
    wx = json.loads(raw)
    write("bahrain_weather.json", raw)
    prov["datasets"]["bahrain_weather"] = {
        "name": "Open-Meteo Historical Weather API, Manama Bahrain 26.0667N 50.5577E, daily 2026-11-01..2026-12-20",
        "licence": "Open-Meteo data, CC BY 4.0 (non-commercial use free; attribution required)",
        "url": WX, "rows": len(wx["daily"]["time"]), "pulled_utc": stamp(),
        "first_day": wx["daily"]["time"][0], "last_day": wx["daily"]["time"][-1]}
    raw = get(EU)
    eu = json.loads(raw)
    write("eu_renewables.json", raw)
    prov["datasets"]["eu_renewables"] = {
        "name": "Eurostat nrg_ind_ren, renewable energy share, EU27_2020, annual 2004-2025",
        "licence": "Eurostat open data, CC BY 4.0", "url": EU,
        "rows": len(eu.get("value", {})), "updated": eu.get("updated"),
        "pulled_utc": stamp()}
    with open(os.path.join(OUT, "provenance.json"), "w") as fh:
        json.dump(prov, fh, indent=1)


if __name__ == "__main__":
    main()

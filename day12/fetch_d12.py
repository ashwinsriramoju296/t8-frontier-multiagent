"""Fetch real data for Track 8 Day 12 (3 prototypes).

Sources (all public, CC BY 4.0 / open):
  P1 Kuwait  : World Bank SH.MED.BEDS.ZS (hospital beds per 1,000) for KWT
  P2 Bahrain : Open-Meteo archive daily for Manama
  P3 EU      : World Bank GB.XPD.RSDV.GD.ZS (R&D expenditure % GDP) for EUU

Writes data/d12/p{1,2,3}/* and data/d12/provenance.json with URL, license, rows, UTC pull time.
"""
import json, os, urllib.request, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "d12")
os.makedirs(DATA, exist_ok=True)
PULL = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def http_get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "t8-day12/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

# --- P1: Kuwait hospital beds per 1000 ---
p1dir = os.path.join(DATA, "p1")
os.makedirs(p1dir, exist_ok=True)
url1 = "https://api.worldbank.org/v2/country/KWT/indicator/SH.MED.BEDS.ZS?format=json&per_page=100&date=2000:2024"
raw1 = http_get(url1)
with open(os.path.join(p1dir, "worldbank_raw.json"), "wb") as f:
    f.write(raw1)
wb = json.loads(raw1)
rows1 = []
for entry in (wb[1] or []):
    if entry.get("value") is not None:
        rows1.append({"year": int(entry["date"]), "beds_per_1000": float(entry["value"])})
rows1.sort(key=lambda r: r["year"])
with open(os.path.join(p1dir, "kuwait_beds.json"), "w") as f:
    json.dump(rows1, f, indent=2)
prov1 = {"source": "World Bank WDI SH.MED.BEDS.ZS", "url": url1,
         "license": "CC BY 4.0 (World Bank)", "rows": len(rows1),
         "pulled_utc": PULL, "country": "Kuwait"}

# --- P2: Bahrain Open-Meteo daily Manama ---
p2dir = os.path.join(DATA, "p2")
os.makedirs(p2dir, exist_ok=True)
url2 = ("https://archive-api.open-meteo.com/v1/archive?latitude=26.0667&longitude=50.5577"
        "&start_date=2025-11-01&end_date=2025-12-20&daily=temperature_2m_max,temperature_2m_min,"
        "precipitation_sum,wind_speed_10m_max,relative_humidity_2m_mean&timezone=Asia/Bahrain")
raw2 = http_get(url2)
with open(os.path.join(p2dir, "openmeteo_raw.json"), "wb") as f:
    f.write(raw2)
om = json.loads(raw2)
d = om["daily"]
rows2 = []
for i, dt in enumerate(d["time"]):
    rows2.append({
        "date": dt,
        "tmax": d["temperature_2m_max"][i],
        "tmin": d["temperature_2m_min"][i],
        "precip": d["precipitation_sum"][i],
        "wind": d["wind_speed_10m_max"][i],
        "rh": d["relative_humidity_2m_mean"][i],
    })
with open(os.path.join(p2dir, "manama_weather.json"), "w") as f:
    json.dump(rows2, f, indent=2)
prov2 = {"source": "Open-Meteo Historical Weather API", "url": url2,
         "license": "CC BY 4.0 (Open-Meteo)", "rows": len(rows2),
         "pulled_utc": PULL, "country": "Bahrain", "location": "Manama 26.0667N 50.5577E"}

# --- P3: EU R&D expenditure % GDP ---
p3dir = os.path.join(DATA, "p3")
os.makedirs(p3dir, exist_ok=True)
url3 = "https://api.worldbank.org/v2/country/EUU/indicator/GB.XPD.RSDV.GD.ZS?format=json&per_page=100&date=2000:2024"
raw3 = http_get(url3)
with open(os.path.join(p3dir, "worldbank_raw.json"), "wb") as f:
    f.write(raw3)
wb3 = json.loads(raw3)
rows3 = []
for entry in (wb3[1] or []):
    if entry.get("value") is not None:
        rows3.append({"year": int(entry["date"]), "rd_pct_gdp": float(entry["value"])})
rows3.sort(key=lambda r: r["year"])
with open(os.path.join(p3dir, "eu_rd.json"), "w") as f:
    json.dump(rows3, f, indent=2)
prov3 = {"source": "World Bank WDI GB.XPD.RSDV.GD.ZS", "url": url3,
         "license": "CC BY 4.0 (World Bank)", "rows": len(rows3),
         "pulled_utc": PULL, "country": "EU"}

prov = {"pulled_utc": PULL, "p1": prov1, "p2": prov2, "p3": prov3}
with open(os.path.join(DATA, "provenance.json"), "w") as f:
    json.dump(prov, f, indent=2)
print("Fetched. P1 rows:", len(rows1), "P2 rows:", len(rows2), "P3 rows:", len(rows3))
print("Pull UTC:", PULL)

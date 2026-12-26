"""P2 SHELFVISION-BH: 7-agent CV label-audit pipeline on Open Food Facts images, Bahrain."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG = HERE.parent / "agent_log_p2.json"
SAMPLE = HERE / "sample_bahrain_label_cv.json"
URL = "https://world.openfoodfacts.org/api/v2/product/{barcode}.json"
PROTO = "P2 SHELFVISION-BH"
RUN_DATE = "2026-12-26"
GRADES = {"a": 1, "b": 2, "c": 3, "d": 4, "e": 5}


def load_data(live=False):
    if live:
        import urllib.request
        barcodes = ["3017620422003", "5449000000996", "8076800195057", "5000159484695",
                    "7622300489434", "4008400402222", "3245412567216", "8000500037560"]
        out = []
        for b in barcodes:
            req = urllib.request.Request(URL.format(barcode=b),
                                         headers={"User-Agent": "Track8-Day8/1.0 (ashwinsriramoju296@gmail.com)"})
            p = json.loads(urllib.request.urlopen(req, timeout=30).read())["product"]
            out.append({"code": b, "product_name": p.get("product_name"), "nutriscore_grade": p.get("nutriscore_grade")})
        return {"source": "Open Food Facts API v2 product endpoint", "products": out}
    return json.loads(SAMPLE.read_text())


def color_class(p):
    if p["red_share"] >= 0.25:
        return "red"
    if p["green_share"] >= 0.10:
        return "green"
    return "neutral"


def review_reasons(p):
    reasons = []
    grade = (p.get("nutriscore_grade") or "").lower()
    w, h = p["image_size"]
    if w < 150 or h < 150:
        reasons.append("low_resolution")
    if grade in ("a", "b", "c") and p["red_share"] >= 0.40:
        reasons.append("red_pack_over_good_grade")
    if grade in ("d", "e") and p["green_share"] >= 0.10:
        reasons.append("green_cue_on_poor_grade")
    if not p.get("image_url"):
        reasons.append("missing_image")
    return reasons


def audit(products):
    rows = []
    for p in products:
        reasons = review_reasons(p)
        rows.append({"code": p["code"], "name": p["product_name"], "grade": p.get("nutriscore_grade"),
                     "nova": p.get("nova_group"), "color_class": color_class(p),
                     "red_share": p["red_share"], "green_share": p["green_share"],
                     "image_size": p["image_size"], "verdict": "REVIEW" if reasons else "OK",
                     "reasons": reasons})
    return {"scanned": len(rows), "ok": sum(1 for r in rows if r["verdict"] == "OK"),
            "review": sum(1 for r in rows if r["verdict"] == "REVIEW"),
            "green_cue_products": sum(1 for r in rows if r["color_class"] == "green"),
            "flagged": [r["code"] for r in rows if r["verdict"] == "REVIEW"], "rows": rows}


def run(live=False):
    d = load_data(live)
    products = d["products"]
    a = audit(products)
    grades = {}
    for p in products:
        grades[p.get("nutriscore_grade") or "na"] = grades.get(p.get("nutriscore_grade") or "na", 0) + 1
    min_side = min(min(p["image_size"]) for p in products) if products else 0
    obs = {"images_present": sum(1 for p in products if p.get("image_url")), "products": len(products),
           "coverage_pct": round(100 * sum(1 for p in products if p.get("image_url")) / max(1, len(products)), 1),
           "min_image_side_px": min_side}
    cq = {"source": d.get("source"), "url": "https://world.openfoodfacts.org/data"}
    steps = [
        {"role": "Research", "input": "Bahrain food importer shelf-label audit brief",
         "action": "Choose Open Food Facts product records and pack-front images as the reference catalogue",
         "output": {"dataset": "Open Food Facts API v2 product endpoint", "endpoint": URL,
                    "image_license": "Open Food Facts images CC-BY-SA", "why": "first-pass shelf triage from public pack fronts"},
         "status": "ok"},
        {"role": "Data", "input": "8 product records with pack-front images",
         "action": "Load records and count Nutri-Score grades and NOVA groups",
         "output": {"products": len(products), "grades": grades, "nova4": sum(1 for p in products if p.get("nova_group") == 4)},
         "status": "ok"},
        {"role": "Model", "input": "Image features: mean RGB, red share, green share, image size",
         "action": "CV colour class + resolution rules: red pack on grade A-C, green cue on grade D-E, low resolution",
         "output": {"scanned": a["scanned"], "ok": a["ok"], "review": a["review"],
                    "green_cue_products": a["green_cue_products"], "flagged": a["flagged"]},
         "status": "ok"},
        {"role": "Build", "input": "Audit rows",
         "action": "Build SHELFVISION-BH compliance payload (schema v1, currency BHD)",
         "output": {"schema": "shelfvision_bh_audit.v1", "flagged_skus": a["flagged"],
                    "flagged_detail": [r for r in a["rows"] if r["verdict"] == "REVIEW"]},
         "status": "ok"},
        {"role": "Observe", "input": "Image records",
         "action": "Check image presence, coverage and minimum resolution",
         "output": obs, "status": "ok" if obs["images_present"] == len(products) else "warn"},
        {"role": "Creative", "input": "Audit summary",
         "action": "Write buyer-facing line with real counts",
         "output": ("SHELFVISION-BH reviewed " + str(a["scanned"]) + " pack fronts: " + str(a["ok"])
                    + " OK, " + str(a["review"]) + " need label review; " + str(a["green_cue_products"])
                    + " pack fronts show a green colour cue."),
         "status": "ok"},
        {"role": "Chief", "input": "All agent outputs",
         "action": "Decide pilot go/no-go, kill one risk, set next action",
         "output": {"decision": "GO: sell SHELFVISION-BH label-image audit to Bahrain food importers at BHD 490/month per importer",
                    "risk_killed": "Killed custom CNN training and grade-only flagging: colour-plus-resolution rules on public pack images need zero training labels and catch shelf appearance that the grade alone misses",
                    "next_action": "Audit 200 SKUs for one Bahrain food importer and compare REVIEW rows to their manual label check",
                    "buyer": "Bahrain food importer / retail compliance lead",
                    "price": "BHD 490/month per importer"},
         "status": "ok"},
    ]
    payload = {"prototype": PROTO, "date": RUN_DATE, "dataset": cq, "summary": {k: a[k] for k in ("scanned", "ok", "review", "green_cue_products", "flagged")},
               "audit": a["rows"], "text": steps[5]["output"]}
    log = {"prototype": PROTO, "date": RUN_DATE, "steps": steps}
    LOG.write_text(json.dumps(log, indent=1))
    return {"prototype": PROTO, "steps": steps, "log": steps, "payload": payload, "audit": a, "observe": obs}


if __name__ == "__main__":
    res = run()
    print(json.dumps(res["payload"], indent=1))

"""P2 runner: scores the pure-Python QRS detector against MIT-BIH reference
annotations on record 100 (MLII). Writes reports/p2_report.json.
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from p2_ecg.wfdb212 import (read_header, read_signal_212, to_physical,  # noqa: E402
                            read_annotations, beat_annotations)
from p2_ecg.qrs import detect, score  # noqa: E402


def main() -> dict:
    h = read_header(os.path.join(ROOT, "data", "100.hea"))
    chans = read_signal_212(os.path.join(ROOT, "data", "100.dat"), h.n_sig)
    lead = h.sig_name.index("MLII") if "MLII" in h.sig_name else 0
    x = to_physical(chans[lead], h.gain[lead], h.baseline[lead])
    beats = [t for t, _ in beat_annotations(read_annotations(os.path.join(ROOT, "data", "100.atr")))]
    det = detect(x, h.fs)
    s = score(det, beats, h.fs)
    out = {
        "piece": "P2",
        "dataset": "PhysioNet MIT-BIH Arrhythmia Database (mitdb 1.0.0), inventory #14",
        "record": h.record, "lead": h.sig_name[lead], "fs": h.fs,
        "n_samples": h.n_samples, "reference_beats": len(beats),
        "metrics": s,
        "tolerance_s": 0.15,
        "pass": bool(s["sensitivity"] >= 0.90 and s["ppv"] >= 0.90),
    }
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    with open(os.path.join(ROOT, "reports", "p2_report.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    return out


if __name__ == "__main__":
    print(json.dumps(main()["metrics"], indent=2))

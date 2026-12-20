"""Pure-Python QRS detector (Pan-Tompkins style) and scoring helpers.

Pipeline: baseline removal -> ~5-15 Hz band -> 5-point derivative -> square ->
120 ms moving-window integration -> local-max adaptive threshold -> refinement
to the largest band-passed deflection, with a 200 ms refractory period.

The threshold is local (rolling max over +-1 s), not global: one movement
artifact in a 30-minute record would otherwise hide every beat.
"""
from __future__ import annotations

from collections import deque


def _moving_mean(x: list[float], w: int) -> list[float]:
    out = [0.0] * len(x)
    acc = 0.0
    w = max(1, w)
    for i, v in enumerate(x):
        acc += v
        if i >= w:
            acc -= x[i - w]
        out[i] = acc / w
    return out


def bandpass(x: list[float], fs: float) -> list[float]:
    """Cheap 5-15 Hz band pass: 200 ms baseline removal, then 67 ms smoothing."""
    lo = _moving_mean(x, int(0.2 * fs))
    hp = [a - b for a, b in zip(x, lo)]
    return _moving_mean(hp, max(1, int(fs / 15.0)))


def energy_envelope(bp: list[float], fs: float) -> list[float]:
    n = len(bp)
    d = [0.0] * n
    for i in range(4, n):
        d[i] = (2 * bp[i] + bp[i - 1] - bp[i - 3] - 2 * bp[i - 4]) / 8.0
    sq = [v * v for v in d]
    return _moving_mean(sq, max(1, int(0.12 * fs)))


def rolling_max(x: list[float], half: int) -> list[float]:
    """Max over a centered window of width 2*half+1 (monotonic deque)."""
    n = len(x)
    out = [0.0] * n
    dq: deque[int] = deque()
    j = 0
    for i in range(n):
        hi = min(n - 1, i + half)
        while j <= hi:
            while dq and x[dq[-1]] <= x[j]:
                dq.pop()
            dq.append(j)
            j += 1
        lo = i - half
        while dq and dq[0] < lo:
            dq.popleft()
        out[i] = x[dq[0]] if dq else 0.0
    return out


def detect(x: list[float], fs: float, thresh_frac: float = 0.30,
           refractory_s: float = 0.2, local_s: float = 1.0,
           delay_s: float = 0.04, sweep_s: float = 0.08) -> list[int]:
    bp = bandpass(x, fs)
    env = energy_envelope(bp, fs)
    if not env:
        return []
    local = rolling_max(env, max(1, int(local_s * fs)))
    floor = sorted(env)[int(0.90 * len(env))] * 0.5
    thr = [max(thresh_frac * m, floor) for m in local]
    refractory = int(refractory_s * fs)
    candidates: list[int] = []
    i = 1
    n = len(env)
    while i < n - 1:
        if env[i] >= thr[i] and env[i] >= env[i - 1] and env[i] > env[i + 1]:
            candidates.append(i)
            i += refractory
        else:
            i += 1
    win = max(1, int(sweep_s * fs))
    lag = int(delay_s * fs)   # group delay of the integration window
    beats: list[int] = []
    for c in candidates:
        lo, hi = max(0, c - win), min(n, c + win + 1)
        ref = max(range(lo, hi), key=lambda k: abs(bp[k])) - lag
        if ref < 0:
            continue
        if beats and ref - beats[-1] < refractory:
            if abs(bp[beats[-1]]) < abs(bp[min(n - 1, ref)]):
                beats[-1] = ref
            continue
        beats.append(ref)
    return beats


def score(detected: list[int], reference: list[int], fs: float,
          tolerance_s: float = 0.15) -> dict:
    """Sensitivity and positive predictive value with a time tolerance."""
    tol = int(tolerance_s * fs)
    used: set[int] = set()
    tp = 0
    for det in detected:
        best = None
        for j, ref in enumerate(reference):
            if j in used or abs(ref - det) > tol:
                continue
            if best is None or abs(reference[best] - det) > abs(ref - det):
                best = j
        if best is not None:
            used.add(best)
            tp += 1
    sens = tp / len(reference) if reference else 0.0
    ppv = tp / len(detected) if detected else 0.0
    return {"tp": tp, "reference": len(reference), "detected": len(detected),
            "sensitivity": round(sens, 4), "ppv": round(ppv, 4),
            "f1": round(2 * sens * ppv / (sens + ppv), 4) if sens + ppv else 0.0}

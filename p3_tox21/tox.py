"""P3 - Chemical hazard screen: SMILES character n-gram features + L2 logistic
regression, pure stdlib.

Source data: Tox21 (DeepChem dc.molnet.load_tox21(), dataset #17 in
inventory.md). Endpoint is chosen at run time from the assay columns.
"""
from __future__ import annotations

import csv
import math
import random

ENDPOINTS = ["NR-AR", "NR-AR-LBD", "NR-AhR", "NR-Aromatase", "NR-ER",
             "NR-ER-LBD", "NR-PPAR-gamma", "SR-ARE", "SR-ATAD5", "SR-HSE",
             "SR-MMP", "SR-p53"]


def load(path: str) -> list[dict]:
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def ngram_features(smiles: str, n: int = 3) -> dict[str, float]:
    """Sparse features: character n-grams plus atom flags plus length bucket."""
    s = smiles.strip()
    feats: dict[str, float] = {}
    for i in range(max(0, len(s) - n + 1)):
        g = "g:" + s[i:i + n]
        feats[g] = feats.get(g, 0.0) + 1.0
    for ch in ("c", "n", "o", "N", "O", "S", "F", "Cl", "Br", "[nH]"):
        if ch in s:
            feats["a:" + ch] = 1.0
    feats["b:len"] = min(len(s), 120) / 120.0
    return feats


def dataset(rows: list[dict], endpoint: str, n: int = 3) -> tuple[list[dict], list[int]]:
    X, y = [], []
    for r in rows:
        label = (r.get(endpoint) or "").strip()
        smi = (r.get("smiles") or "").strip()
        if label == "" or not smi:
            continue
        X.append(ngram_features(smi, n))
        y.append(1 if float(label) >= 0.5 else 0)
    return X, y


def split(n_items: int, frac: float = 0.2, seed: int = 8) -> tuple[list[int], list[int]]:
    idx = list(range(n_items))
    random.Random(seed).shuffle(idx)
    cut = int(len(idx) * (1 - frac))
    return sorted(idx[:cut]), sorted(idx[cut:])


def _dot(w: dict[str, float], x: dict[str, float]) -> float:
    return sum(w[k] * v for k, v in x.items() if k in w)


def train(X: list[dict], y: list[int], epochs: int = 300, lr: float = 0.5,
          l2: float = 1e-4) -> dict[str, float]:
    w: dict[str, float] = {}
    pos = sum(y) or 1
    neg = len(y) - pos
    class_w = [len(y) / (2 * pos) if t else len(y) / (2 * max(neg, 1)) for t in y]
    for _ in range(epochs):
        grad: dict[str, float] = {}
        for xi, yi, cw in zip(X, y, class_w):
            z = _dot(w, xi)
            p = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))
            g = cw * (p - yi)
            for k, v in xi.items():
                grad[k] = grad.get(k, 0.0) + g * v
        for k, gv in grad.items():
            w[k] = w.get(k, 0.0) - lr * (gv / len(X) + l2 * w.get(k, 0.0))
    return w


def predict(w: dict[str, float], x: dict[str, float]) -> float:
    z = _dot(w, x)
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))


def auroc(scores: list[float], labels: list[int]) -> float:
    """Mann-Whitney U based AUROC, ties handled by average rank."""
    pairs = sorted(zip(scores, labels))
    ranks = [0.0] * len(pairs)
    i = 0
    while i < len(pairs):
        j = i
        while j + 1 < len(pairs) and pairs[j + 1][0] == pairs[i][0]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[k] = avg
        i = j + 1
    pos = [r for r, (_, lab) in zip(ranks, pairs) if lab == 1]
    n_pos, n_neg = len(pos), len(pairs) - len(pos)
    if n_pos == 0 or n_neg == 0:
        return 0.5
    return (sum(pos) - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def evaluation(rows: list[dict], endpoint: str) -> dict:
    X, y = dataset(rows, endpoint)
    tr, te = split(len(X))
    w = train([X[i] for i in tr], [y[i] for i in tr])
    scores = [predict(w, X[i]) for i in te]
    labels = [y[i] for i in te]
    auc = auroc(scores, labels)
    tp = sum(1 for s, t in zip(scores, labels) if s >= 0.5 and t == 1)
    fp = sum(1 for s, t in zip(scores, labels) if s >= 0.5 and t == 0)
    fn = sum(1 for s, t in zip(scores, labels) if s < 0.5 and t == 1)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {"endpoint": endpoint, "n_total": len(X), "n_train": len(tr),
            "n_test": len(te), "positives": sum(y), "auroc": round(auc, 4),
            "precision": round(precision, 4), "recall": round(recall, 4)}

"""Logistic triage on the UCI Cleveland table, stdlib only.

14 columns; target num >= 1 = disease. Rows with '?' are dropped and counted.
"""
import math
FEATURES = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg",
            "thalach", "exang", "oldpeak", "slope", "ca", "thal"]

def load(path):
    rows, dropped = [], 0
    for line in open(path):
        line = line.strip()
        if not line:
            continue
        parts = line.split(",")
        if "?" in parts:
            dropped += 1
            continue
        vals = [float(p) for p in parts]
        rows.append((vals[:13], 1 if vals[13] >= 1 else 0))
    return rows, dropped

def split(rows, every=3):
    train = [r for i, r in enumerate(rows) if i % every]
    test = [r for i, r in enumerate(rows) if not i % every]
    return train, test

def scale(train, test):
    n = len(FEATURES)
    mean = [sum(r[0][j] for r in train) / len(train) for j in range(n)]
    sd = []
    for j in range(n):
        var = sum((r[0][j] - mean[j]) ** 2 for r in train) / len(train)
        sd.append(math.sqrt(var) or 1.0)
    norm = lambda x: [(x[j] - mean[j]) / sd[j] for j in range(n)]  # noqa: E731
    return mean, sd, [(norm(r[0]), r[1]) for r in train], [(norm(r[0]), r[1]) for r in test]

def sigmoid(z):
    if z < -30:
        return 0.0
    if z > 30:
        return 1.0
    return 1.0 / (1.0 + math.exp(-z))

def fit(train, epochs=600, lr=0.25):
    n = len(train[0][0])
    w, b = [0.0] * n, 0.0
    for _ in range(epochs):
        gw, gb = [0.0] * n, 0.0
        for x, y in train:
            err = sigmoid(b + sum(w[j] * x[j] for j in range(n))) - y
            for j in range(n):
                gw[j] += err * x[j]
            gb += err
        m = len(train)
        w = [w[j] - lr * gw[j] / m for j in range(n)]
        b -= lr * gb / m
    return w, b

def predict(w, b, test):
    return [sigmoid(b + sum(w[j] * x[j] for j in range(len(w)))) for x, _ in test]

def baseline(test):
    """Stated clinical baseline: ST depression (oldpeak) >= 1.0 mm."""
    return [x[9] for x, _ in test]

def auroc(scores, labels):
    pos = [s for s, y in zip(scores, labels) if y]
    neg = [s for s, y in zip(scores, labels) if not y]
    if not pos or not neg:
        return 0.0
    wins = sum(1.0 if p > q else 0.5 if p == q else 0.0 for p in pos for q in neg)
    return round(wins / (len(pos) * len(neg)), 4)

def metrics(scores, labels, cut):
    tp = sum(1 for s, y in zip(scores, labels) if s >= cut and y)
    fp = sum(1 for s, y in zip(scores, labels) if s >= cut and not y)
    tn = sum(1 for s, y in zip(scores, labels) if s < cut and not y)
    fn = sum(1 for s, y in zip(scores, labels) if s < cut and y)
    acc = (tp + tn) / max(1, tp + tn + fp + fn)
    return {"tp": tp, "fp": fp, "tn": tn, "fn": fn,
            "accuracy": round(acc, 4),
            "sensitivity": round(tp / max(1, tp + fn), 4),
            "specificity": round(tn / max(1, tn + fp), 4),
            "auroc": auroc(scores, labels)}

"""Minimal pure-Python reader for WFDB format 212 records and MIT annotations.

No external library. Covers what PhysioNet MIT-BIH Arrhythmia Database
(dataset #14 in inventory.md) needs: a header file, a 212 signal file and an
annotation file.
"""
from __future__ import annotations

from dataclasses import dataclass

# MIT annotation codes used for beats.
BEAT_CODES = {
    1: "N", 2: "L", 3: "R", 4: "a", 5: "V", 6: "F", 7: "J",
    8: "A", 9: "S", 10: "E", 11: "j", 12: "/", 13: "Q", 25: "e",
}


@dataclass
class Header:
    record: str
    n_sig: int
    fs: float
    n_samples: int
    sig_name: list[str]
    fmt: list[str]
    gain: list[float]
    baseline: list[float]


def read_header(path: str) -> Header:
    with open(path, "r", encoding="utf-8") as fh:
        lines = [ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")]
    first = lines[0].split()
    record, n_sig, fs, n_samples = first[0], int(first[1]), float(first[2]), int(first[3])
    sig_name, fmt, gain, baseline = [], [], [], []
    for ln in lines[1:1 + n_sig]:
        tok = ln.split()
        fmt.append(tok[1])
        g = tok[2].split("/")[0]
        b = tok[4] if len(tok) > 4 else "0"
        gain.append(float(g) if g not in ("", "0") else 200.0)
        baseline.append(float(b))
        sig_name.append(tok[-1])
    return Header(record, n_sig, fs, n_samples, sig_name, fmt, gain, baseline)


def _from_212_signed(v: int) -> int:
    return v - 4096 if v >= 2048 else v


def read_signal_212(path: str, n_sig: int) -> list[list[int]]:
    """Decode a 212-format file into one raw integer list per signal."""
    with open(path, "rb") as fh:
        raw = fh.read()
    chans: list[list[int]] = [[] for _ in range(n_sig)]
    step = 3 * n_sig
    for off in range(0, len(raw) - step + 1, step):
        for c in range(n_sig):
            b0 = raw[off + 3 * c]
            b1 = raw[off + 3 * c + 1]
            b2 = raw[off + 3 * c + 2]
            # one 3-byte group = one sample per signal: 8 low bits from an
            # outer byte, 4 high bits from a nibble of the middle byte.
            chans[c].append(_from_212_signed(b0 | ((b1 & 0x0F) << 8)))
            chans[c].append(_from_212_signed(b2 | ((b1 >> 4) << 8)))
    return chans


def to_physical(raw: list[int], gain: float, baseline: float) -> list[float]:
    return [(v - baseline) / gain for v in raw]


def read_annotations(path: str) -> list[tuple[int, int]]:
    """Return [(sample, type_code)] from an MIT-format annotation file.

    SKIP (type 59) carries a byte-skip count in its 10-bit interval field.
    """
    with open(path, "rb") as fh:
        buf = fh.read()
    anns: list[tuple[int, int]] = []
    t = 0
    i = 0
    n = len(buf)
    while i + 1 < n:
        w = buf[i] | (buf[i + 1] << 8)
        i += 2
        code = w >> 10
        interval = w & 0x3FF
        if code == 59:          # SKIP
            i += interval
        elif code == 0:         # NOTQRS / end padding
            if interval == 0:
                continue
        else:
            t += interval
            anns.append((t, code))
    return anns


def beat_annotations(anns: list[tuple[int, int]]) -> list[tuple[int, str]]:
    return [(t, BEAT_CODES[c]) for t, c in anns if c in BEAT_CODES]

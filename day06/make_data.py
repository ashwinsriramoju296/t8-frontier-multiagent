"""Materialise Track 8 day 6 data from the real sources.

  bash fetch_data.sh raw data   # downloads then runs this
  python3 make_data.py raw data
"""
import os
import shutil
import sys


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "raw"
    dst = sys.argv[2] if len(sys.argv) > 2 else "data"
    os.makedirs(dst, exist_ok=True)
    pairs = [
        ("winequality-red.csv", "winequality-red.csv"),
        ("titanic.csv", "titanic.csv"),
        ("wdbc.data", "wdbc.data"),
    ]
    for a, b in pairs:
        shutil.copyfile(os.path.join(src, a), os.path.join(dst, b))
    print("wrote", len(pairs), "files into", dst)


if __name__ == "__main__":
    main()
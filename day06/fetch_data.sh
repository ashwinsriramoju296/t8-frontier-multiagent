#!/usr/bin/env bash
# Real data fetch for Track 8 day 6. Pulled live 2026-12-25.
set -e
D="${1:-data}"
mkdir -p raw "$D"

curl -sfL -o raw/winequality-red.csv \
  "http://archive.ics.uci.edu/ml/machine-learning-databases/wine-quality/winequality-red.csv"
curl -sfL -o raw/titanic.csv \
  "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv"
curl -sfL -o raw/wdbc.data \
  "https://archive.ics.uci.edu/ml/machine-learning-databases/breast-cancer-wisconsin/wdbc.data"

python3 make_data.py raw "$D"
echo "done: $D"
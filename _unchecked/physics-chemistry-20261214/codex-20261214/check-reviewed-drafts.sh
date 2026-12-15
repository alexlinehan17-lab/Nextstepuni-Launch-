#!/bin/bash
set -euo pipefail
OUT=/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214
for seed in 0 1; do
  SHIPPED="2026 2025 2024 2023 2022 2021 2019 2018 2017 2016 2015 2014" PYTHONHASHSEED="$seed" python3 /Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/cuts-20261212/repro.py > "$OUT/repro-symbol-regions-seed$seed.log"
done
for year in 2010 2011 2012 2013; do
  for level in hl ol; do
    python3 scripts/markbank/authoring/pc_all.py "$year" "$level" > "$OUT/check-$year-$level-current.txt"
  done
done

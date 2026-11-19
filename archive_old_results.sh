#!/usr/bin/env bash
# Move OLD results (made before timing/extra tests) into results/archive/<date>/ so everything can be rerun cleanly.
# Run ONCE, before run_everything.sh. Nothing is deleted. Llama 3.2 1B results are left in place.
set -e
d="results/archive/first_runs_$(date +%Y-%m-%d)"; mkdir -p "$d"
for m in llama3.2_3b llama3.1_8b llama2_13b; do
  for f in results/study1/$m.csv results/study1/$m.meta.json results/study1/$m.summary.txt; do [ -f "$f" ] && mv "$f" "$d/" || true; done
  for f in results/consistency/${m}_t0.7.csv results/consistency/${m}_t0.7.meta.json; do [ -f "$f" ] && mv "$f" "$d/" || true; done
done
rm -f results/study1_rescored/llama3.2_3b.csv results/study1_rescored/llama3.1_8b.csv results/study1_rescored/llama2_13b.csv
echo "Archived to $d"; ls "$d"

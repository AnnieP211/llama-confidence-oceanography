#!/usr/bin/env bash
# Run Study 1 for every model in models.txt, then compute difficulty.
# Usage: bash run_all.sh        (use inside tmux so it survives disconnects)
set -e
while read -r m; do
  case "$m" in ""|\#*) continue;; esac
  echo "=== $m ==="
  ollama pull "$m"
  python3 src/run_study1.py --model "$m"
  python3 src/summarize.py "results/study1/$(echo "$m" | tr ':/' '__').csv" | tee "results/study1/$(echo "$m" | tr ':/' '__').summary.txt"
done < models.txt
python3 src/difficulty.py | tee results/difficulty_summary.txt

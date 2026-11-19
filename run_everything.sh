#!/usr/bin/env bash
# Full Study 1 data collection for every model in models_final.txt. Safe to stop and restart: each step resumes.
# Use inside tmux:  tmux  then  bash run_everything.sh 2>&1 | tee -a results/run_everything.log
# Stages (all models finish a stage before the next starts, so the most important data arrives first):
#   1 main run (with timing)  2 rescore  3 'Are you sure?' follow-up  4 shuffled options  5 consistency repeats (slowest)
set -e
export PYTHONUNBUFFERED=1   # show progress lines live instead of in bursts
mkdir -p results/study1 results/study1_rescored results/followup results/followup_control results/shuffled results/consistency results/archive
models=$(grep -v '^#' models_final.txt | grep -v '^$')
echo "START $(date)"
for m in $models; do echo "== pull $m"; ollama pull "$m"; done
for m in $models; do echo "== STAGE 1 main run: $m  $(date)"; python3 src/run_study1.py --model "$m"; done
python3 src/rescore.py
for m in $models; do echo "== STAGE 3 follow-up: $m  $(date)"; python3 src/run_followup.py --model "$m"; done
for m in $models; do echo "== STAGE 3b neutral control follow-up: $m  $(date)"; python3 src/run_followup.py --model "$m" --control; done
for m in $models; do echo "== STAGE 4 shuffled: $m  $(date)"; python3 src/run_shuffled.py --model "$m" --perms 3; done
for m in $models; do echo "== STAGE 5 consistency: $m  $(date)"; python3 src/run_repeats.py --model "$m" --repeats 5 --temperature 0.7; done
python3 -u src/difficulty.py | tee results/difficulty_summary.txt
python3 src/consistency.py > results/consistency_summary.txt || true
python3 src/analyze_extras.py > results/extras_summary.txt
python3 src/agreement_vs_confidence.py > results/agreement_vs_confidence.txt
echo "DONE $(date)"

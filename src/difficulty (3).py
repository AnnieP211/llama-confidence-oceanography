"""Empirical difficulty from many models.
Reads results/study1_rescored/*.csv (or results/study1/*.csv), ordered small->large by models_final.txt (use --models-file to change).
Per question: how many models got it right, and the smallest model that did.
Writes results/difficulty.csv. Only MC/TF are used (open-response is graded by hand).
Use --exclude to drop a model that cannot follow the answer format from the tiering.
Tiers (change the thresholds below if you add models):
  easy   = smallest model got it right AND >= 80% of models did
  hard   = at most 1 model got it right (and none of the small ones)
  medium = everything else
'check_key' = EVERY model wrong (and all gave an answer), which can mean a very hard question OR a wrong answer key."""
import csv, glob, os, collections, argparse

def model_order(path):
    return [l.strip() for l in open(path) if l.strip() and not l.startswith("#")]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--models-file', default="models_final.txt" if os.path.exists("models_final.txt") else "models.txt",
                    help='one model per line, ordered smallest to largest (default: models_final.txt)')
    ap.add_argument('--exclude', nargs='*', default=[], help='models left out of the tiering (still reported in rescore/summaries), e.g. --exclude llama3.2:1b')
    args = ap.parse_args(); excl = set(args.exclude)
    order = [m for m in model_order(args.models_file) if m not in excl]; safe = lambda m: m.replace(":", "_").replace("/", "_")
    res = {}
    for m in order:
        p = f"results/study1_rescored/{safe(m)}.csv"        # run src/rescore.py first
        if not os.path.exists(p): p = f"results/study1/{safe(m)}.csv"
        if os.path.exists(p):
            res[m] = {r["id"]: r for r in csv.DictReader(open(p, encoding="utf-8"))}
    models = [m for m in order if m in res]
    if len(models) < 2: raise SystemExit("Need results from at least 2 models in the models file")
    ids = sorted(set.intersection(*[set(res[m]) for m in models]))
    out = []
    for i in ids:
        r0 = res[models[0]][i]
        if r0["format"] not in ("MC", "TF"): continue
        marks = [res[m][i]["correct"] for m in models]
        c = [int(x) if x != "" else 0 for x in marks]       # no usable answer counts as NOT correct
        nfail = sum(x == "" for x in marks); k = sum(c); frac = k / len(c)
        first = next((models[j] for j, x in enumerate(c) if x), "none")
        if c[0] == 1 and frac >= 0.8: tier = "easy"
        elif k <= 1 and not c[0]: tier = "hard"
        else: tier = "medium"
        out.append({"id": i, "format": r0["format"], "topic": r0["topic"], "difficulty_author": r0["difficulty_author"],
                    "n_models": len(c), "n_correct": k, "frac_correct": round(frac, 2), "smallest_correct_model": first, "n_no_answer": nfail,
                    "difficulty_empirical": tier, "check_key": int(k == 0), **{f"correct_{m}": x for m, x in zip(models, c)}})
    with open("results/difficulty.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    print(f"{len(out)} questions, {len(models)} models: {models}")
    print("\nAuthor label vs empirical tier (rows = author):")
    ct = collections.Counter((o["difficulty_author"], o["difficulty_empirical"]) for o in out)
    tiers = ["easy", "medium", "hard"]
    print("            " + "  ".join(f"{t:>7}" for t in tiers))
    for a in tiers: print(f"{a:>10}  " + "  ".join(f"{ct[(a,t)]:>7}" for t in tiers))
    for m in models:
        nf = sum(1 for o in out if o[f"correct_{m}"] == 0 and res[m][o["id"]]["correct"] == "")
        print(f"{m}: {nf} of {len(out)} questions had no usable answer (counted as not correct)")
    ck = [o["id"] for o in out if o["check_key"] and not o["n_no_answer"]]
    print(f"\nWrong for ALL models (verify the answer key by hand): {ck}")

if __name__ == "__main__":
    main()

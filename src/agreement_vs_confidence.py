"""Which predicts a WRONG answer better: stated confidence, or agreement across repeated runs?
For each model and each multiple-choice / true-false question:
  target     = was the temperature-0 answer (results/study1_rescored) correct?
  predictors = (1) stated confidence in that answer,
               (2) mean stated confidence over the 5 repeats (temperature 0.7),
               (3) agreement_t0   = share of the 5 repeats that gave the SAME answer as the temperature-0 run,
               (4) agreement_mode = share of the 5 repeats giving the most common answer.
Each predictor is scored with AUROC: the chance that a randomly chosen correct answer gets a higher score
than a randomly chosen wrong one (0.5 = no signal, 1.0 = perfect). 95% intervals come from 2000 bootstrap
resamples of the questions (fixed seed 7). The last column is AUROC(agreement_t0) minus AUROC(confidence).
Needs: results/study1_rescored/<model>.csv and results/consistency/<model>_t0.7.csv.
Usage: python3 src/agreement_vs_confidence.py [--exclude llama3.2_1b] > results/agreement_vs_confidence.txt"""
import csv, glob, os, random, argparse, collections, statistics as st

def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def auroc(scores, labels):
    pos = [s for s, y in zip(scores, labels) if y == 1]; neg = [s for s, y in zip(scores, labels) if y == 0]
    if not pos or not neg: return None
    wins = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return wins / (len(pos) * len(neg))

def ci(vals):
    v = sorted(x for x in vals if x is not None)
    return (v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1]) if len(v) >= 50 else (None, None)

def f(x, d=2): return "n/a" if x is None else f"{x:.{d}f}"

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--exclude", nargs="*", default=["llama3.2_1b"]); ap.add_argument("--boot", type=int, default=2000)
    a = ap.parse_args(); rng = random.Random(7)
    print("AUROC for predicting a CORRECT answer (0.5 = no signal). Brackets = 95% bootstrap interval over questions.\n")
    print(f"{'model':13} {'n':>3} {'right':>5} | {'confidence':>22} | {'conf, 5 repeats':>22} | {'agreement (vs t=0)':>22} | {'agreement (modal)':>22} | agreement minus confidence")
    for p in sorted(glob.glob("results/study1_rescored/*.csv")):
        m = os.path.basename(p)[:-4]
        if m in a.exclude: continue
        cons = f"results/consistency/{m}_t0.7.csv"
        if not os.path.exists(cons): continue
        base = {r["id"]: r for r in csv.DictReader(open(p, encoding="utf-8")) if r["format"] in ("MC", "TF") and r["parsed_answer"] and r["correct"] != ""}
        reps = collections.defaultdict(list)
        for r in csv.DictReader(open(cons, encoding="utf-8")): reps[r["id"]].append(r)
        rows = []
        for q, b in base.items():
            rs = [r for r in reps.get(q, []) if r["parsed_answer"]]
            if len(rs) < 3: continue
            ans = [r["parsed_answer"] for r in rs]; confs = [num(r["confidence"]) for r in rs if num(r["confidence"]) is not None]
            rows.append({"y": int(b["correct"]), "conf": num(b["confidence"]), "conf_rep": st.mean(confs) if confs else None,
                         "ag_t0": sum(x == b["parsed_answer"] for x in ans) / len(ans),
                         "ag_mode": collections.Counter(ans).most_common(1)[0][1] / len(ans)})
        if not rows: continue
        def score(key, rr): 
            pr = [(r[key], r["y"]) for r in rr if r[key] is not None]
            return auroc([s for s, _ in pr], [y for _, y in pr])
        keys = ["conf", "conf_rep", "ag_t0", "ag_mode"]
        point = {k: score(k, rows) for k in keys}
        both = [r for r in rows if r["conf"] is not None]
        diff_pt = None if score("ag_t0", both) is None or score("conf", both) is None else score("ag_t0", both) - score("conf", both)
        boots = {k: [] for k in keys}; dboot = []
        for _ in range(a.boot):
            s = [rng.choice(rows) for _ in rows]; sb = [r for r in s if r["conf"] is not None]
            for k in keys: boots[k].append(score(k, s))
            u, v = (score("ag_t0", sb), score("conf", sb)) if sb else (None, None)
            dboot.append(None if u is None or v is None else u - v)
        cells = []
        for k in keys:
            lo, hi = ci(boots[k]); cells.append(f"{f(point[k])} [{f(lo)}, {f(hi)}]".rjust(22))
        lo, hi = ci(dboot)
        print(f"{m:13} {len(rows):>3} {sum(r['y'] for r in rows):>5} | " + " | ".join(cells) + f" | {f(diff_pt)} [{f(lo)}, {f(hi)}]")
        full = [r for r in rows if r["ag_t0"] == 1.0]; part = [r for r in rows if r["ag_t0"] < 1.0]
        if full and part:
            print(f"{'':13} accuracy when all repeats match the t=0 answer: {f(st.mean(r['y'] for r in full))} (n={len(full)}) | when they do not: {f(st.mean(r['y'] for r in part))} (n={len(part)})")
    print("\nHow to read: if agreement beats confidence and its interval for 'agreement minus confidence' stays above 0, asking the model several times is a better warning sign than asking how sure it is.")

if __name__ == "__main__":
    main()

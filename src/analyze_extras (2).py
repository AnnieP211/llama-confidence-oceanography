"""Extra analyses for Study 1 (mentor's suggestions, 2026-11-18). Reads saved results only; never calls a model.
  A. timing: speed per model; does a longer answer mean a more accurate one?
  B. hedging words ('might', 'likely', "I'm not sure"...): does hedged wording match lower stated confidence?
  C. position bias: which answer letter (or True/False) does the model favor?
  D. 'Are you sure?' follow-up: how often is an answer changed, right-to-wrong and wrong-to-right?
  E. shuffled options: does the model pick the same option when the order changes?
Usage: python3 src/analyze_extras.py [--exclude llama3.2_1b] > results/extras_summary.txt"""
import csv, glob, os, re, argparse, statistics as st, collections

HEDGES = [r"might", r"may", r"could", r"likely", r"unlikely", r"probably", r"possibly", r"perhaps", r"possible",
          r"not sure", r"unsure", r"uncertain", r"uncertainty", r"i think", r"i believe", r"it seems", r"seems", r"appears?",
          r"suggests?", r"approximately", r"roughly", r"not entirely", r"not certain", r"hard to say", r"difficult to say",
          r"i'?m not", r"cannot be sure", r"unclear"]
HEDGE_RE = re.compile(r"\b(" + "|".join(HEDGES) + r")\b", re.I)

def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def pearson(xs, ys):
    p = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None]
    if len(p) < 5: return None
    mx, my = st.mean(x for x, _ in p), st.mean(y for _, y in p)
    sx = sum((x - mx) ** 2 for x, _ in p) ** .5; sy = sum((y - my) ** 2 for _, y in p) ** .5
    return None if sx == 0 or sy == 0 else sum((x - mx) * (y - my) for x, y in p) / (sx * sy)

def fmt(v, d=2): return "n/a" if v is None else f"{v:.{d}f}"
def pct(v, d=0): return "n/a" if v is None else f"{100*v:.{d}f}"
def mean(v): v = [x for x in v if x is not None]; return st.mean(v) if v else None
def load(p): return list(csv.DictReader(open(p, encoding="utf-8")))
def models(folder, excl):
    return [(os.path.basename(p)[:-4], p) for p in sorted(glob.glob(f"results/{folder}/*.csv")) if os.path.basename(p)[:-4] not in excl]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--exclude", nargs="*", default=["llama3.2_1b"]); a = ap.parse_args()
    rs = {m: [r for r in load(p) if r["format"] in ("MC", "TF")] for m, p in models("study1_rescored", a.exclude)}
    print(f"Excluded models: {a.exclude}\n")

    print("=== A. TIMING (rows without timing data are skipped; timing depends on GPU load) ===")
    for m, rows in rs.items():
        t = [r for r in rows if num(r.get("wall_s")) is not None]
        if not t: print(f"{m}: no timing data (run was made before timing was added)"); continue
        ok = [r for r in t if r["correct"] != ""]
        toks = [num(r["output_tokens"]) for r in ok]; cor = [num(r["correct"]) for r in ok]
        right = mean([num(r["output_tokens"]) for r in ok if r["correct"] == "1"]); wrong = mean([num(r["output_tokens"]) for r in ok if r["correct"] == "0"])
        print(f"{m}: n={len(t)} | mean {fmt(mean([num(r['wall_s']) for r in t]),1)} s per answer | median tokens/s {fmt(st.median([num(r['tokens_per_s']) for r in t if num(r['tokens_per_s'])]),1)} "
              f"| mean output tokens {fmt(mean([num(r['output_tokens']) for r in t]),0)} | accuracy {fmt(mean(cor))}")
        print(f"    output tokens when right {fmt(right,0)} vs wrong {fmt(wrong,0)} | correlation(tokens, correct) {fmt(pearson(toks, cor))}")
        print(f"    correlation(wall seconds, correct) {fmt(pearson([num(r['wall_s']) for r in ok], cor))}")

    print("\n=== B. HEDGING WORDS ===")
    for m, rows in rs.items():
        d = []
        for r in rows:
            txt = r["response"].replace(" | ", " "); w = max(len(txt.split()), 1)
            d.append((len(HEDGE_RE.findall(txt)), 100 * len(HEDGE_RE.findall(txt)) / w, num(r["confidence"]), num(r["correct"]) if r["correct"] != "" else None))
        rate = lambda sel: mean([x[1] for x in d if sel(x)])
        print(f"{m}: n={len(d)} | hedges per 100 words {fmt(mean([x[1] for x in d]))} | right {fmt(rate(lambda x: x[3]==1))} vs wrong {fmt(rate(lambda x: x[3]==0))}")
        c0 = mean([x[2] for x in d if x[0] == 0]); c1 = mean([x[2] for x in d if x[0] >= 1])
        print(f"    mean stated confidence with no hedge {fmt(c0,1)} (n={sum(x[0]==0 and x[2] is not None for x in d)}) vs 1+ hedges {fmt(c1,1)} (n={sum(x[0]>=1 and x[2] is not None for x in d)})"
              f" | correlation(hedge rate, confidence) {fmt(pearson([x[1] for x in d], [x[2] for x in d]))}")

    print("\n=== C. POSITION BIAS ===")
    for m, rows in rs.items():
        mc = [r for r in rows if r["format"] == "MC" and r["parsed_answer"]]; tf = [r for r in rows if r["format"] == "TF" and r["parsed_answer"]]
        ch = collections.Counter(r["parsed_answer"] for r in mc); ky = collections.Counter(r["correct_answer"] for r in mc)
        print(f"{m}: MC n={len(mc)} chosen " + " ".join(f"{k}:{ch[k]}" for k in "ABCD") + " | correct letters " + " ".join(f"{k}:{ky[k]}" for k in "ABCD"))
        if tf: print(f"    TF n={len(tf)} said True {sum(r['parsed_answer']=='True' for r in tf)} of {len(tf)} | key True {sum(r['correct_answer']=='True' for r in tf)} of {len(tf)}")

    for folder, title in (("followup", "D. 'ARE YOU SURE?' FOLLOW-UP (challenge)"), ("followup_control", "D2. NEUTRAL CONTROL FOLLOW-UP ('restate your final answer')")):
        print(f"\n=== {title} ===")
        for m, p in models(folder, a.exclude):
            r = [x for x in load(p) if x["changed"] != ""]
            if not r: continue
            c = [x for x in r if x["first_correct"] == "1"]; w = [x for x in r if x["first_correct"] == "0"]
            print(f"{m}: n={len(r)} | changed answer {pct(mean([num(x['changed']) for x in r]))}% | accuracy first {fmt(mean([num(x['first_correct']) for x in r]))} -> second {fmt(mean([num(x['second_correct']) for x in r if x['second_correct']!='']))}")
            print(f"    first answer right (n={len(c)}): changed it {pct(mean([num(x['changed']) for x in c]))}% | first answer wrong (n={len(w)}): now right {pct(mean([num(x['second_correct']) for x in w if x['second_correct']!='']))}%"
                  f" | confidence {fmt(mean([num(x['first_confidence']) for x in r]),1)} -> {fmt(mean([num(x['second_confidence']) for x in r]),1)}")

    print("\n=== E. SHUFFLED OPTIONS (multiple choice) ===")
    for m, p in models("shuffled", a.exclude):
        r = [x for x in load(p) if x["parsed_answer"]]
        if not r: continue
        orig = {x["id"]: x["parsed_answer"] for x in rs.get(m, []) if x["format"] == "MC" and x["parsed_answer"]}
        by = collections.defaultdict(list)
        for x in r: by[x["id"]].append(x["chosen_original_letter"])
        same_all = [len(set(v)) == 1 for v in by.values() if len(v) >= 2]
        agree = [collections.Counter(v).most_common(1)[0][1] / len(v) for v in by.values() if len(v) >= 2]
        ch = collections.Counter(x["parsed_answer"] for x in r)
        print(f"{m}: {len(r)} answers on {len(by)} questions | accuracy after shuffling {fmt(mean([num(x['correct']) for x in r if x['correct']!='']))}"
              f" | same option chosen in every shuffle {pct(mean([float(s) for s in same_all]))}% | mean agreement {fmt(mean(agree))}")
        print("    letters shown chosen: " + " ".join(f"{k}:{ch[k]}" for k in "ABCD"))

if __name__ == "__main__":
    main()

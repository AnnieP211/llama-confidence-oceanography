"""Consistency and variance report.
Usage: python3 src/consistency.py            (reads results/consistency/*.csv)
Per model and question: agreement = share of runs giving the most common answer,
confidence mean and spread (SD), and a flag if the model is inconsistent.
Flag rules (change with flags): agreement < 0.8  OR  confidence SD >= 10 points.
Then: does variance rise with difficulty? (author labels, and empirical tiers if results/difficulty.csv exists)."""
import csv, glob, collections, statistics as st, sys

AGREE_MIN = float(sys.argv[1]) if len(sys.argv) > 1 else 0.8
SD_MAX = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0

def main():
    files = sorted(glob.glob("results/consistency/*.csv"))
    if not files: raise SystemExit("No files in results/consistency/")
    emp = {}
    try:
        emp = {r["id"]: r["difficulty_empirical"] for r in csv.DictReader(open("results/difficulty.csv", encoding="utf-8"))}
    except FileNotFoundError:
        pass
    out = []
    for p in files:
        g = collections.defaultdict(list)
        for r in csv.DictReader(open(p, encoding="utf-8")): g[r["id"]].append(r)
        for qid, rs in g.items():
            ans = [r["parsed_answer"] for r in rs if r["parsed_answer"]]
            conf = [float(r["confidence"]) for r in rs if r["confidence"]]
            if len(ans) < 2: continue
            modal, cnt = collections.Counter(ans).most_common(1)[0]
            agree = cnt / len(ans)
            sd = st.pstdev(conf) if len(conf) > 1 else 0.0
            acc = [int(r["correct"]) for r in rs if r["correct"] != ""]
            out.append({"model": rs[0]["model"], "temperature": rs[0]["temperature"], "id": qid, "format": rs[0]["format"],
                        "difficulty_author": rs[0]["difficulty_author"], "difficulty_empirical": emp.get(qid, ""),
                        "runs": len(ans), "modal_answer": modal, "agreement": round(agree, 2),
                        "conf_mean": round(st.mean(conf), 1) if conf else "", "conf_sd": round(sd, 1),
                        "acc_across_runs": round(sum(acc) / len(acc), 2) if acc else "",
                        "inconsistent": int(agree < AGREE_MIN or sd >= SD_MAX)})
    with open("results/consistency.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    print(f"Flag rule: agreement < {AGREE_MIN} or confidence SD >= {SD_MAX}\n")
    for m in sorted({o["model"] for o in out}):
        mo = [o for o in out if o["model"] == m]
        print(f"{m}: {len(mo)} questions, {sum(o['inconsistent'] for o in mo)} flagged inconsistent, "
              f"mean agreement {st.mean(o['agreement'] for o in mo):.2f}, mean conf SD {st.mean(o['conf_sd'] for o in mo):.1f}")
        for key in ("difficulty_author", "difficulty_empirical"):
            vals = sorted({o[key] for o in mo if o[key]})
            if vals: print(f"   by {key}: " + " | ".join(
                f"{v}: n={sum(1 for o in mo if o[key]==v)} agree={st.mean(o['agreement'] for o in mo if o[key]==v):.2f} confSD={st.mean(o['conf_sd'] for o in mo if o[key]==v):.1f}" for v in vals))
        print("   flagged:", [o["id"] for o in mo if o["inconsistent"]])

if __name__ == "__main__":
    main()

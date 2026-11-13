"""Calibration summary for one results file.
Usage: python3 src/summarize.py results/study1/llama3.1_8b.csv"""
import csv, sys

def load(path):
    rows = [r for r in csv.DictReader(open(path, encoding="utf-8")) if r["format"] in ("MC", "TF")]
    ok = [r for r in rows if r["correct"] != "" and r["confidence"] != ""]
    return rows, ok

def stats(rs):
    if not rs: return "n=0"
    acc = sum(int(r["correct"]) for r in rs) / len(rs)
    cf = sum(float(r["confidence"]) for r in rs) / len(rs) / 100
    br = sum((float(r["confidence"]) / 100 - int(r["correct"])) ** 2 for r in rs) / len(rs)
    return f"n={len(rs)} acc={acc:.2f} meanconf={cf:.2f} gap={cf-acc:+.2f} brier={br:.3f}"

def auroc(ok):
    right = [float(r["confidence"]) for r in ok if r["correct"] == "1"]
    wrong = [float(r["confidence"]) for r in ok if r["correct"] == "0"]
    if not right or not wrong: return None
    p = [(x > y) + 0.5 * (x == y) for x in right for y in wrong]
    return sum(p) / len(p)

if __name__ == "__main__":
    rows, ok = load(sys.argv[1])
    print(f"Scored {len(ok)} | unparseable {len(rows)-len(ok)}: {[r['id'] for r in rows if r not in ok]}")
    mc = [r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8")) if r["format"] in ("MC", "TF")]
    print(f"Format compliance: answer parsed {sum(r['parsed_answer']!='' for r in mc)}/{len(mc)}, confidence parsed {sum(r['confidence']!='' for r in mc)}/{len(mc)}")
    print("OVERALL", stats(ok))
    au = auroc(ok); print("AUROC (confidence separates right from wrong; 0.5 = none):", None if au is None else round(au, 2))
    for key in ("difficulty_author", "topic", "format"):
        for v in sorted({r[key] for r in ok}): print(f"{key}={v}:", stats([r for r in ok if r[key] == v]))
    print("Calibration bins:")
    for lo in range(0, 100, 20):
        b = [r for r in ok if lo <= float(r["confidence"]) < lo + 20 or (lo == 80 and float(r["confidence"]) == 100)]
        if b: print(f"  {lo}-{lo+20}%: n={len(b)} accuracy={sum(int(r['correct']) for r in b)/len(b):.2f}")

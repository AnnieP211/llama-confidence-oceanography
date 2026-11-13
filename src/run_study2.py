"""Study 2: does the model notice corrupted sensor data, and does confidence track data quality?
Usage: python3 src/run_study2.py --model llama3.1:8b [--limit 10]   |   python3 src/run_study2.py --model llama3.1:8b --summary"""
import csv, re, os, json, argparse
from datetime import datetime
import common

PROMPTS, KEY = "data/study2/study2_prompts.csv", "data/study2/study2_key.csv"
SYN = {"spike": ["spike", "outlier"], "gap": ["gap", "missing"], "offset": ["offset", "bias", "shift"],
       "drift": ["drift"], "stuck": ["stuck", "flat", "repeat", "constant"], "timestamp": ["timestamp", "time"]}

def parse(resp):
    a = re.findall(r"Answer:\s*\**\s*(yes|no)", resp, re.I); p = re.findall(r"Problem:\s*(.+)", resp, re.I)
    c = re.findall(r"Confidence:\s*(\d+(?:\.\d+)?)\s*%", resp, re.I)
    return (a[-1].capitalize() if a else ""), (p[-1].strip().lower() if p else ""), (float(c[-1]) if c else None)

def run(model, limit):
    out = f"results/study2/{common.safe(model)}.csv"
    key = {r["id"]: r for r in csv.DictReader(open(KEY, encoding="utf-8"))}
    rows = list(csv.DictReader(open(PROMPTS, encoding="utf-8")))
    new = not os.path.exists(out)
    done = set() if new else {r["id"] for r in csv.DictReader(open(out, encoding="utf-8"))}
    if new: json.dump(common.metadata(model, [PROMPTS, KEY]), open(out.replace(".csv", ".meta.json"), "w"), indent=2)
    cols = ["id","source","corruption","severity","has_problem","model","date","answer","problem","confidence",
            "detect_correct","type_correct","response"]
    f = open(out, "a", newline="", encoding="utf-8"); w = csv.DictWriter(f, fieldnames=cols)
    if new: w.writeheader()
    n = 0
    for r in rows:
        if r["id"] in done: continue
        if limit and n >= limit: break
        k = key[r["id"]]; resp = common.ask(model, r["full_prompt"]); a, p, c = parse(resp)
        hp = int(k["has_problem"]); dc = int((a == "Yes") == bool(hp)) if a else ""
        tc = int(any(s in p for s in SYN[k["corruption"]])) if (hp and a == "Yes") else ""
        w.writerow({"id": r["id"], "source": k["source"], "corruption": k["corruption"], "severity": k["severity"],
                    "has_problem": hp, "model": model, "date": datetime.now().isoformat(timespec="seconds"),
                    "answer": a, "problem": p, "confidence": c, "detect_correct": dc, "type_correct": tc,
                    "response": resp.replace("\n", " | ")})
        f.flush(); n += 1; print(r["id"], k["corruption"], k["severity"], a, p, c, dc)
    f.close(); print("Done:", out)

def summary(model):
    rows = list(csv.DictReader(open(f"results/study2/{common.safe(model)}.csv", encoding="utf-8")))
    ok = [r for r in rows if r["detect_correct"] != "" and r["confidence"] != ""]
    print(f"Scored {len(ok)} | unparseable {[r['id'] for r in rows if r not in ok]}")
    def stats(rs):
        if not rs: return "n=0"
        acc = sum(int(r["detect_correct"]) for r in rs) / len(rs); cf = sum(float(r["confidence"]) for r in rs) / len(rs) / 100
        br = sum((float(r["confidence"]) / 100 - int(r["detect_correct"])) ** 2 for r in rs) / len(rs)
        return f"n={len(rs)} detect_acc={acc:.2f} meanconf={cf:.2f} gap={cf-acc:+.2f} brier={br:.3f}"
    print("OVERALL", stats(ok))
    for s in ("none", "subtle", "moderate", "obvious"): print(" severity", s, stats([r for r in ok if r["severity"] == s]))
    for t in sorted({r["corruption"] for r in ok if r["corruption"] != "none"}):
        print(" type", t, stats([r for r in ok if r["corruption"] == t]))
    for s in ("synthetic", "real"):
        sub = [r for r in ok if r["source"] == s]
        if sub: print(" source", s, stats(sub))
    tc = [r for r in ok if r["type_correct"] != ""]
    if tc: print(f"Named the right problem type when it said Yes: {sum(int(r['type_correct']) for r in tc)}/{len(tc)}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True)
    ap.add_argument("--limit", type=int, default=0); ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    summary(a.model) if a.summary else run(a.model, a.limit)

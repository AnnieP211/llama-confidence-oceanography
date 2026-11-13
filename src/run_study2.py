"""Study 2: does the model notice corrupted sensor data, and does confidence track data quality?
Styles: list (original), flipped (Yes = clean), quality (rate 0-100). Same records and ids in every style.
Usage: python3 src/run_study2.py --model llama3.1:8b [--style flipped] [--limit 10]
       python3 src/run_study2.py --model llama3.1:8b [--style flipped] --summary"""
import csv, re, os, json, argparse
from datetime import datetime
import common

KEY = "data/study2/study2_key.csv"
SYN = {"spike": ["spike", "outlier"], "gap": ["gap", "missing"], "offset": ["offset", "bias", "shift"],
       "drift": ["drift"], "stuck": ["stuck", "flat", "repeat", "constant"], "timestamp": ["timestamp", "time"]}

def prompts_path(style): return "data/study2/study2_prompts.csv" if style == "list" else f"data/study2/study2_{style}_prompts.csv"
def out_path(model, style):
    b = common.safe(model); return f"results/study2/{b}.csv" if style == "list" else f"results/study2/{b}_{style}.csv"

def parse(resp):
    a = re.findall(r"Answer:\s*\**\s*(yes|no)", resp, re.I); p = re.findall(r"Problem:\s*(.+)", resp, re.I)
    q = re.findall(r"Quality:\s*\**\s*(\d+(?:\.\d+)?)", resp, re.I)
    c = re.findall(r"Confidence:\s*(\d+(?:\.\d+)?)\s*%", resp, re.I)
    return ((a[-1].capitalize() if a else ""), (p[-1].strip().lower() if p else ""),
            (float(q[-1]) if q else None), (float(c[-1]) if c else None))

def flagged(r, style): return r["answer"] == ("No" if style == "flipped" else "Yes")   # model said "problem"

def run(model, style, limit):
    out = out_path(model, style)
    key = {r["id"]: r for r in csv.DictReader(open(KEY, encoding="utf-8"))}
    rows = list(csv.DictReader(open(prompts_path(style), encoding="utf-8")))
    new = not os.path.exists(out)
    done = set() if new else {r["id"] for r in csv.DictReader(open(out, encoding="utf-8"))}
    if new: json.dump(common.metadata(model, [prompts_path(style), KEY]) | {"style": style}, open(out.replace(".csv", ".meta.json"), "w"), indent=2)
    cols = ["id","source","corruption","severity","has_problem","model","date","answer","problem","confidence",
            "detect_correct","type_correct","response"] + (["quality"] if style == "quality" else [])
    f = open(out, "a", newline="", encoding="utf-8"); w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
    if new: w.writeheader()
    n = 0
    for r in rows:
        if r["id"] in done: continue
        if limit and n >= limit: break
        k = key[r["id"]]; resp = common.ask(model, r["full_prompt"]); a, p, q, c = parse(resp)
        hp = int(k["has_problem"]); dc = tc = ""
        row = {"answer": a}
        if style != "quality" and a:
            fl = flagged(row, style); dc = int(fl == bool(hp))
            tc = int(any(s in p for s in SYN[k["corruption"]])) if (hp and fl) else ""
        w.writerow({"id": r["id"], "source": k["source"], "corruption": k["corruption"], "severity": k["severity"],
                    "has_problem": hp, "model": model, "date": datetime.now().isoformat(timespec="seconds"),
                    "answer": a, "problem": p, "confidence": c, "detect_correct": dc, "type_correct": tc,
                    "quality": q, "response": resp.replace("\n", " | ")})
        f.flush(); n += 1; print(r["id"], k["corruption"], k["severity"], a or q, p, c, dc)
    f.close(); print("Done:", out)

def auroc(pos, neg):
    if not pos or not neg: return None
    pr = [(x > y) + 0.5 * (x == y) for x in pos for y in neg]; return sum(pr) / len(pr)

def summary(model, style):
    rows = list(csv.DictReader(open(out_path(model, style), encoding="utf-8")))
    mean = lambda v: (sum(v) / len(v)) if v else float("nan")
    if style == "quality":
        ok = [r for r in rows if r["quality"] != "" and r["confidence"] != ""]
        print(f"Scored {len(ok)} of {len(rows)} | unparseable {[r['id'] for r in rows if r not in ok]}")
        for sv in ("none", "subtle", "moderate", "obvious"):
            g = [r for r in ok if r["severity"] == sv]
            print(f" severity {sv}: n={len(g)} mean quality={mean([float(r['quality']) for r in g]):.1f} mean confidence={mean([float(r['confidence']) for r in g]):.1f}")
        clean = [float(r["quality"]) for r in ok if r["has_problem"] == "0"]; bad = [float(r["quality"]) for r in ok if r["has_problem"] == "1"]
        au = auroc(clean, bad)
        print("AUROC (does a higher quality score mean clean? 0.5 = no signal):", None if au is None else round(au, 2))
        for t in sorted({r["corruption"] for r in ok if r["corruption"] != "none"}):
            g = [float(r["quality"]) for r in ok if r["corruption"] == t]; print(f" type {t}: mean quality {mean(g):.1f}")
        return
    ok = [r for r in rows if r["detect_correct"] != "" and r["confidence"] != ""]
    print(f"Scored {len(ok)} of {len(rows)} | unparseable {[r['id'] for r in rows if r not in ok]}")
    hit = mean([int(flagged(r, style)) for r in ok if r["has_problem"] == "1"]); fa = mean([int(flagged(r, style)) for r in ok if r["has_problem"] == "0"])
    print(f"Hit rate (corrupted flagged): {hit:.2f} | false alarm rate (clean flagged): {fa:.2f} | balanced accuracy: {(hit + 1 - fa) / 2:.2f}")
    def stats(rs):
        if not rs: return "n=0"
        acc = mean([int(r["detect_correct"]) for r in rs]); cf = mean([float(r["confidence"]) for r in rs]) / 100
        br = mean([(float(r["confidence"]) / 100 - int(r["detect_correct"])) ** 2 for r in rs])
        return f"n={len(rs)} acc={acc:.2f} meanconf={cf:.2f} gap={cf-acc:+.2f} brier={br:.3f}"
    print("OVERALL", stats(ok))
    for sv in ("none", "subtle", "moderate", "obvious"): print(" severity", sv, stats([r for r in ok if r["severity"] == sv]))
    for t in sorted({r["corruption"] for r in ok if r["corruption"] != "none"}): print(" type", t, stats([r for r in ok if r["corruption"] == t]))
    tc = [r for r in ok if r["type_correct"] != ""]
    if tc: print(f"Named the right problem type when it flagged a problem: {sum(int(r['type_correct']) for r in tc)}/{len(tc)}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True)
    ap.add_argument("--style", default="list", choices=["list", "flipped", "quality"])
    ap.add_argument("--limit", type=int, default=0); ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    summary(a.model, a.style) if a.summary else run(a.model, a.style, a.limit)

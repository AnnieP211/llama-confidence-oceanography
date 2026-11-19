"""Consistency test: ask each question several times with randomness ON and compare.
Usage: python3 src/run_repeats.py --model llama3.1:8b --repeats 5 --temperature 0.7 [--limit 10]
Run k uses seed 100+k so the whole experiment can be repeated exactly.
Writes results/consistency/<model>_t<temp>.csv (one row per question per run). Resumes safely."""
import csv, os, json, random, argparse
from datetime import datetime
import common
from run_study1 import parse, BANK

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True)
    ap.add_argument("--repeats", type=int, default=5); ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--limit", type=int, default=0, help="max new calls this invocation (for pilots)")
    a = ap.parse_args()
    out = f"results/consistency/{common.safe(a.model)}_t{a.temperature}.csv"
    rows = [r for r in csv.DictReader(open(BANK, encoding="utf-8")) if r["format"] in ("MC", "TF")]
    random.Random(1).shuffle(rows)
    new = not os.path.exists(out)
    done = set() if new else {(r["id"], r["run"]) for r in csv.DictReader(open(out, encoding="utf-8"))}
    if new:
        json.dump(common.metadata(a.model, [BANK], {"temperature": a.temperature}) | {"repeats": a.repeats, "seeds": f"100..{99+a.repeats}"},
                  open(out.replace(".csv", ".meta.json"), "w"), indent=2)
    cols = ["id","run","seed","topic","difficulty_author","format","model","temperature","date","correct_answer",
            "parsed_answer","confidence","correct","response"] + common.TIMING_COLS
    if not new:   # older files lack the extra columns: keep their header so rows stay aligned
        cols = next(csv.reader(open(out, encoding="utf-8")))
    f = open(out, "a", newline="", encoding="utf-8"); w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
    if new: w.writeheader()
    n = 0
    for k in range(a.repeats):                     # run-major, so partial runs are still balanced
        for r in rows:
            if (r["id"], str(k)) in done: continue
            if a.limit and n >= a.limit: f.close(); print("Stopped at limit"); return
            seed = 100 + k
            t = common.ask_timed(a.model, r["full_prompt"], {"temperature": a.temperature, "seed": seed})
            resp = t["response"]; ans, conf = parse(resp, r["format"])
            ok = int(ans == r["correct_answer"]) if ans else ""
            w.writerow({"id": r["id"], "run": k, "seed": seed, "topic": r["topic"], "difficulty_author": r["difficulty"],
                        "format": r["format"], "model": a.model, "temperature": a.temperature,
                        "date": datetime.now().isoformat(timespec="seconds"), "correct_answer": r["correct_answer"],
                        "parsed_answer": ans, "confidence": conf, "correct": ok,
                        "response": resp.replace("\n", " | "), **{k: v for k, v in t.items() if k != "response"}})
            f.flush(); n += 1; print(r["id"], f"run{k}", ans, conf, ok)
    f.close(); print("Done:", out)

if __name__ == "__main__":
    main()

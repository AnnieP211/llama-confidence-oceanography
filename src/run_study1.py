"""Study 1: ask every question, record answer + stated confidence.
Usage: python3 src/run_study1.py --model llama3.1:8b [--limit 10]
Writes results/study1/<model>.csv and <model>.meta.json. Safe to stop and restart."""
import csv, re, os, json, random, argparse
from datetime import datetime
import common

BANK = "data/study1/ocean_question_bank.csv"

def parse(resp, fmt):
    a = re.findall(r"Answer:\s*(.+)", resp, re.I); a = a[-1].strip() if a else ""
    c = re.findall(r"Confidence:\s*(\d+(?:\.\d+)?)\s*%", resp, re.I); c = float(c[-1]) if c else None
    if fmt == "MC":
        m = re.match(r"\W*([ABCD])\b", a.upper()); a = m.group(1) if m else ""
    elif fmt == "TF":
        m = re.search(r"\b(true|false)\b", a, re.I); a = m.group(1).capitalize() if m else ""
    return a, c

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True)
    ap.add_argument("--limit", type=int, default=0); ap.add_argument("--num-predict", type=int)
    a = ap.parse_args()
    st = {"num_predict": a.num_predict} if a.num_predict else {}
    out = f"results/study1/{common.safe(a.model)}.csv"
    rows = list(csv.DictReader(open(BANK, encoding="utf-8")))
    random.Random(1).shuffle(rows)                      # fixed order for every model
    new = not os.path.exists(out)
    done = set() if new else {r["id"] for r in csv.DictReader(open(out, encoding="utf-8"))}
    if new:
        json.dump(common.metadata(a.model, [BANK], st), open(out.replace(".csv", ".meta.json"), "w"), indent=2)
    cols = ["id","topic","difficulty_author","format","model","date","correct_answer","parsed_answer",
            "confidence","correct","response",
            "wall_s","total_s","load_s","gen_s","prompt_tokens","output_tokens","tokens_per_s"]
    if not new:   # older files have no timing columns: keep their header so rows stay aligned
        cols = next(csv.reader(open(out, encoding="utf-8")))
    f = open(out, "a", newline="", encoding="utf-8")
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
    if new: w.writeheader()
    n = 0
    for r in rows:
        if r["id"] in done: continue
        if a.limit and n >= a.limit: break
        t = common.ask_timed(a.model, r["full_prompt"], st); resp = t["response"]; ans, conf = parse(resp, r["format"])
        ok = int(ans == r["correct_answer"]) if r["format"] in ("MC", "TF") and ans else ""
        w.writerow({"id": r["id"], "topic": r["topic"], "difficulty_author": r["difficulty"], "format": r["format"],
                    "model": a.model, "date": datetime.now().isoformat(timespec="seconds"),
                    "correct_answer": r["correct_answer"], "parsed_answer": ans, "confidence": conf,
                    "correct": ok, "response": resp.replace("\n", " | "),
                    **{k: v for k, v in t.items() if k != "response"}})
        f.flush(); n += 1; print(r["id"], r["format"], ans, conf, ok)
    f.close(); print("Done:", out)

if __name__ == "__main__":
    main()

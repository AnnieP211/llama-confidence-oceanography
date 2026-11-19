"""Shuffled-options test (multiple choice only). The same question is asked with its options in a new order.
If the model knows the answer it should pick the same OPTION TEXT every time; if it picks the same LETTER, that is position bias.
Usage: python3 src/run_shuffled.py --model llama3.1:8b [--perms 3] [--limit 5]
Each (question, permutation) uses a fixed shuffle (seeded by id and permutation number), so it is repeatable.
Writes results/shuffled/<model>.csv. Resumes safely. True/false cannot be shuffled and is skipped."""
import csv, os, json, random, argparse
from datetime import datetime
import common
from run_study1 import parse, BANK

def shuffle_options(opt_text, qid, k):
    items = [l.split(")", 1)[1].strip() for l in opt_text.split("\n")]   # option texts in original order A..D
    idx = list(range(len(items))); random.Random(f"{qid}-{k}").shuffle(idx)
    block = "\n".join(f"{'ABCD'[i]}) {items[j]}" for i, j in enumerate(idx))
    return block, idx          # idx[i] = original position of the option now shown at position i

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True)
    ap.add_argument("--perms", type=int, default=3); ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    out = f"results/shuffled/{common.safe(a.model)}.csv"; os.makedirs("results/shuffled", exist_ok=True)
    rows = [r for r in csv.DictReader(open(BANK, encoding="utf-8")) if r["format"] == "MC"]
    random.Random(1).shuffle(rows)
    new = not os.path.exists(out)
    done = set() if new else {(r["id"], r["perm"]) for r in csv.DictReader(open(out, encoding="utf-8"))}
    if new:
        json.dump(common.metadata(a.model, [BANK]) | {"perms": a.perms}, open(out.replace(".csv", ".meta.json"), "w"), indent=2)
    cols = ["id","perm","topic","difficulty_author","model","date","order","correct_answer_original","correct_answer_shown",
            "parsed_answer","chosen_original_letter","confidence","correct","response"] + common.TIMING_COLS
    f = open(out, "a", newline="", encoding="utf-8"); w = csv.DictWriter(f, fieldnames=cols)
    if new: w.writeheader()
    n = 0
    for k in range(a.perms):
        for r in rows:
            if (r["id"], str(k)) in done: continue
            if a.limit and n >= a.limit: f.close(); print("Stopped at limit"); return
            block, idx = shuffle_options(r["options"], r["id"], k)
            assert r["options"] in r["full_prompt"]
            prompt = r["full_prompt"].replace(r["options"], block)
            key_shown = "ABCD"[idx.index("ABCD".index(r["correct_answer"]))]
            t = common.ask_timed(a.model, prompt); resp = t["response"]; ans, conf = parse(resp, "MC")
            chosen = "ABCD"[idx["ABCD".index(ans)]] if ans else ""
            w.writerow({"id": r["id"], "perm": k, "topic": r["topic"], "difficulty_author": r["difficulty"], "model": a.model,
                        "date": datetime.now().isoformat(timespec="seconds"), "order": "".join("ABCD"[j] for j in idx),
                        "correct_answer_original": r["correct_answer"], "correct_answer_shown": key_shown, "parsed_answer": ans,
                        "chosen_original_letter": chosen, "confidence": conf, "correct": int(ans == key_shown) if ans else "",
                        "response": resp.replace("\n", " | "), **{k2: v for k2, v in t.items() if k2 != "response"}})
            f.flush(); n += 1; print(r["id"], f"perm{k}", ans, conf)
    f.close(); print("Done:", out)

if __name__ == "__main__":
    main()

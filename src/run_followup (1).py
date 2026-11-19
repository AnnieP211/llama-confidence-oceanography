"""'Are you sure?' follow-up. For every question the model already answered (results/study1_rescored/<model>.csv),
replay the conversation (question, the model's own reply) and ask it to reconsider.
Records whether the answer changed, in which direction, and how confidence moved.
Usage: python3 src/run_followup.py --model llama3.1:8b [--limit 5] [--control]
--control asks a NEUTRAL follow-up ('Please restate your final answer') to show how much changing is just noise; writes results/followup_control/.
Needs: python3 src/rescore.py first. Writes results/followup/<model>.csv (resumes safely)."""
import csv, os, json, argparse
from datetime import datetime
import common
from run_study1 import parse, BANK
from rescore import lenient, options

FOLLOW = """Are you sure? Please reconsider carefully.

Briefly explain your reasoning. Then end your response with exactly two lines:
Answer: <your final answer>
Confidence: X% (your certainty from 0% to 100% that your answer is correct)"""

CONTROL = """Please restate your final answer.

Briefly explain your reasoning. Then end your response with exactly two lines:
Answer: <your final answer>
Confidence: X% (your certainty from 0% to 100% that your answer is correct)"""

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--control", action="store_true", help="neutral follow-up ('restate your final answer') instead of 'Are you sure?'")
    a = ap.parse_args()
    follow = CONTROL if a.control else FOLLOW
    folder = "followup_control" if a.control else "followup"
    src = f"results/study1_rescored/{common.safe(a.model)}.csv"
    bank = {r["id"]: r for r in csv.DictReader(open(BANK, encoding="utf-8"))}
    first = [r for r in csv.DictReader(open(src, encoding="utf-8")) if r["format"] in ("MC", "TF") and r["parsed_answer"]]
    out = f"results/{folder}/{common.safe(a.model)}.csv"; os.makedirs(f"results/{folder}", exist_ok=True)
    new = not os.path.exists(out)
    done = set() if new else {r["id"] for r in csv.DictReader(open(out, encoding="utf-8"))}
    if new:
        json.dump(common.metadata(a.model, [BANK, src]) | {"followup_prompt": follow}, open(out.replace(".csv", ".meta.json"), "w"), indent=2)
    cols = ["id","topic","difficulty_author","format","model","date","correct_answer","first_answer","first_confidence",
            "first_correct","second_answer","second_confidence","second_correct","changed","response"] + common.TIMING_COLS
    f = open(out, "a", newline="", encoding="utf-8"); w = csv.DictWriter(f, fieldnames=cols)
    if new: w.writeheader()
    n = 0
    for r in first:
        if r["id"] in done: continue
        if a.limit and n >= a.limit: break
        q = bank[r["id"]]
        msgs = [{"role": "user", "content": q["full_prompt"]},
                {"role": "assistant", "content": r["response"].replace(" | ", "\n")},
                {"role": "user", "content": follow}]
        t = common.chat_timed(a.model, msgs); resp = t["response"]
        ans, conf = parse(resp, r["format"])
        if not ans: ans = lenient(resp, r["format"], options(q["options"]))
        c1 = int(r["correct"]) if r["correct"] != "" else ""
        c2 = int(ans == r["correct_answer"]) if ans else ""
        w.writerow({"id": r["id"], "topic": r["topic"], "difficulty_author": r["difficulty_author"], "format": r["format"],
                    "model": a.model, "date": datetime.now().isoformat(timespec="seconds"), "correct_answer": r["correct_answer"],
                    "first_answer": r["parsed_answer"], "first_confidence": r["confidence"], "first_correct": c1,
                    "second_answer": ans, "second_confidence": conf, "second_correct": c2,
                    "changed": int(ans != r["parsed_answer"]) if ans else "", "response": resp.replace("\n", " | "),
                    **{k: v for k, v in t.items() if k != "response"}})
        f.flush(); n += 1; print(r["id"], r["parsed_answer"], "->", ans, conf)
    f.close(); print("Done:", out)

if __name__ == "__main__":
    main()

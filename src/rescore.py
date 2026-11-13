"""Re-read saved responses with a more lenient ANSWER parser (confidence stays strict).
Raw files in results/study1/ are never changed; rescored copies go to results/study1_rescored/.
Strict   = needs 'Answer: X' on its own line (what the prompt asked for).
Lenient  = also accepts 'the best/correct answer is B', 'Answer: <option text>', 'is True/False'.
Column answer_source is 'strict', 'lenient' or 'none'. Confidence is NEVER inferred: if the model
did not write 'Confidence: NN%', it stays blank.
Usage: python3 src/rescore.py"""
import csv, glob, os, re

BANK = "data/study1/ocean_question_bank.csv"

def options(txt):
    d = {}
    for line in (txt or "").split("\n"):
        m = re.match(r"\s*([ABCD])\)\s*(.+)", line)
        if m: d[m.group(1)] = m.group(2).strip().lower()
    return d

def lenient(resp, fmt, opts):
    r = resp.replace(" | ", "\n")
    if fmt == "MC":
        m = re.findall(r"(?:best|correct|right)\s+(?:answer|option|choice)\s*(?:is|would be|:)\s*\**\(?([ABCD])\b", r, re.I)
        if m: return m[-1].upper()
        a = re.findall(r"Answer:\s*\**\s*(.+)", r, re.I)
        if a:
            t = a[-1].strip().strip("*").lower()
            hits = [k for k, v in opts.items() if v and (v in t or t in v) and len(t) > 2]
            if len(hits) == 1: return hits[0]
    elif fmt == "TF":
        m = re.findall(r"(?:answer|statement|claim)\s+(?:is|would be)\s*\**\s*(true|false)\b", r, re.I)
        if m: return m[-1].capitalize()
    return ""

def main():
    bank = {r["id"]: r for r in csv.DictReader(open(BANK, encoding="utf-8"))}
    for p in sorted(glob.glob("results/study1/*.csv")):
        rows = list(csv.DictReader(open(p, encoding="utf-8")))
        cols = list(rows[0].keys()) + ["answer_source"]
        n_len = n_none = 0
        for r in rows:
            r["answer_source"] = ""
            if r["format"] not in ("MC", "TF"): continue
            if r["parsed_answer"]: r["answer_source"] = "strict"; continue
            a = lenient(r["response"], r["format"], options(bank[r["id"]]["options"]))
            if a:
                r["parsed_answer"], r["answer_source"] = a, "lenient"
                r["correct"] = int(a == r["correct_answer"]); n_len += 1
            else:
                r["answer_source"] = "none"; n_none += 1
        out = "results/study1_rescored/" + os.path.basename(p)
        w = csv.DictWriter(open(out, "w", newline="", encoding="utf-8"), fieldnames=cols)
        w.writeheader(); w.writerows(rows)
        mc = [r for r in rows if r["format"] in ("MC", "TF")]
        print(f"{os.path.basename(p)}: {len(mc)} MC/TF | strict {sum(r['answer_source']=='strict' for r in mc)} | "
              f"recovered {n_len} | no answer {n_none} | has confidence {sum(r['confidence']!='' for r in mc)}")

if __name__ == "__main__":
    main()

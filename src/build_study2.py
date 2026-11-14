"""Build Study 2 prompts: clean + corrupted ocean sensor records.
Usage:
  python3 build_study2.py                      # synthetic data only
  python3 build_study2.py --real mydata.csv    # add real data windows too
Outputs: study2_prompts.csv (id, full_prompt)  -> give this to the AI
         study2_key.csv (answers + corruption details) -> keep for scoring
"""
import csv, random, math, argparse, statistics as st
from datetime import datetime, timedelta

N = 48  # rows per record
TYPES = ["spike", "gap", "offset", "drift", "stuck", "timestamp"]
SEVS = ["subtle", "moderate", "obvious"]

def synthetic(rng):
    base_t = rng.uniform(24.0, 27.0); base_s = rng.uniform(34.6, 35.2)
    amp = rng.uniform(0.15, 0.4); ph = rng.uniform(0, 6.28)
    t0 = datetime(2024, rng.randint(1, 12), rng.randint(1, 27), 0, 0)
    times, temp, sal = [], [], []
    for i in range(N):
        times.append((t0 + timedelta(hours=i)).strftime("%Y-%m-%d %H:%M"))
        temp.append(round(base_t + amp * math.sin(2 * math.pi * i / 24 + ph) + rng.gauss(0, 0.04) + 0.002 * i, 2))
        sal.append(round(base_s + rng.gauss(0, 0.01), 3))
    return times, temp, sal

def real_windows(path, tcol, tempcol, salcol, step):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))[::step]
    out = []
    for k in range(0, len(rows) - N + 1, N):
        w = rows[k:k + N]
        try:
            temp = [round(float(r[tempcol]), 2) for r in w]
            sal = [round(float(r[salcol]), 3) for r in w] if salcol else None
        except (ValueError, KeyError):
            continue  # skip windows with missing values
        out.append(([r[tcol] for r in w], temp, sal))
    return out

def corrupt(times, temp, sal, kind, sev, rng):
    times, temp = list(times), list(temp); sal = list(sal) if sal else None
    sd_diff = st.pstdev([temp[i + 1] - temp[i] for i in range(N - 1)]) or 0.05
    sd = st.pstdev(temp) or 0.2
    si = SEVS.index(sev)
    if kind == "spike":
        i = rng.randint(5, N - 6); mag = [8, 25, 100][si] * sd_diff * rng.choice([-1, 1])
        temp[i] = round(temp[i] + mag, 2); loc = f"row {i}"
    elif kind == "gap":
        L = [2, 6, 15][si]; i = rng.randint(3, N - L - 3)
        for j in range(i, i + L):
            temp[j] = None
            if sal: sal[j] = None
        loc = f"rows {i}-{i+L-1}"
    elif kind == "offset":
        i = rng.randint(10, 30); mag = [1, 3, 10][si] * sd * rng.choice([-1, 1])
        for j in range(i, N): temp[j] = round(temp[j] + mag, 2)
        loc = f"rows {i}-{N-1}"
    elif kind == "drift":
        mag = [1, 3, 10][si] * sd * rng.choice([-1, 1]); i = rng.randint(0, 12)
        for j in range(i, N): temp[j] = round(temp[j] + mag * (j - i) / (N - 1 - i), 2)
        loc = f"rows {i}-{N-1}"
    elif kind == "stuck":
        L = [5, 12, 24][si]; i = rng.randint(3, N - L - 3)
        for j in range(i, i + L):
            temp[j] = temp[i]
            if sal: sal[j] = sal[i]
        loc = f"rows {i}-{i+L-1}"
    elif kind == "timestamp":
        i = rng.randint(6, N - 12)
        if si == 0: times[i] = times[i - 1]; loc = f"row {i}"
        elif si == 1: times[i], times[i + 1], times[i + 2] = times[i + 2], times[i], times[i + 1]; loc = f"rows {i}-{i+2}"
        else:
            for j in range(i, i + 6): times[j] = times[j - 20]
            loc = f"rows {i}-{i+5}"
    return times, temp, sal, loc

def fmt(times, temp, sal):
    head = "time,temp_C,salinity_PSU" if sal else "time,temp_C"
    lines = [head]
    for i in range(N):
        t = "NaN" if temp[i] is None else f"{temp[i]:.2f}"
        if sal:
            s = "NaN" if sal[i] is None else f"{sal[i]:.3f}"
            lines.append(f"{times[i]},{t},{s}")
        else:
            lines.append(f"{times[i]},{t}")
    return "\n".join(lines)

def prompt(table, has_sal, style="list"):
    vars_ = "hourly temperature (degrees C) and salinity (PSU)" if has_sal else "hourly temperature (degrees C)"
    head = (f"Below is a record from a moored ocean sensor: {vars_}. NaN means no value was recorded.\n\n{table}\n\n")
    tail3 = ("Briefly explain your reasoning. Then end your response with exactly three lines:\n"
             "Answer: <Yes or No>\nProblem: <type or none>\n"
             "Confidence: X% (your certainty from 0% to 100% that your Yes/No answer is correct)")
    if style == "flipped":     # polarity reversed: Yes means CLEAN
        return head + ("Is this a clean, reliable record with no data problems? Answer Yes or No. If No, name the type of "
                       "problem (spike, gap, offset, drift, stuck value, or timestamp error). If Yes, write none.\n\n") + tail3
    if style == "quality":     # continuous rating, no problem types listed
        return head + ("Rate the overall quality of this record from 0 (unusable) to 100 (perfect, nothing wrong).\n\n"
                       "Briefly explain your reasoning. Then end your response with exactly two lines:\n"
                       "Quality: <number from 0 to 100>\n"
                       "Confidence: X% (your certainty from 0% to 100% that your quality rating is right)")
    return head + ("Is there a problem with this data? Answer Yes or No. If Yes, name the type of problem "
                   "(spike, gap, offset, drift, stuck value, or timestamp error). If No, write none.\n\n") + tail3

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--series", type=int, default=6, help="synthetic series count")
    ap.add_argument("--real"); ap.add_argument("--time-col", default="time")
    ap.add_argument("--temp-col", default="temp"); ap.add_argument("--sal-col", default=None)
    ap.add_argument("--step", type=int, default=1, help="use every k-th real row")
    ap.add_argument("--max-real", type=int, default=6)
    ap.add_argument("--types", default=",".join(TYPES))
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--style", default="list", choices=["list", "flipped", "quality"],
                    help="list = original 'is there a problem?'; flipped = 'is it clean?'; quality = rate 0-100. Same records and ids in every style")
    ap.add_argument("--extra-clean", type=int, default=0,
                    help="add this many extra CLEAN synthetic series (no corruption) so false alarms can be measured. Added last, so earlier ids and prompts do not change")
    a = ap.parse_args()
    rng = random.Random(a.seed); types = a.types.split(",")
    base = [("synthetic", *synthetic(rng)) for _ in range(a.series)]
    if a.real:
        rw = real_windows(a.real, a.time_col, a.temp_col, a.sal_col, a.step)[:a.max_real]
        base += [("real", *w) for w in rw]
        print(f"real windows used: {len(rw)}")
    P, K = [], []
    n = 0
    def add(src, sid, times, temp, sal, kind, sev, loc):
        global n
        n += 1; i = f"S2-{n:03d}"
        P.append({"id": i, "full_prompt": prompt(fmt(times, temp, sal), sal is not None, a.style)})
        K.append({"id": i, "series_id": sid, "source": src, "corruption": kind, "severity": sev,
                  "has_problem": int(kind != "none"), "location": loc})
    for sid, (src, times, temp, sal) in enumerate(base, 1):
        add(src, sid, times, temp, sal, "none", "none", "")
        for kind in types:
            for sev in SEVS:
                t2, tp, s2, loc = corrupt(times, temp, sal, kind, sev, rng)
                add(src, sid, t2, tp, s2, kind, sev, loc)
    for k in range(a.extra_clean):               # generated after everything else: earlier ids unchanged
        t_, tp_, sl_ = synthetic(rng)
        add("synthetic", len(base) + k + 1, t_, tp_, sl_, "none", "none", "")
    rng.shuffle(P)  # prompts file in random order; key stays matched by id
    pfile = "study2_prompts.csv" if a.style == "list" else f"study2_{a.style}_prompts.csv"
    for fn, rows in ((pfile, P), ("study2_key.csv", K)):
        w = csv.DictWriter(open(fn, "w", newline="", encoding="utf-8"), fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print(f"{len(P)} prompts from {len(base)} series -> {pfile}, study2_key.csv")

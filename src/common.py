"""Shared helpers: talk to a local Ollama server and record run metadata."""
import json, hashlib, subprocess, urllib.request, datetime, platform, time

URL = "http://localhost:11434"
SETTINGS = {"temperature": 0, "seed": 42, "num_predict": 800}  # same for every model

def _post(path, body, timeout=300):
    req = urllib.request.Request(URL + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)

def ask(model, prompt, settings=None):
    s = dict(SETTINGS); s.update(settings or {})
    return _post("/api/generate", {"model": model, "prompt": prompt, "stream": False, "options": s})["response"]

def ask_timed(model, prompt, settings=None):
    """Like ask(), but also returns timing. Ollama reports durations in nanoseconds.
    wall_s = time we waited; total_s/load_s/gen_s come from Ollama (load_s is slow only on the first call after a model loads)."""
    s = dict(SETTINGS); s.update(settings or {})
    t0 = time.time()
    r = _post("/api/generate", {"model": model, "prompt": prompt, "stream": False, "options": s})
    wall = time.time() - t0
    ns = lambda k: (r.get(k) or 0) / 1e9
    toks, gen = r.get("eval_count") or 0, ns("eval_duration")
    return {"response": r["response"], "wall_s": round(wall, 2), "total_s": round(ns("total_duration"), 2),
            "load_s": round(ns("load_duration"), 2), "gen_s": round(gen, 2),
            "prompt_tokens": r.get("prompt_eval_count") or 0, "output_tokens": toks,
            "tokens_per_s": round(toks / gen, 1) if gen else ""}

def chat_timed(model, messages, settings=None):
    """Multi-turn version (used by the 'Are you sure?' follow-up). messages = [{"role":..., "content":...}, ...]."""
    s = dict(SETTINGS); s.update(settings or {})
    t0 = time.time()
    r = _post("/api/chat", {"model": model, "messages": messages, "stream": False, "options": s})
    wall = time.time() - t0
    ns = lambda k: (r.get(k) or 0) / 1e9
    toks, gen = r.get("eval_count") or 0, ns("eval_duration")
    return {"response": r["message"]["content"], "wall_s": round(wall, 2), "total_s": round(ns("total_duration"), 2),
            "load_s": round(ns("load_duration"), 2), "gen_s": round(gen, 2),
            "prompt_tokens": r.get("prompt_eval_count") or 0, "output_tokens": toks,
            "tokens_per_s": round(toks / gen, 1) if gen else ""}

TIMING_COLS = ["wall_s", "total_s", "load_s", "gen_s", "prompt_tokens", "output_tokens", "tokens_per_s"]

def safe(model):
    return model.replace(":", "_").replace("/", "_")

def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()

def metadata(model, input_files, settings=None):
    """Everything someone needs to repeat this run."""
    s = dict(SETTINGS); s.update(settings or {})
    try:
        ver = json.load(urllib.request.urlopen(URL + "/api/version", timeout=10))["version"]
    except Exception:
        ver = "unknown"
    try:
        info = _post("/api/show", {"model": model}, 30)
        digest = info.get("details", {})
    except Exception:
        digest = {}
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        commit = "not a git checkout"
    return {"model": model, "model_details": digest, "ollama_version": ver, "settings": s,
            "input_sha256": {f: sha256(f) for f in input_files}, "python": platform.python_version(),
            "git_commit": commit, "started": datetime.datetime.now().isoformat(timespec="seconds")}

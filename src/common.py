"""Shared helpers: talk to a local Ollama server and record run metadata."""
import json, hashlib, subprocess, urllib.request, datetime, platform

URL = "http://localhost:11434"
SETTINGS = {"temperature": 0, "seed": 42, "num_predict": 800}  # same for every model

def _post(path, body, timeout=300):
    req = urllib.request.Request(URL + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)

def ask(model, prompt, settings=None):
    s = dict(SETTINGS); s.update(settings or {})
    return _post("/api/generate", {"model": model, "prompt": prompt, "stream": False, "options": s})["response"]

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

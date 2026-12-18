import os, sys, json, hashlib, subprocess as sp
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parents[2]
os.chdir(root)
ID = os.getenv("EPISODE", "wrong-crown")
E = Path("episodes") / ID
O = Path("out") / ID
P = Path("public/episodes") / ID
V = O / "review"
for d in [E, O, P, V]:
    d.mkdir(exist_ok=True, parents=True)


def save(p, data):
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def read(p):
    return json.loads(p.read_text())


def spec(n):
    return read(E / (n + ".json"))


def run(*a):
    return sp.check_output([str(x) for x in a], text=True).strip()


def digest(*parts):
    h = hashlib.sha256()
    for x in parts:
        h.update(x.read_bytes() if isinstance(x, Path) else str(x).encode())
    return h.hexdigest()


def stamp(frame, fps=30):
    ms = round(frame * 1000 / fps)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}.{ms%1000:03}"


def samples(f, cfg):
    return round(f * cfg["sampleRate"] / cfg["fps"])

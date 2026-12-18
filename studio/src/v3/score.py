from base import *
from scipy.io.wavfile import write, read as wav
from scipy.signal import butter, sosfilt, resample_poly
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import re

c = spec("episode")
sr = c["sampleRate"]
fps = c["fps"]
S = lambda f: samples(f, c)
length = S(c["frames"])
rng = np.random.default_rng(c["seed"])
tracks = {
    key: np.zeros((length, 2), dtype="f")
    for key in ["voice", "music", "foley", "ambience", "effects"]
}


def filt(x, f, mode="lowpass"):
    return sosfilt(butter(2, f, fs=sr, btype=mode, output="sos"), x)


def add(k, f, z, p=0):
    i = S(f)
    a = tracks[k][i : i + len(z)]
    a += z[: len(a), None] * [1 - p, 1 + p]


def env(z, ms):
    return np.sqrt(np.maximum(0, uniform_filter1d(z * z, int(ms * sr / 1000))))


caps = []
measure = []
prev = 0
for i, (start, speed, text, direction) in enumerate(spec("narration")["lines"]):
    rate, x = wav(E / "takes" / f"{i:02}.wav")
    x = x.astype("d") / 32768
    x = resample_poly(x, sr, rate)
    end = start + round(len(x) * fps / sr)
    assert S(start) >= prev and end <= c["frames"], (i, prev, S(start))
    prev = S(start) + len(x)
    x = filt(x, 72, "highpass")
    x *= 0.145 / max(0.01, np.sqrt(np.mean(x * x)))
    bright = filt(x, 5800, "highpass")
    ratio = env(bright, 14) / (env(x, 15) + 0.001)
    x -= bright * np.clip((ratio - 0.36) * 0.85, 0, 0.48)
    x *= np.maximum(1, env(x, 24) / 0.18) ** (-0.42)
    x *= 0.156 / np.sqrt(np.mean(x * x))
    x[:240] *= np.linspace(0, 1, 240)
    x[-480:] *= np.linspace(1, 0, 480)
    add("voice", start, x)
    onset = np.where(abs(x) > 0.012)[0][0] / sr
    caps.append(dict(start=start, end=end, text=text))
    measure.append(
        dict(
            index=i,
            start=start,
            end=end,
            detectedOnsetMs=round(onset * 1000),
            sibilantFraction=float(np.mean(ratio > 0.5)),
            sha256=digest(E / "takes" / f"{i:02}.wav"),
        )
    )
save(O / "voice-timing.json", measure)
save(O / "captions.json", caps)
for ext in ["srt", "vtt"]:

    def fmt(f):
        return stamp(f, fps).replace(".", "," if ext == "srt" else ".")

    out = "WEBVTT\n\n" if ext == "vtt" else ""
    for i, r in enumerate(caps):
        out += f"{i+1}\n{fmt(r['start'])} --> {fmt(r['end'])}\n{r['text']}\n\n"
    (O / ("the-" + ID + "." + ext)).write_text(out)
music = spec("music")
events = music["events"]
motif = music["motif"]


def note(f, n, d, vol, kind="piano", pan=0, k="music"):
    t = np.arange(S(d)) / sr
    u = t / (d / fps)
    p = 2 * np.pi * 440 * 2 ** ((n - 69) / 12) * t
    z = sum(
        a * np.sin(p * b)
        for a, b in [(1, 1), (0.34, 2.001), (0.14, 3.01), (0.06, 4.023)]
    )
    e = (1 - np.exp(-t * 470)) * np.exp(-6 * u)
    if kind == "string":
        e = np.sin(np.pi * u) ** 1.1
        z = sum(np.sin(h * (p + 0.072 * np.sin(30 * t))) / h**1.5 for h in range(1, 8))
    if kind == "metal":
        z = (
            np.sin(p)
            + 0.45 * np.sin(p * 2.614)
            + 0.22 * np.sin(p * 3.57)
            + 0.12 * np.sin(p * 5.82)
        )
    if kind == "bass":
        z = np.sin(p + 17 * (1 - np.exp(-t * 36)))
    if kind == "wood":
        z += 0.62 * np.sin(1.62 * p) + filt(rng.normal(size=len(t)), 6800) * 0.82
    if kind == "reverse":
        z = z[::-1]
        e = e[::-1]
    if kind == "air":
        z = filt(rng.normal(size=len(t)), 1350)
        e = np.sin(np.pi * u) ** 2
    add(k, f, z * vol * e, pan)


for a, b, n in music["beds"]:
    note(a, n, b - a, 0.059, "string", -0.13)
    note(a, n + 7, b - a, 0.024, "string", 0.35)
    note(a, n + 12, b - a, 0.061)
for a in music.get("phrases", [0, 187, 307, 546, 698, 959, 1080, 1160]):
    for j, n in enumerate(motif):
        note(
            a + j * 10,
            n + (12 if a in (0, 546) else 0),
            48,
            0.046,
            "piano",
            0.2 * (j - 1),
        )
for f in music.get("pulse", range(1075, 1215, 10)):
    note(f, 38 + (f % 3) * 7, 14, 0.048, "piano")
for k, times in events.items():
    for j, f in enumerate(times):
        if k == "signature":
            note(f, motif[j], 76, 0.106, "piano")
            note(f, motif[j] + 12, 55, 0.024, "metal")
        if k == "reverse":
            note(f, 62, 39, 0.112, "reverse")
            note(f, 60, 38, 0.19, "air", 0, "effects")
        if k == "slide":
            note(f, 60, 25 if f == 1191 else 14, 0.14, "air", -0.14, "foley")
        if k in ("queen", "king", "rook", "pawn", "tick", "close"):
            n = {
                "queen": 64,
                "king": 46,
                "rook": 40,
                "pawn": 71,
                "tick": 92,
                "close": 79 - 4 * j,
            }[k]
            note(
                f,
                n,
                6 if k != "tick" else 3,
                0.137 if k in ["queen", "rook"] else 0.074,
                "wood",
                -0.17 if k == "close" else 0.08,
                "foley",
            )
            if k != "tick":
                note(f, n - 12, 11, 0.083, "bass", 0, "foley")
        if k in ("shimmer", "light", "queen"):
            note(f, 86 if k == "shimmer" else 81, 46, 0.035, "metal", 0.13, "effects")
        if k == "impact":
            note(f, 31, 39, 0.19, "bass", 0, "effects")
for side in range(2):
    z = filt(rng.normal(size=length), 660)
    tracks["ambience"][:, side] = z * 0.008
duck = 1 - 0.46 * np.clip(env(tracks["voice"][:, 0], 130) / 0.092, 0, 1)
tracks["music"] *= duck[:, None]
for k, a in tracks.items():
    a[-1600:] *= np.linspace(1, 0, 1600)[:, None]
    write(O / (k + ".wav"), sr, a)
x = sum(tracks.values())
pk = maximum_filter1d(np.max(abs(x), axis=1), 2401)
x /= np.maximum(1, uniform_filter1d(pk, 2001) / 0.785)[:, None]


def metrics(p):
    out = sp.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-i",
            p,
            "-vn",
            "-af",
            "ebur128=peak=true:framelog=verbose",
            "-f",
            "null",
            "-",
        ],
        stderr=-1,
        text=True,
        check=True,
    ).stderr.split("Summary:")[-1]
    return {
        k: float(re.search(k + r":\s*([-0-9.]+)", out)[1]) for k in ["I", "Peak", "LRA"]
    }


write(O / "master.wav", sr, x.astype("f"))
m = metrics(O / "master.wav")
x *= 10 ** (min(-15 - m["I"], -1.6 - m["Peak"]) / 20)
write(O / "master.wav", sr, x.astype("f"))
m = metrics(O / "master.wav")
save(
    O / "audio.json",
    dict(
        master=m,
        events=events,
        stems=list(tracks),
        voiceClearance="no overlap",
        monoCorrelation=float(np.corrcoef(x.T)[0, 1]),
    ),
)
print(m)

from base import *
import re, math
from PIL import Image, ImageDraw

m = Path("../gambit-noir/the-" + ID + ".mp4")
cfg = spec("episode")
w, h, fps, n = [cfg[k] for k in ("width", "height", "fps", "frames")]
info = json.loads(
    run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", m)
)
v, a = info["streams"]
assert (
    v["codec_name"],
    v["width"],
    v["height"],
    v["pix_fmt"],
    v["avg_frame_rate"],
    int(v["nb_frames"]),
) == ("h264", w, h, "yuv420p", f"{fps}/1", n)
assert (a["codec_name"], a["channels"], a["sample_rate"]) == ("aac", 2, "48000")
assert abs(float(a["duration"]) - n / fps) < 0.035
data = m.read_bytes()
assert 0 < data.index(b"moov") < data.index(b"mdat")
cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error", "-xerror", "-i", m]
sp.run(cmd + ["-vn", O / "encoded.wav"], check=True)
log = sp.run(
    [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-i",
        O / "encoded.wav",
        "-af",
        "silencedetect=n=-45dB:d=0.25,ebur128=peak=true:framelog=verbose",
        "-f",
        "null",
        "-",
    ],
    stderr=-1,
    text=True,
    check=True,
).stderr
metrics = {
    k: float(re.search(k + r":\s*([-0-9.]+)", log.split("Summary:")[-1])[1])
    for k in ["I", "Peak", "LRA"]
}
metrics["silence"] = [x.split("]")[-1] for x in log.splitlines() if "silence_" in x]
cuts = spec("shots")
starts = [x[0] for x in cuts]
ends = starts[1:] + [n]
hero = [
    f
    for row, b in zip(cuts, ends)
    if row[1] in spec("manifest")["camera"]
    for f in (row[0], (row[0] + b) // 2, b - 1)
]


def near(frames):
    return sorted({f + j for f in frames for j in (-1, 0, 1) if 0 <= f + j < n})


caps = spec("timeline")["captions"]
pilot = ID == "wrong-crown"
events = sum(spec("music")["events"].values(), [])
overview = list(range(0, n, fps)) + [n - 1]
key = (
    [
        300,
        540,
        556,
        573,
        580,
        650,
        704,
        728,
        761,
        820,
        856,
        928,
        972,
        1046,
        1120,
        1166,
        1230,
        1260,
        1299,
        1372,
    ]
    if pilot
    else starts
)
groups = {
    "overview-contact-sheet": overview,
    "hero-shots": hero,
    "chess-verification": key,
    "caption-review": near([t for r in caps for t in [r["start"], r["end"]]]),
    "transition-review": near(starts),
    "sound-review": near(events),
    "mobile-safe-area-review": key,
    "lines": [(r["start"] + r["end"]) // 2 for r in caps],
}
clips = (
    {
        "opening": (0, 180),
        "promotion": (531, 630),
        "stalemate": (630, 888),
        "rewind": (900, 990),
        "rook": (990, 1080),
        "finish": (1165, 1265),
        "mate": (1255, 1320),
        "replay": (1400, 1470),
    }
    if pilot
    else {}
)
for name, (lo, hi) in clips.items():
    groups[name] = [f % n for f in range(lo, hi, max(1, (hi - lo) // 16))]
groups["moves"] = (
    near(
        [
            540,
            544,
            556,
            573,
            911,
            954,
            1021,
            1032,
            1046,
            1142,
            1166,
            1170,
            1191,
            1230,
            1260,
        ]
    )
    if pilot
    else near(starts)
)
if pilot:
    groups["stills"] = [0, n - 1, 300, 573, 763, 855, 1046, 1100, 1299, 1372]
need = set(sum(groups.values(), []))
p = sp.Popen(cmd + ["-an", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=-1)
frames = {}
bad = []
flash = []
delta = []
still = []
errors = []
index = 0
hold = 0
tw, th = (180, 320) if w < h else (320, 180)
for f in range(n):
    buf = p.stdout.read(w * h * 3)
    assert len(buf) == w * h * 3
    if f >= ends[index]:
        index += 1
    z = np.frombuffer(buf, "u1").reshape(h, w, 3)
    if pilot and cuts[index][1] not in spec("manifest")["camera"] + ["compare"]:
        edges = []
        for line in (z[530:1390:9, :, 0].mean(0), z[:, 110:970:9, 0].mean(1)):
            mid = len(line) // 2
            q = np.where(line[mid - 440 : mid + 440] > 138)[0]
            edges.append(abs((q[0] + q[-1] + 1) / 2 - 440) if len(q) else 999)
        errors.append(max(edges))
        if max(edges) > 1:
            bad.append(f)
    small = z[::12, ::12].astype("i2")
    if f:
        change = float(abs(small - last).mean())
        if f not in starts and abs(small.mean() - last.mean()) > 26:
            flash.append(f)
        if f not in starts:
            delta.append([round(change, 3), f])
        if change < 0.06:
            hold += 1
        else:
            if hold >= fps:
                still.append([f - hold, f - 1])
            hold = 0
    last = small
    if f in need:
        im = Image.frombytes("RGB", (w, h), buf)
        if f in [0, n - 1, 300, 573, 763, 855, 1046, 1100, 1299, 1372]:
            im.save(V / f"{f:04}.jpg", quality=94)
        frames[f] = im.reduce(3).resize((tw, th))
assert p.wait() == 0
for name, seq in groups.items():
    if not seq:
        continue
    cols = 5 if len(seq) % 5 == 0 else 6
    if name in clips:
        cols = 6
    sheet = Image.new("RGB", (cols * tw, math.ceil(len(seq) / cols) * (th + 16)))
    draw = ImageDraw.Draw(sheet)
    for j, f in enumerate(seq):
        x = j % cols * tw
        y = j // cols * (th + 16)
        sheet.paste(frames[f], (x, y))
        draw.text((x + 4, y + th), str(f))
        if name == "mobile-safe-area-review" and w < h:
            draw.rectangle((x + 15, y + 27, x + 150, y + 261), outline="lime")
    sheet.save(V / (name + ".jpg"), quality=89)
for name, (lo, hi) in clips.items():
    off = lo / fps
    dur = (hi - lo) / fps
    sp.run(
        [
            "ffmpeg",
            "-nostdin",
            "-loglevel",
            "error",
            "-y",
            "-stream_loop",
            "1",
            "-ss",
            str(off),
            "-i",
            m,
            "-t",
            str(dur),
            "-vf",
            "scale=270:480",
            "-preset",
            "ultrafast",
            V / (name + ".mp4"),
        ],
        check=True,
    )
timing = read(O / "voice-timing.json")
report = dict(
    bytes=len(data),
    sha256=digest(m),
    streams=info,
    encodedAudio=metrics,
    review=groups,
    boardFrames=len(errors),
    centerErrorMax=max(errors, default=None),
    offCenter=bad,
    flashes=flash,
    holds=still,
    largestChanges=sorted(delta, reverse=True)[:8],
    maxCaptionWidth=max(r["width"] for r in caps),
    onsetMs=max(t["detectedOnsetMs"] for t in timing),
    tailFrames=n - caps[-1]["end"],
)
save(O / "quality-report.json", report)
print({k: v for k, v in report.items() if k not in ["streams", "review"]})
assert (
    not bad
    and cfg["qc"]["lufs"][0] <= metrics["I"] <= cfg["qc"]["lufs"][1]
    and metrics["Peak"] <= cfg["qc"]["peak"]
)
if pilot:
    sp.run([sys.executable, "src/v3/layout.py"], check=True)

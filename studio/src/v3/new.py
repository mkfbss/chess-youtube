from base import *
import re

name = sys.argv[1]
assert re.fullmatch("[a-z0-9-]+", name)
defs = read(Path("src/v3/starters.json"))
series, template, title, state = defs["series"][
    sys.argv[2] if len(sys.argv) > 2 else "motive"
]
beats = defs["beats"][template]
wide = "feature" in sys.argv
dest = Path("episodes") / name
dest.mkdir()


def copy(k):
    return read(Path("episodes/wrong-crown") / (k + ".json"))


def store(k, data):
    save(dest / (k + ".json"), data)


episode = copy("episode")
step = 150
episode.update(
    id=name,
    series=series,
    template=template,
    title=title,
    frames=step * len(beats),
    chapters=[[i * step, t] for i, t in enumerate(beats)],
)
if wide:
    episode.update(format="feature", width=1920, height=1080)
store("episode", episode)
for k in ["sources", "chess"]:
    store(k, copy(k))
manifest = copy("manifest")
manifest.update(camera=[], poster=[])
store("manifest", manifest)
v = copy("narration")
v["lines"] = [
    [2, 1, "White to move.", "Invite"],
    [89, 0.98, "What would you play?", "Wait"],
    [step * (len(beats) - 1), 1, "Always count the exits.", "Reflect"],
]
store("narration", v)
store(
    "shots",
    [
        [
            i * step,
            "study",
            "start" if i < 2 else state if i < len(beats) - 2 else "rook:3",
            t,
            {"heading": title if not i else t, "mark": ["c7"] if i < 2 else ["a6"]},
        ]
        for i, t in enumerate(beats)
    ],
)
store(
    "music",
    dict(
        motif=[50, 57, 63],
        events={
            "tick": [120],
            "signature": [step * (len(beats) - 1) + x for x in (0, 10, 20)],
        },
        closures=[],
        beds=[[0, 90, 38]],
        phrases=[0],
        pulse=[],
    ),
)
print(
    "Constructed layout sample. Replace beats, sources, moves and script before publishing.",
    dest,
)

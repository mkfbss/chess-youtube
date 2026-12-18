from base import *
from PIL import ImageFont
from shutil import copyfile

theme = read(Path("src/v3/theme.json"))
cap = theme["caption"]
c = spec("episode")
if c["format"] == "feature":
    theme["board"].update(center=[960, 540], size=832)
    theme["safe"] = [45, 45, 45, 45]
    cap.update(top=420, width=434, line=60, size=52)
rows = read(O / "captions.json")
for r in rows:
    text = r["text"]
    words = text.split()
    for size in range(cap["size"], 51, -1):
        font = ImageFont.truetype("public/shared/lato.ttf", size)
        options = [[text]] + [
            [" ".join(words[:i]), " ".join(words[i:])] for i in range(2, len(words) - 1)
        ]
        lines = min(
            options,
            key=lambda a: (
                max(map(font.getlength, a)) > cap["width"] - 16,
                len(a),
                max(map(font.getlength, a)),
            ),
        )
        w = max(map(font.getlength, lines))
        if w <= cap["width"] - 16:
            break
    assert (
        w <= cap["width"] - 10
        and cap["top"] + len(lines) * cap["line"] <= c["height"] - theme["safe"][3]
    )
    r.update(lines=lines, width=w, size=size)
shots = spec("shots")
music = spec("music")
for icon in spec("manifest")["icons"]:
    assert (Path("public") / (icon + ".png")).exists() or (
        Path("public/shared") / (icon + ".png")
    ).exists()
obj = dict(
    episode=c,
    shots=shots,
    music=music,
    states=read(O / "positions.json"),
    captions=rows,
    assets=spec("manifest"),
    theme=theme,
)
save(E / "timeline.json", obj)
copyfile(O / "master.wav", P / "master.wav")

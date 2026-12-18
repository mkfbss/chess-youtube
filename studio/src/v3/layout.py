from base import *
from PIL import Image, ImageDraw

t = spec("timeline")
theme = t["theme"]
cx, cy = theme["board"]["center"]
size = theme["board"]["size"]
assert [cx - size // 2, cy - size // 2, cx + size // 2, cy + size // 2] == [
    108,
    528,
    972,
    1392,
]
assert all(
    540 - x["width"] / 2 >= 90 and 540 + x["width"] / 2 <= 900 and len(x["lines"]) <= 2
    for x in t["captions"]
)
assert all(a["end"] <= b["start"] for a, b in zip(t["captions"], t["captions"][1:]))
modes = {
    "full": [108, 528, 864, 8],
    "detail": [108, 528, 864, 4],
    "paired": [[124, 766, 384, 3], [572, 766, 384, 3]],
}
assert all(
    x + w / 2 == 540 and y + w / 2 == 960
    for x, y, w, n in (modes["full"], modes["detail"])
)
assert sum(x + w / 2 for x, y, w, n in modes["paired"]) == 1080
save(
    O / "layout.json",
    dict(
        modes=modes,
        detailScenes=["escape", "lights"],
        pairedScenes=["compare"],
        estimatedControls=[900, 680, 1080, 1570],
        captions="passed",
    ),
)
im = Image.open(V / "lines.jpg")
d = ImageDraw.Draw(im, "RGBA")
for i in range(len(t["captions"])):
    x = i % 6 * 180
    y = i // 6 * 336
    for b in range(5):
        top = y + 115 + 30 * b
        d.ellipse((x + 154, top, x + 174, top + 20), fill="#333333ab", outline="white")
    d.rectangle((x, y + 263, x + 180, y + 320), fill="#121212bc")
    d.text((x + 12, y + 280), "@GambitNoir", fill="white")
im.save(V / "controls.jpg", quality=94)

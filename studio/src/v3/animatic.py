from base import *
from PIL import Image, ImageDraw, ImageFont

shots = spec("shots")
positions = read(O / "positions.json")
cfg = spec("episode")
w, h = 180, 320


def card(f):
    start, scene, key, desc = [s for s in shots if s[0] <= f][-1]
    im = Image.new("RGB", (w, h), "#17191f")
    d = ImageDraw.Draw(im)

    def txt(y, s, n=16):
        d.text(
            (90, y),
            s,
            font=ImageFont.truetype("public/shared/lato.ttf", n),
            anchor="mm",
            fill="#efdbb1",
        )

    txt(28, scene)
    if scene in spec("manifest")["camera"]:
        txt(158, desc.split(" • ")[0][:25], 11)
        txt(186, desc.split(" • ")[-1][:27], 10)
        d.ellipse((68, 83, 112, 127), outline="gold")
        d.line((60, 69, 120, 69), fill="ivory", width=4)
    else:
        for i in range(64):
            x = i % 8
            y = i // 8
            q = chr(97 + x) + str(8 - y)
            a = 18 + x * 18
            b = 88 + y * 18
            d.rectangle(
                (a, b, a + 17, b + 17), ["#8a5841", "#eee0bf"][(x + y) % 2 == 0]
            )
            if q in positions[key]["pieces"]:
                d.text(
                    (a + 4, b),
                    positions[key]["pieces"][q],
                    font=ImageFont.truetype("public/shared/lato.ttf", 13),
                    fill="#0c0910",
                )
    txt(280, stamp(f), 11)
    return im


sheet = Image.new("RGB", (w * 6, h * 4))
proc = sp.Popen(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-s",
        "180x320",
        "-pix_fmt",
        "rgb24",
        "-r",
        "10",
        "-i",
        "-",
        "-pix_fmt",
        "yuv420p",
        str(V / "animatic.mp4"),
    ],
    stdin=-1,
)
for i, s in enumerate(shots):
    sheet.paste(card(s[0]), (i % 6 * w, i // 6 * h))
for f in range(0, cfg["frames"], 3):
    proc.stdin.write(card(f).tobytes())
proc.stdin.close()
assert proc.wait() == 0
sheet.thumbnail((720, 900))
sheet.save(V / "plan.jpg")

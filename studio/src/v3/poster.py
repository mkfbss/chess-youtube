import stage
from base import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter

r = stage.Stage(760)


def cut(k, z, d):
    eye = np.array((0, -4.55, z + 0.85))
    stage.scene = lambda i: (
        [(k, (0, 0, 0))],
        eye,
        (0, 0, z),
        60,
        d,
        np.array((0, 0, z)),
    )
    im = r.image(0)
    mask = (
        Image.frombytes("RGBA", r.target.size, r.target.read(components=4))
        .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        .getchannel(3)
        .point(lambda a: 255 if a < 248 else 0)
    )
    im.putalpha(mask)
    return im.crop(mask.getbbox())


queen = cut("Q", 0.88, 1)
rook = cut("R", 0.64, 0)
for w, h in [(1280, 720), (1080, 1920)]:
    v = w < h
    floor = 1390 if v else 626
    y, x = np.mgrid[:h, :w]
    bg = np.zeros((h, w, 3)) + [9, 8, 14]
    for px, py, color in [
        (0.77, floor - 350, [138, 6, 13]),
        (0.22, floor - 170, [87, 52, 14]),
    ]:
        bg += np.exp(-((x - w * px) ** 2 + (y - py) ** 2) / 115000)[:, :, None] * color
    im = Image.fromarray(bg.astype("uint8"))
    g = ImageDraw.Draw(im, "RGBA")
    for j in range(9):

        def pt(a, b):
            return (
                w / 2 + (a - 4.3) * (125 + b * 38),
                floor - 100 + 26 * b + 9 * b * b,
            )

        for i in range(-3, 11):
            g.polygon(
                [pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1)],
                (208, 143, 69, 78) if (i + j) % 2 else (39, 20, 12, 140),
            )
    for obj, xx, height in [
        (rook, 245 if v else 293, 453 if v else 290),
        (queen, 789 if v else 986, 898 if v else 590),
    ]:
        width = round(obj.width * height / obj.height)
        g.ellipse(
            (xx - width * 0.62, floor - 38, xx + width * 0.62, floor + 18),
            fill=(0, 0, 0, 178),
        )
        im.paste(
            a := obj.resize((width, height), Image.Resampling.LANCZOS),
            (xx - width // 2, floor - height),
            a,
        )
    path = "../gambit-noir/the-wrong-crown-"
    if not v:
        im.save(path + "clean.png")

    def title(x, y, size, txt, col):
        font = ImageFont.truetype("public/shared/barlowcondensed.ttf", size)
        g.text(
            (x, y),
            txt,
            anchor="mm",
            font=font,
            fill=col,
            stroke_width=3,
            stroke_fill="#09080c",
        )

    title(540 if v else 328, 274 if v else 108, 178 if v else 189, "WRONG", "#fff4dc")
    title(540 if v else 329, 440 if v else 254, 182 if v else 161, "PIECE", "#f14b47")
    im.save(path + ("cover" if v else "thumbnail") + ".png")

from base import *
import zipfile

dest = Path("../gambit-noir")
dest.mkdir(exist_ok=True)


def pack(name, files):
    path = dest / ("the-" + ID + "-" + name + ".zip")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=5) as z:
        for file in sorted(set(files)):
            if file.is_file():
                z.write(file, Path("studio") / file)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
    print(path, path.stat().st_size, flush=True)


for name, keys in [
    ("mix", ["master", "voice", "music"]),
    ("sound", ["effects", "foley", "ambience"]),
]:
    pack(name, [O / (k + ".wav") for k in keys])
if "audio" in sys.argv:
    sys.exit()
assert read(O / "quality-report.json")["sha256"] == digest(
    dest / ("the-" + ID + ".mp4")
)
files = list(
    map(
        Path,
        [
            "package.json",
            "package-lock.json",
            "requirements.txt",
            "requirements-v3.txt",
            "set.py",
            "install-voice.sh",
            "KOKORO-LICENSE.txt",
            "V3.md",
            ".gitignore",
        ],
    )
)
for folder, pat in [
    (Path("src/v3"), "*"),
    (Path("public/shared"), "*"),
    (Path("public"), "*.png"),
    (E, "*.json"),
    (E / "takes", "*.wav"),
    (O, "*.json"),
    (O, "*.md"),
    (O / "auditions", "*.wav"),
    (V, "*"),
]:
    files += list(folder.glob(pat))
files.append(Path("episodes/wrong-crown/timeline.json"))
pack("studio", files)

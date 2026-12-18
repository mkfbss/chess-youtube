from base import *

items = []


def add(
    asset,
    publisher,
    url,
    version,
    licence,
    commercial="production use",
    notice="Keep upstream notices with software",
    modify="subject to licence",
    share="dependency excluded",
    voice="none",
    date="2026-12-18",
    mark="none observed",
):
    items.append(
        dict(
            asset=asset,
            publisher=publisher,
            url=url,
            version=version,
            downloadDateGuestUTC=date,
            licence=licence,
            commercial=commercial,
            attribution=notice,
            modify=modify,
            redistribute=share,
            voice=voice,
            watermark=mark,
        )
    )


for k, f in [
    ("cinzel", "Cinzel%5Bwght%5D.ttf"),
    ("lato", "Lato-Bold.ttf"),
    ("barlowcondensed", "BarlowCondensed-Bold.ttf"),
]:
    p = Path("public/shared")
    add(
        k,
        (p / (k + "-LICENSE.txt")).read_text().splitlines()[0],
        "https://raw.githubusercontent.com/google/fonts/main/ofl/" + k + "/" + f,
        digest(p / (k + ".ttf")),
        "SIL OFL 1.1",
        "yes",
        "OFL and copyright included",
        "yes, observe reserved names",
        "bundled under OFL",
    )
url = "https://github.com/k2-fsa/sherpa-onnx/releases/download/"
add(
    "model.onnx, tokens and voices.bin",
    "hexgrad / k2-fsa",
    url + "tts-models/kokoro-en-v0_19.tar.bz2",
    "en 0.19",
    "Apache-2.0 in archive",
    "Model allows commercial use. Separate output/personality review pending",
    "LICENSE included",
    "Apache conditions",
    "weights excluded",
    "Bundled speaker 4, auditions 3/4/9. No reference recording. Separate voice consent and output warranty unverified.",
    date="prior installation, original date unknown",
    mark="no removal or test for hidden marks",
)
add(
    "transcription",
    "OpenAI / k2-fsa",
    url + "asr-models/sherpa-onnx-whisper-tiny.en.tar.bz2",
    "tiny.en int8",
    "Whisper MIT",
    "offline checks only",
)
add(
    "Syzygy",
    "python-chess fixtures",
    spec("sources")["syzygy"],
    "KPvK WDL/DTZ, KQ KR KN KB v K WDL",
    "fixture rights not independently confirmed",
    "local validation only",
)
add(
    "Remotion",
    "Remotion",
    "https://www.remotion.dev/license",
    "4.0.550",
    "installed two-tier licence",
    "individuals, nonprofits and for-profit teams up to three employees free. Larger commercial entities require company licence",
    date="prior installation",
)
for name, author, version, lic, url in [
    (
        "Stockfish",
        "Stockfish team",
        "19.0.2",
        "GPL-3.0",
        "https://github.com/nmrugg/stockfish.js",
    ),
    (
        "chess.js",
        "jhlywa",
        "1.4.0",
        "BSD-2-Clause",
        "https://github.com/jhlywa/chess.js",
    ),
    (
        "python-chess",
        "Niklas Fiekas",
        "2.0.0",
        "GPL-3.0+",
        "https://github.com/niklasf/python-chess",
    ),
    ("Blender", "Blender Foundation", "4.3.2", "GPL", "https://blender.org"),
    ("FFmpeg", "FFmpeg", "7.1.5", "GPL build with libx264", "https://ffmpeg.org"),
    (
        "sherpa-onnx",
        "k2-fsa",
        "1.12.26 / 2.0.4",
        "Apache-2.0",
        "https://github.com/k2-fsa/sherpa-onnx",
    ),
]:
    add(name, author, url, version, lic, date="environment, see preflight")
add(
    "logo and legacy icons",
    "Gambit Noir repository",
    "https://github.com/mkfbss/chess-youtube/tree/346be5b/studio/public",
    "346be5b",
    "existing project assets",
    "owner confirmation required",
    "preserve project notices",
    "project use",
    "included for owner",
    date="existing",
)
add(
    "Meshes, stage, poster, custom icons, score and effects",
    "Gambit Noir",
    "local procedural source",
    "v3",
    "project deliverables",
    "original production",
    "no external credit identified",
    "editable",
    "included",
    date="created locally",
)
save(O / "asset-licences.json", items)

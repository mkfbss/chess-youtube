from pathlib import Path
import subprocess as sp, json, re

out = Path("out/wrong-crown/review")
for name in ["betrayal", "betrayal-v2"]:
    p = "../gambit-noir/" + name + ".mp4"
    m = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-of",
                "json",
                "-show_streams",
                "-show_format",
                p,
            ]
        )
    )
    timings = [0, 8.3, 10.4, 31.2, 37.5, 43.1, 48, 51.4]
    frames = sorted(
        set(max(0, round(t * 24) - 6) + j * 3 for t in timings for j in range(6))
    )
    exp = "+".join("eq(n\\,%d)" % f for f in frames)
    aud = sp.run(
        [
            "ffmpeg",
            "-nostats",
            "-hide_banner",
            "-y",
            "-i",
            p,
            "-filter_complex",
            f"[0:v]split[a][b];[a]select=not(mod(n\\,48)),scale=108:192,tile=9x3[o];[b]select={exp},scale=90:160,tile=6x8[d]",
            "-map",
            "[o]",
            "-frames:v",
            "1",
            str(out / (name + ".jpg")),
            "-map",
            "[d]",
            "-frames:v",
            "1",
            str(out / (name + "-strip.jpg")),
            "-map",
            "0:a",
            "-af",
            "silencedetect=n=-45dB:d=0.25,ebur128=peak=true:framelog=verbose",
            "-f",
            "null",
            "-",
        ],
        stderr=sp.PIPE,
        text=True,
        check=True,
    ).stderr
    m.update(
        motionFrames=frames,
        loudness=aud.split("Summary:")[-1],
        silence=[x for x in aud.splitlines() if "silence_" in x],
    )
    (out / (name + ".json")).write_text(json.dumps(m, indent=2))
    print(name, m["loudness"], m["silence"])

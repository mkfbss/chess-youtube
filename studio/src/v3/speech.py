from base import *
from scipy.io.wavfile import write, read as wav
from scipy.signal import resample_poly

v = spec("narration")
cfg = spec("episode")
takes = E / "takes"
takes.mkdir(exist_ok=True)
aud = O / "auditions"
aud.mkdir(exist_ok=True)


class Recorded:
    def __call__(self, i, text, speed, sid):
        rate, a = wav(Path(os.environ["RECORDINGS"]) / f"{i:02}.wav")
        if a.dtype.kind == "i":
            a = a.astype(float) / (np.iinfo(a.dtype).max + 1)
        if a.ndim > 1:
            a = a.mean(1)
        return resample_poly(a, 24000, rate)


class Kokoro:
    def __init__(self):
        import sherpa_onnx as so

        d = os.environ.get("KOKORO", "../../studio/kokoro-en-v0_19") + "/"
        m = so.OfflineTtsKokoroModelConfig(
            model=d + "model.onnx",
            tokens=d + "tokens.txt",
            voices=d + "voices.bin",
            data_dir=d + "espeak-ng-data",
        )
        self.t = so.OfflineTts(
            so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=m, num_threads=3))
        )
        self.id = digest(
            Path(d + "voices.bin"),
            Path(d + "model.onnx"),
            Path(d + "tokens.txt"),
            so.__version__,
        )

    def __call__(self, i, text, speed, sid):
        cache = O / (digest(self.id, Path(__file__), text, speed, sid) + ".npy")
        if not cache.exists():
            a = np.array(self.t.generate(text, sid=sid, speed=speed).samples, dtype="f")
            np.save(cache, a)
        return np.load(cache)


class Qwen:
    def __init__(self):
        from qwen_tts import Qwen3TTSModel

        self.m = Qwen3TTSModel.from_pretrained(
            os.environ["QWEN_LOCAL"], device_map="auto"
        )

    def __call__(self, i, text, speed, sid):
        design = v["provider"] == "design"
        kw = {} if design else {"speaker": v.get("name", "Ryan")}
        gen = self.m.generate_voice_design if design else self.m.generate_custom_voice
        a, rate = gen(
            text=text,
            language="English",
            instruct=v["performance"] + " " + v["lines"][i][3],
            **kw,
        )
        return resample_poly(a[0], 24000, rate)


provider = {"kokoro": Kokoro, "human": Recorded, "custom": Qwen, "design": Qwen}[
    v["provider"]
]()


def get(i, text, speed, sid):
    import re

    table = v["dictionary"]
    text = (
        re.sub(
            "|".join(map(re.escape, sorted(table, key=len, reverse=True))),
            lambda m: table[m[0]],
            text,
        )
        if table
        else text
    )
    a = provider(i, text.replace("’", "'"), speed, sid)
    idx = np.flatnonzero(abs(a) > 0.004)
    return a[max(0, idx[0] - 500) : idx[-1] + 1600]


def put(p, a):
    write(p, 24000, (np.clip(a, -1, 1) * 32760).astype("int16"))


if "audition" in sys.argv:
    for label, sid, speed in [("A", 3, 0.91), ("B", 4, 1.04), ("C", 9, 0.96)]:
        chunks = []
        for i, text in enumerate(
            [
                "Go on. Take the queen.",
                "You just threw away a win.",
                "And he's not in check.",
                "Stalemate.",
                "So give him one way out.",
                "The queen took away one square too many.",
            ]
        ):
            chunks.extend(
                [
                    get(i, text, speed + (0.03 if i in [1, 4] else -0.02), sid),
                    np.zeros(12000),
                ]
            )
        put(aud / (label + ".wav"), np.concatenate(chunks))
        print(label, flush=True)
if "production" in sys.argv:
    for i, (frame, speed, line, direction) in enumerate(v["lines"]):
        a = get(i, line, speed, v["speaker"])
        put(takes / f"{i:02}.wav", a)
        print(i, frame, frame + round(len(a) / 800), line, flush=True)

from base import *
import sherpa_onnx as so
from scipy.io.wavfile import read as wave
from scipy.signal import resample_poly

d = Path(os.getenv("WHISPER", "../../studio/sherpa-onnx-whisper-tiny.en"))
m = so.OfflineRecognizer.from_whisper(
    encoder=str(d / "tiny.en-encoder.int8.onnx"),
    decoder=str(d / "tiny.en-decoder.int8.onnx"),
    tokens=str(d / "tiny.en-tokens.txt"),
    language="en",
    num_threads=2,
)
rows = []
for path in [
    O / "voice.wav",
    O / "encoded.wav",
    *sorted((O / "auditions").glob("*.wav")),
]:
    if not path.exists():
        continue
    sr, x = wave(path)
    if x.dtype.kind == "i":
        x = x.astype(float) / 32768
    if x.ndim > 1:
        x = x.mean(axis=1)
    x = resample_poly(x, 16000, sr).astype("f")
    for lo, hi in [(0, 18), (18, 30), (30, 48)] if len(x) > 16000 * 25 else [(0, 25)]:
        stream = m.create_stream()
        stream.accept_waveform(16000, x[lo * 16000 : hi * 16000])
        m.decode_stream(stream)
        rows.append([path.name, lo, stream.result.text])
        print(rows[-1], flush=True)
save(O / "transcript.json", rows)

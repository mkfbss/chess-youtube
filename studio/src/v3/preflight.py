from base import *
import shutil, platform, importlib.metadata as md, moderngl

ctx = moderngl.create_standalone_context(backend="egl")
result = dict(
    os=platform.platform(),
    cpu=os.cpu_count(),
    quota=(
        Path("/sys/fs/cgroup/cpu.max").read_text().strip()
        if Path("/sys/fs/cgroup/cpu.max").exists()
        else None
    ),
    ramGB=(
        int(Path("/sys/fs/cgroup/memory.max").read_text()) / 2**30
        if Path("/sys/fs/cgroup/memory.max").exists()
        and Path("/sys/fs/cgroup/memory.max").read_text().strip().isdigit()
        else "unlimited"
    ),
    diskGB=round(shutil.disk_usage(".").free / 2**30, 2),
    cuda=shutil.which("nvidia-smi"),
    renderer=ctx.info["GL_RENDERER"],
    browser=shutil.which("chromium"),
    python=platform.python_version(),
)
for cmd in ["node", "blender", "ffmpeg", "ffprobe"]:
    result[cmd] = run(
        cmd, "--version" if cmd in ["node", "blender"] else "-version"
    ).splitlines()[0]
for dep in ["chess.js", "remotion", "stockfish", "react", "@remotion/cli"]:
    result[dep] = read(Path("node_modules") / dep / "package.json")["version"]
result["packages"] = {
    k: md.version(k)
    for k in [
        "Pillow",
        "numpy",
        "scipy",
        "moderngl",
        "glcontext",
        "jsonschema",
        "chess",
    ]
}
result["kokoro"] = Path(
    os.getenv("KOKORO", "../../studio/kokoro-en-v0_19"), "voices.bin"
).exists()
result["network"] = (
    "Offline render. GitHub and PyPI verified during initial build. Model hubs outside configured allowlist."
)
for f in spec("manifest")["fonts"]:
    assert Path("public/shared", f + ".ttf").stat().st_size > 10000
assert result["diskGB"] >= 3 and result["browser"]
print(result)
save(O / "preflight.json", result)

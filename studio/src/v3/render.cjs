const { bundle } = require("@remotion/bundler");
const {
  selectComposition,
  renderFrames,
  renderMedia,
} = require("@remotion/renderer");
const fs = require("fs"),
  path = require("path");
const id = process.env.EPISODE || "wrong-crown";
const out = "out/" + id,
  inputProps = {
    data: JSON.parse(fs.readFileSync("episodes/" + id + "/timeline.json")),
  };
async function main() {
  const serveUrl = await bundle({
    entryPoint: path.resolve("src/v3/index.jsx"),
  });
  const options = {
    browserExecutable: process.env.CHROME || "/usr/lib/chromium/chromium",
    serveUrl,
    inputProps,
  };
  const composition = await selectComposition({ ...options, id: "WrongCrown" });
  const settings = { ...options, composition, concurrency: 3, muted: true };
  if (process.argv.includes("preview")) {
    fs.mkdirSync(out + "/preview", { recursive: true });
    await renderFrames({
      ...settings,
      scale: 0.25,
      outputDir: out + "/preview",
      everyNthFrame: 15,
      imageFormat: "jpeg",
      onFrameUpdate: () => {},
    });
  } else {
    await renderMedia({
      ...settings,
      codec: "h264",
      crf: 16,
      pixelFormat: "yuv420p",
      x264Preset: "veryfast",
      colorSpace: "bt709",
      imageFormat: "png",
      outputLocation: out + "/picture.mp4",
      onProgress: ({ renderedFrames: f }) => {
        if (f % 100 === 0) console.log(f);
      },
    });
  }
}
main().catch((e) => {
  console.error(e);
  process.exit(1);
});

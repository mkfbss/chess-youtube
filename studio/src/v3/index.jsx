import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  Composition,
  registerRoot,
  useCurrentFrame,
  staticFile,
  delayRender,
  continueRender,
  cancelRender,
} from "remotion";
import { Board, Piece, rect, row, range, smooth, clamp } from "./Board";
import pilot from "../../episodes/wrong-crown/timeline.json";
const load = {};
function Fonts({ data }) {
  const [id] = useState(() => delayRender("Loading local type"));
  useEffect(() => {
    Promise.all(
      data.assets.fonts.map(
        (n) =>
          (load[n] ??= new FontFace(
            n,
            "url(" + staticFile("shared/" + n + ".ttf") + ")",
          )
            .load()
            .then((face) => document.fonts.add(face))),
      ),
    )
      .then(() => continueRender(id))
      .catch(cancelRender);
  }, []);
  return null;
}
function Episode({ data, safe = false, preview = false }) {
  const f = useCurrentFrame(),
    { episode: e, theme: T, assets, shots, captions, states } = data;
  const [start, scene, state, desc, options = {}] = shots
    .filter((a) => a[0] <= f)
    .at(-1);
  const shot = assets.camera.includes(scene),
    line = captions.find((r) => f >= r.start && f < r.end);
  const art = "episodes/" + e.id + "/",
    short = e.format === "short";
  const type = (txt, y, size, font = "lato", color = T.ivory, style = {}) => (
    <div
      style={{
        ...row(y, size * 1.22),
        fontFamily: font,
        fontSize: size,
        color,
        textShadow: T.shadow,
        ...style,
      }}
    >
      {txt}
    </div>
  );
  const label = (txt, y = 202, col = T.gold) =>
    type(txt, y, 32, "lato", col, { letterSpacing: 4 });
  const choice = scene === "choice" || scene === "count",
    compare = scene === "compare";
  const side =
    scene === "rewind"
      ? f < 954
        ? "BLACK"
        : "WHITE"
      : scene === "promoteQ" ||
          scene === "promoteR" ||
          scene === "step" ||
          scene === "finish"
        ? null
        : states[state].turn === "w"
          ? "WHITE"
          : "BLACK";
  const header =
    {
      choice: "Which piece?",
      count: "Which piece?",
      lights: f < 726 ? "Can he move?" : "The diagonal",
      draw: f < 835 ? "No check" : "STALEMATE",
      rewind: "One way out",
      escape: "Only a6",
      step: "Ka6",
      mate: "Ra8#",
      finish: "",
      promoteQ: "c8=Q",
      promoteR: "c8=R",
    }[scene] ?? options.heading;
  if (scene === "study")
    return (
      <AbsoluteFill
        style={{ background: T.obsidian, color: T.ivory, fontFamily: "lato" }}
      >
        <Fonts data={data} />
        <Audio src={staticFile(art + "master.wav")} />
        <Board {...{ data, scene, state, f, options }} />
        <div
          style={{
            ...row(short ? 240 : 305, 240, short ? "100%" : 480),
            left: short ? 0 : 36,
            flexDirection: "column",
            gap: 30,
          }}
        >
          <div style={{ fontFamily: "barlowcondensed", fontSize: 68 }}>
            {header}
          </div>
          <div style={{ fontSize: 34, color: T.gold }}>
            {states[state].san} ·{" "}
            {states[state].result === "live"
              ? side + " TO MOVE"
              : states[state].result}
          </div>
          <div style={{ fontSize: 24 }}>{options.citation || e.context}</div>
        </div>
        {line && (
          <div
            style={{
              ...row(T.caption.top, 150, T.caption.width),
              left: short ? (1080 - T.caption.width) / 2 : 1440,
              fontSize: line.size,
              whiteSpace: "pre",
            }}
          >
            {line.lines.join("\n")}
          </div>
        )}
      </AbsoluteFill>
    );
  const safeBox = T.safe;
  const src = staticFile(art + "plates/" + String(f).padStart(4, "0") + ".jpg");
  const cap = T.caption;
  return (
    <AbsoluteFill
      style={{ background: T.obsidian, fontFamily: "lato", color: T.ivory }}
    >
      <Fonts data={data} />
      <Audio src={staticFile(art + "master.wav")} />
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at 56% 45%,#3c2923,#171419 45%,#08090D 82%)",
        }}
      />
      {shot && (
        <>
          <Img src={src} style={rect(0, 0, e.width, e.height)} />
          <AbsoluteFill
            style={{
              background:
                "linear-gradient(transparent 58%,#08090db5 76%,#08090d77 92%)",
            }}
          />
        </>
      )}
      {!shot && !compare && (
        <>
          <Board {...{ data, scene, state, f }} />
          {side && label(side + " TO MOVE", 207)}
          {header &&
            type(
              header,
              283,
              scene === "draw" && f >= 835 ? 112 : 102,
              "barlowcondensed",
              scene === "draw" && f >= 835 ? "#ff6266" : T.ivory,
            )}
          {choice && (
            <>
              <div style={{ ...row(416, 92), gap: 42 }}>
                {["Q", "R", "B", "N"].map((p) => (
                  <div
                    key={p}
                    style={{
                      position: "relative",
                      width: 87,
                      height: 87,
                      background: "#48362d",
                      borderRadius: 14,
                      outline: "2px solid #b69f80",
                    }}
                  >
                    <Piece x={43} y={42} size={86} p={p} />
                  </div>
                ))}
              </div>
              {scene === "count" && (
                <>
                  <div
                    style={{
                      ...rect(248, 1525, 584, 6),
                      background: T.charcoal,
                    }}
                  >
                    <div
                      style={{
                        background: T.gold,
                        height: 6,
                        width:
                          (1 -
                            (f - start) /
                              (shots.find((s) => s[0] > f)[0] - start)) *
                            100 +
                          "%",
                      }}
                    />
                  </div>
                  {type(
                    String(Math.ceil((540 - f) / 30)),
                    1418,
                    75,
                    "cinzel",
                    T.gold,
                  )}
                </>
              )}
            </>
          )}
          {scene === "lights" &&
            f >= 699 &&
            f < 729 &&
            label("KING COVERS b6 + b7", 432)}
          {scene === "lights" &&
            f >= 733 &&
            label("c8   /   b7   /   a6", 432, "#ffada8")}
          {scene === "draw" &&
            f >= 835 &&
            label("0 LEGAL MOVES   •   NO CHECK", 424, T.silver)}
          {scene === "escape" && label("NO DIAGONAL", 428)}
          {scene === "mate" && label("CHECK   •   NO ESCAPE", 425)}
        </>
      )}
      {compare && (
        <>
          {label("UNDERPROMOTION", 342)}
          {type("One square.", 436, 103, "cinzel")}
          {["queen:1", "rook:1"].map((st, i) => (
            <React.Fragment key={st}>
              <Board
                data={data}
                scene="compare"
                f={f}
                state={st}
                comparison={i + 1}
              />
              <div
                style={{
                  ...row(660, 72, 384),
                  left: 124 + i * 448,
                  fontSize: 48,
                  fontFamily: "barlowcondensed",
                }}
              >
                {["QUEEN", "ROOK"][i]}
              </div>
              <div
                style={{
                  ...row(1185, 82, 384),
                  left: 124 + i * 448,
                  fontSize: 42,
                  fontFamily: "lato",
                  color: i ? T.gold : "#ff9d96",
                }}
              >
                {["Draw", "Mate next"][i]}
              </div>
            </React.Fragment>
          ))}
        </>
      )}
      {f >= 300 && f < 1410 && !shot && (
        <Img
          src={staticFile("logo.png")}
          style={{ ...rect(...T.logo, T.logo[2]), borderRadius: "50%" }}
        />
      )}
      {line && (
        <div
          style={{
            ...row(short ? cap.top : e.height - 165, 2 * cap.line),
            fontSize: line.size,
            textShadow: "0 3px 10px #000,0 1px 5px #000",
            lineHeight: cap.line + "px",
            whiteSpace: "pre",
            color: line.text === "A draw." ? T.gold : T.ivory,
          }}
        >
          <span data-caption="true">{line.lines.join("\n")}</span>
        </div>
      )}
      {safe && (
        <div
          style={{
            position: "absolute",
            left: safeBox[0],
            right: safeBox[2],
            top: safeBox[1],
            bottom: safeBox[3],
            outline: "3px solid lime",
          }}
        />
      )}
    </AbsoluteFill>
  );
}
const Root = () => (
  <Composition
    id="WrongCrown"
    component={Episode}
    defaultProps={{ data: pilot }}
    width={pilot.episode.width}
    height={pilot.episode.height}
    fps={pilot.episode.fps}
    durationInFrames={pilot.episode.frames}
    calculateMetadata={({ props }) => ({
      width: props.data.episode.width,
      height: props.data.episode.height,
      fps: props.data.episode.fps,
      durationInFrames: props.data.episode.frames,
    })}
  />
);
registerRoot(Root);

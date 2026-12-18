import React from "react";
import {
  AbsoluteFill,
  Composition,
  registerRoot,
  useCurrentFrame,
  Img,
  Audio,
  staticFile,
} from "remotion";
import game from "./game.json";
const {pieces, moves} = game;
import cues from "./cues.json";
const ivory = "#fff0d4",
  red = "#ff4536",
  gold = "#ffc070",
  bg = "#100d10";
const clamp = (x) => Math.min(1, Math.max(0, x));
const ease = (x) => clamp(x) ** 2 * (3 - 2 * clamp(x));
const text = (txt, y, size, color = ivory, serif = false, extra = {}) => (
  <div
    style={{
      position: "absolute",
      top: y,
      fontFamily: serif ? "Liberation Serif" : "DejaVu Sans",
      width: 1010,
      textAlign: "center",
      fontWeight: 700,
      fontStyle: serif ? "italic" : "normal",
      fontSize: size,
      letterSpacing: serif ? -3 : 0,
      lineHeight: 1.03,
      color,
      ...extra,
    }}
  >
    {txt}
  </div>
);
const pos = (s) => [s.charCodeAt(0) - 97, 8 - Number(s[1])];
const timing = [10, 12.1, 15.98, 25.12, 37.07, 42.65, 47.6];
function Board({ t }) {
  const h = 109,
    size = h * 8;
  const squares = Object.entries(pieces).map(([id, p]) => ({ id, p, q: id }));
  let n = 0;
  moves.forEach(({ from, to }, i) => {
    if (t < timing[i]) return;
    n++;
    const s = squares.find((s) => s.q === from && !s.dead),
      victim = squares.find((s) => s.q === to && !s.dead),
      u = ease((t - timing[i]) / 0.44);
    if (victim) victim.dead = u > 0.7;
    s.q = to;
    s.from = from;
    s.u = u;
  });
  let arrow =
    t > 18.35 && t < 21.85
      ? ["c4", "g8", 18.35]
      : t >= 21.85 && t < 25
        ? ["f1", "f8", 21.85]
        : t > 38.6 && t < 41.85
          ? ["h6", "g8", 38.6]
          : null;
  let last = moves[n - 1],
    check = n % 2 === 1;
  const targets =
    t >= 44 && t < 47.6
      ? ["g8", "g7", "h7"]
      : t < 10
        ? ["g5"]
        : t >= 27 && t < 35.5
          ? ["e8"]
          : [];
  return (
    <div
      style={{
        position: "absolute",
        top: 467,
        left: 68,
        width: size,
        height: size,
        border: "3px solid #cc9654",
        boxShadow: "0 30px 90px #0009",
        transform: "scale(" + (1 + 0.016 * Math.sin(2 * t)) + ")",
      }}
    >
      {Array.from({ length: 64 }, (_, i) => {
        const x = i % 8,
          y = Math.floor(i / 8),
          s = "abcdefgh"[x] + (8 - y),
          high = targets.includes(s);
        const color =
          check && s === squares.find((a) => a.p === "k").q
            ? red
            : s === last?.to
              ? gold
              : s === last?.from
                ? "#d9954a"
                : (x + y) % 2
                  ? "#ae7560"
                  : "#ffdfb3";
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x * h,
              top: y * h,
              width: h + 0.6,
              height: h + 0.6,
              background: color,
              color: "#421f1f",
              fontSize: 18,
              fontWeight: 800,
              boxShadow: high ? "inset 0 0 0 9px " + red : "none",
            }}
          >
            {!x && 8 - y}
            {y === 7 && (
              <span style={{ position: "absolute", right: 3, bottom: 0 }}>
                {s[0]}
              </span>
            )}
          </div>
        );
      })}
      {squares
        .filter((s) => !s.dead)
        .map(({ p, q, from, u = 1, id }) => {
          const [x, y] = pos(q),
            [a, b] = pos(from || q),
            arc = Math.sin(u * Math.PI);
          return (
            <Img
              key={id}
              src={staticFile(
                (p === p.toLowerCase() ? "black" : "white") +
                  p.toLowerCase() +
                  ".png",
              )}
              style={{
                position: "absolute",
                left: (a + (x - a) * u) * h,
                top: (b + (y - b) * u) * h - arc * (p === "N" ? 67 : 12),
                width: h,
                zIndex: u < 1 ? 3 : 1,
                transform: "scale(" + (1 + 0.16 * arc) + ")",
              }}
            />
          );
        })}
      {arrow &&
        (() => {
          let [x, y] = pos(arrow[0]),
            [a, b] = pos(arrow[1]),
            len = Math.hypot(a - x, b - y) * h - 46;
          return (
            <div
              style={{
                position: "absolute",
                left: (x + 0.5) * h,
                top: (y + 0.5) * h - 8,
                zIndex: 4,
                width: len,
                height: 16,
                background: "#f52d23",
                boxShadow: "0 0 6px #160711",
                transformOrigin: "0 50%",
                transform:
                  "rotate(" +
                  Math.atan2(b - y, a - x) +
                  "rad) scaleX(" +
                  ease((t - arrow[2]) / 0.36) +
                  ")",
              }}
            >
              <div
                style={{
                  position: "absolute",
                  right: -20,
                  top: -17,
                  borderLeft: "38px solid #f52d23",
                  borderTop: "25px solid transparent",
                  borderBottom: "25px solid transparent",
                }}
              />
            </div>
          );
        })()}
    </div>
  );
}
function Pilot() {
  const f = useCurrentFrame(),
    t = f / 24;
  const shot =
    t < 3.6
      ? "king"
      : t < 8.32
        ? "rook"
        : t >= 35.45 && t < 37.05
          ? "gift"
          : f >= 1014 && f < 1044
            ? "take" + String(f - 1014).padStart(2, "0")
            : t >= 43.5 && t < 45.95
              ? "sealed"
              : t >= 49.28 && t < 51.4
                ? "end"
                : null;
  const chapter = [
    [0, "Four moves."],
    [3.6, "The traitor"],
    [8.32, "White to play"],
    [10, "1. Nf7+"],
    [12.1, "1... Kg8"],
    [15.98, "2. Nh6+"],
    [18.25, "Double check"],
    [21.85, "No escape"],
    [25.12, "2... Kh8"],
    [27, "Mate in two"],
    [35.45, "The sacrifice"],
    [37.07, "3. Qg8+"],
    [42.25, "3... Rxg8"],
    [43.5, "Locked in"],
    [47.6, "4. Nf7#"],
    [49.28, "Smothered mate"],
  ]
    .filter((a) => a[0] <= t)
    .pop();
  const cue = cues.find((c) => t >= c.t && t < c.end + 0.17);
  let words = cue?.text.split(" ") || [],
    idx = cue
      ? Math.min(
          words.length - 1,
          Math.floor(((t - cue.t) / (cue.end - cue.t)) * words.length),
        )
      : 0;
  let start = Math.floor(idx / 4) * 4;
  const beat = Math.max(
    0,
    ...[6.4, 8.32, 18.2, 35.45, 43.5, 48.03, 51.4].map((s) =>
      t >= s ? 1 - (t - s) * 5 : 0,
    ),
  );
  return (
    <AbsoluteFill style={{ background: bg, color: ivory }}>
      <Audio src={staticFile("master.wav")} />
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at 60% 48%,#8e2019 0%,#291018 47%,#0a090d 80%)",
        }}
      />
      {shot ? (
        <>
          <Img
            src={staticFile(shot + ".jpg")}
            style={{
              position: "absolute",
              width: 1080,
              height: 1920,
              objectFit: "cover",
              transform:
                "scale(" +
                (shot.startsWith("take")
                  ? 1
                  : 1.02 + 0.045 * (t - chapter[0])) +
                ")",
            }}
          />
          <AbsoluteFill
            style={{
              background:
                "linear-gradient(#090510dd,transparent 32%,transparent 60%,#080510e6 83%,#090510)",
            }}
          />
        </>
      ) : t < 51.4 ? (
        <Board t={t} />
      ) : null}
      {Array.from({ length: 46 }, (_, i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            left: (i * 397 + 43 * Math.sin(t + i)) % 1080,
            top: 1920 - ((i * 857 + t * (31 + (i % 7) * 9)) % 1940),
            width: 3 + (i % 4),
            height: 3 + (i % 4),
            borderRadius: 10,
            opacity: 0.35 + 0.26 * Math.sin(t + i),
            background: gold,
            boxShadow: "0 0 12px #fc792e",
          }}
        />
      ))}
      {t < 51.4 ? (
        <>
          {text("G A M B I T   /   N O I R", 155, 31, gold)}
          {text(
            chapter[1],
            248,
            chapter[1].length > 12 ? 98 : 119,
            ivory,
            true,
            {
              transform:
                "translateY(" +
                Math.round(35 * (1 - ease((t - chapter[0]) / 0.22))) +
                "px)",
              textShadow: "0px 6px 16px #000",
            },
          )}
          {t >= 31 && t < 35.45 ? (
            <>
              {text(String(Math.max(1, Math.ceil(35 - t))), 1385, 128, red)}
              <div
                style={{
                  position: "absolute",
                  left: 169,
                  top: 1545,
                  width: 678 * clamp((35 - t) / 4),
                  background: red,
                  height: 9,
                }}
              />
            </>
          ) : (
            cue &&
            text(
              words.slice(start, start + 4).map((w, i) => (
                <span
                  key={i}
                  style={{ color: idx === i + start ? gold : ivory }}
                >
                  {w}{" "}
                </span>
              )),
              1405,
              62,
              ivory,
              false,
              {
                padding: "0 89px",
                boxSizing: "border-box",
                textShadow: "0 3px 9px black",
                lineHeight: 1.15,
              },
            )
          )}
        </>
      ) : (
        <>
          <Img
            src={staticFile("logo.png")}
            style={{
              position: "absolute",
              width: 464,
              top: 510,
              left: 280,
              borderRadius: "50%",
              transform: "scale(" + (0.7 + 0.3 * ease((t - 51.4) * 3)) + ")",
            }}
          />
          {text("Gambit Noir", 1020, 134, ivory, true)}
          {text("EVERY MOVE HAS A MOTIVE", 1210, 36, gold, false, {
            letterSpacing: 4,
          })}
        </>
      )}
      <AbsoluteFill style={{ background: ivory, opacity: beat * 0.29 }} />
      <AbsoluteFill
        style={{ background: "#000", opacity: clamp((t - 53.64) * 3) }}
      />
    </AbsoluteFill>
  );
}
registerRoot(() => (
  <Composition
    id="Betrayal"
    component={Pilot}
    width={1080}
    height={1920}
    fps={24}
    durationInFrames={1296}
  />
));

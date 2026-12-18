import React from "react";
import { Img, staticFile } from "remotion";
export const rect = (x, y, w, h) => ({
  position: "absolute",
  left: x,
  top: y,
  width: w,
  height: h,
});
export const row = (y, h, width = "100%") => ({
  ...rect(0, y, width, h),
  display: "flex",
  justifyContent: "center",
  alignItems: "center",
  textAlign: "center",
});
export const clamp = (x) => Math.max(0, Math.min(1, x));
export const smooth = (x) => clamp(x) ** 2 * (3 - 2 * clamp(x));
export const range = (n) => Array.from({ length: n }, (_, i) => i);
const grid = (s) => [s.charCodeAt(0) - 97, 8 - Number(s[1])];
export const icon = (p) =>
  staticFile(
    (p === "P" || p === "B" ? "shared/" : "") +
      (p === p.toUpperCase() ? "white" : "black") +
      p.toLowerCase() +
      ".png",
  );
export function Piece({ p, x, y, size, opacity = 1, scale = 1 }) {
  return (
    <Img
      src={icon(p)}
      style={{
        ...rect(x - size / 2, y - size / 2, size, size),
        opacity,
        transform: "scale(" + scale + ")",
        filter:
          (p === "k"
            ? "drop-shadow(0 0 2px #fff) drop-shadow(0 0 1px #fff) "
            : "") + "drop-shadow(0 4px 3px #21091166)",
      }}
    />
  );
}
export function Board({ data, f, scene, state, comparison = 0, options = {} }) {
  const {
      states,
      theme: T,
      music: { events: ev, closures },
    } = data,
    B = T.board;
  const detail = scene === "lights" || scene === "escape";
  const side = comparison ? 3 : detail ? 4 : 8,
    w = comparison ? 384 : B.size,
    h = w / side;
  const corner = comparison
    ? [comparison === 1 ? 124 : 572, 766]
    : B.center.map((x) => x - w / 2);
  const origin = (s) => grid(s).map((x) => (x + 0.5) * h);
  const action =
    scene === "study"
      ? options.move
      : {
          promoteQ: [ev.pawn[0] - 12, ev.queen[0], "start"],
          promoteR: [ev.pawn[1] - 11, ev.rook[0], "start"],
          step: [ev.slide[2], ev.king[0], "rook:1"],
          finish: [ev.slide[4], ev.rook[1], "rook:2"],
        }[scene];
  let active = state,
    transition = null;
  if (action && f < action[1]) {
    const [a, b, old] = action,
      uci = states[state].uci;
    transition = { uci, progress: clamp((f - a) / (b - a)), old };
    active = old;
  }
  if (scene === "rewind" && f < ev.light[0]) {
    transition = {
      uci: states["queen:1"].uci,
      progress: 1 - smooth((f - 911) / 43),
      old: "start",
    };
    active = "start";
  }
  const pos = states[active],
    queen = scene !== "study" && active === "queen:1",
    rook = active === "rook:1",
    mate = scene !== "study" && active === "rook:3";
  const lit = scene === "lights",
    showR = scene === "escape" || (scene === "step" && f < ev.slide[2]);
  const king = Object.keys(pos.pieces).find((q) => pos.pieces[q] === "k");
  const controlled = (s) =>
    Object.entries(pos.attacks).some(
      ([k, arr]) => pos.pieces[k] !== "k" && arr.includes(s),
    );
  const focus = scene === "choice" || scene === "count";
  const a6 =
    showR || comparison === 2 || (scene === "rewind" && f >= ev.light[0]);
  const path =
    (queen && (lit || comparison || scene === "draw" || scene === "rewind")) ||
    (rook && showR) ||
    mate;
  const route = queen ? ["c8", "a6"] : mate ? ["a8", "a6"] : ["c8", "a8"];
  const line = lit
    ? smooth((f - 729) / 32)
    : scene === "rewind"
      ? 1 - smooth((f - 900) / 18)
      : mate
        ? smooth((f - 1260) / 12)
        : 1;
  const [ax, ay] = origin(route[0]),
    [bx, by] = origin(route[1]);
  const ticks = [];
  return (
    <div
      style={{
        ...rect(...corner, w, w),
        outline: B.outline + "px solid " + T.gold,
        boxShadow: "0 0 0 12px #08090D,0 0 0 13px #715638,0 28px 70px #0008",
      }}
    >
      {range(side * side).map((i) => {
        const x = i % side,
          y = Math.floor(i / side),
          q = "abcdefgh"[x] + (8 - y),
          light = (x + y) % 2 === 0;
        const idx = closures.indexOf(q),
          gate = idx >= 0;
        const base = light ? B.light : B.dark;
        let dark = 0,
          glow = 0;
        if (lit && gate) {
          dark = smooth((f - ev.close[idx] + 6) / 8);
          glow = 1 - dark;
        }
        if ((showR || comparison || scene === "draw") && gate && controlled(q))
          dark = 1;
        if (a6 && q === "a6") glow = 1;
        if (options.mark?.includes(q)) glow = 0.8;
        if (focus && q === "c7") glow = 0.6 + 0.22 * Math.sin(f * 0.1);
        if (mate && ["a7", "b7", "b6", "b5", "a5"].includes(q) && controlled(q))
          dark = smooth(
            (f - 1262 - ["a7", "b7", "b6", "b5", "a5"].indexOf(q) * 3) / 6,
          );
        if (dark) ticks.push([q, dark]);
        return (
          <div
            key={i}
            style={{
              ...rect(x * h, y * h, h, h),
              background: pos.check && king === q ? T.red : base,
              color: light ? "#352526" : "#e6ceb2",
              fontSize: side === 8 ? 18 : 23,
              fontWeight: 700,
            }}
          >
            {glow > 0 && (
              <div
                style={{
                  ...rect(0, 0, h, h),
                  opacity: glow,
                  background:
                    "radial-gradient(circle,#fff9c5 1%,#ffd774 34%,#d58b31aa 69%,transparent)",
                  boxShadow: "inset 0 0 0 5px #ffdb84",
                }}
              />
            )}
            {dark > 0 && (
              <div
                style={{
                  ...rect(0, 0, h, h),
                  background: "#260814",
                  opacity: 0.76 * dark,
                }}
              />
            )}
            {x === 0 && (
              <div
                style={{
                  position: "absolute",
                  left: 4,
                  top: 1,
                  color: dark ? T.ivory : undefined,
                }}
              >
                {8 - y}
              </div>
            )}
            {y === side - 1 && (
              <div
                style={{
                  position: "absolute",
                  right: 5,
                  bottom: 1,
                  color: dark ? T.ivory : undefined,
                }}
              >
                {q[0]}
              </div>
            )}
          </div>
        );
      })}
      {path && (
        <svg style={rect(0, 0, w, w)}>
          <line
            x1={ax}
            y1={ay}
            x2={ax + (bx - ax) * line}
            y2={ay + (by - ay) * line}
            stroke={queen ? "#ff4854" : "#ffe392"}
            strokeWidth={side === 4 ? 13 : 8}
            strokeLinecap="round"
            strokeDasharray={queen ? "" : "18 9"}
          />
        </svg>
      )}
      {ticks.map(([s, opacity]) => {
        const [x, y] = origin(s),
          r = h * 0.119;
        return (
          <svg
            key={s}
            style={{
              ...rect(x - h / 2, y - h / 2, h, h),
              opacity,
              transform: "scale(" + opacity + ")",
            }}
            viewBox="-50 -50 100 100"
          >
            <circle r="18" stroke="#ff9996" fill="#710f1c" strokeWidth="1.7" />
            <path
              d="M-7 -7L7 7M7 -7L-7 7"
              stroke={T.ivory}
              strokeWidth="3.4"
              strokeLinecap="round"
            />
          </svg>
        );
      })}
      {a6 && (
        <div
          style={{
            ...row(2 * h, h, h),
            font: "bold " + Math.floor(h * 0.25) + "px lato",
            color: T.obsidian,
          }}
        >
          a6
        </div>
      )}
      {Object.entries(pos.pieces).map(([s, p]) => {
        let [x, y] = origin(s);
        if (x > w || y > w) return null;
        if (transition && transition.uci.slice(0, 2) === s) {
          const { progress: u, uci } = transition,
            [tx, ty] = origin(uci.slice(2, 4)),
            promotion = uci.length === 5;
          const v = promotion
            ? smooth(u / 0.51)
            : scene === "finish"
              ? 0.6 + 0.4 * (1 - (1 - u) ** 2)
              : smooth(u);
          x += (tx - x) * v;
          y += (ty - y) * v;
          if (promotion) {
            const a = smooth((u - 0.52) / 0.43);
            return (
              <React.Fragment key={s}>
                <Piece p={p} x={x} y={y} size={h} opacity={1 - a} />
                <Piece
                  p={p === "P" ? uci[4].toUpperCase() : uci[4]}
                  x={x}
                  y={y - (1 - a) * 36}
                  size={h}
                  opacity={a}
                  scale={0.8 + a * 0.2}
                />
              </React.Fragment>
            );
          }
        }
        return <Piece key={s} {...{ p, x, y, size: h }} />;
      })}
    </div>
  );
}

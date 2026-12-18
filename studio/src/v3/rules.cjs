const { Chess } = require("chess.js"),
  fs = require("fs"),
  assert = require("assert");
const id = process.env.EPISODE || "wrong-crown",
  spec = JSON.parse(fs.readFileSync("episodes/" + id + "/chess.json"));
function snapshot(b) {
  let pieces = {},
    attacks = {};
  for (let p of b.board().flat().filter(Boolean)) {
    pieces[p.square] = p.color === "w" ? p.type.toUpperCase() : p.type;
    attacks[p.square] = Array.from(
      { length: 64 },
      (_, i) => "abcdefgh"[i % 8] + (1 + (i >> 3)),
    ).filter((s) => b.attackers(s, p.color).includes(p.square));
  }
  return {
    fen: b.fen(),
    pieces,
    attacks,
    check: b.isCheck(),
    turn: b.turn(),
    legal: b
      .moves({ verbose: true })
      .map((m) => m.lan)
      .sort(),
    result: b.isStalemate()
      ? "stalemate"
      : b.isCheckmate()
        ? "mate"
        : b.isInsufficientMaterial()
          ? "material"
          : "live",
  };
}
let states = { start: snapshot(new Chess(spec.fen)) };
for (const [key, line] of Object.entries(spec.branches)) {
  const b = new Chess(spec.fen);
  line.forEach((uci, i) => {
    const m = b.move({
      from: uci.slice(0, 2),
      to: uci.slice(2, 4),
      promotion: uci[4],
    });
    assert.equal(m.lan, uci);
    states[key + ":" + (i + 1)] = { ...snapshot(b), san: m.san, uci };
  });
  assert.equal(states[key + ":" + line.length].result, spec.results[key]);
}
fs.writeFileSync(
  "out/" + id + "/positions.json",
  JSON.stringify(states, null, 2),
);

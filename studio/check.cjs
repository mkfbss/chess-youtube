const { Chess } = require("chess.js"),
  assert = require("node:assert"),
  fs = require("node:fs");
const b = new Chess("4r2k/6pp/8/6N1/2Q5/8/8/5RK1 w - - 0 1");
const pieces = Object.fromEntries(
  b
    .board()
    .flat()
    .filter(Boolean)
    .map((p) => [p.square, p.color === "w" ? p.type.toUpperCase() : p.type]),
);
const moves = "Nf7+ Kg8 Nh6+ Kh8 Qg8+ Rxg8 Nf7#".split(" ").map((san, i) => {
  if (i % 2) assert.deepStrictEqual(b.moves(), [san]);
  let m = b.move(san);
  assert.equal(m.san, san);
  return { from: m.from, to: m.to, san };
});
assert(b.isCheckmate());
fs.writeFileSync("game.json", JSON.stringify({ pieces, moves }));

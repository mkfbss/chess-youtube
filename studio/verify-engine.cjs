const { spawn } = require("node:child_process");
const { Chess } = require("chess.js");
const { moves } = require("./game.json");
const b = new Chess("4r2k/6pp/8/6N1/2Q5/8/8/5RK1 w - - 0 1");
const sf = spawn(process.execPath, [
  "node_modules/stockfish/bin/stockfish-19-lite-single.js",
]);
const limit = setTimeout(() => sf.kill(), 20000);
let report = "";
sf.stdout.on("data", (chunk) => {
  report += chunk.toString();
  if (report.includes("bestmove ")) sf.stdin.end("quit\n");
});
sf.on("close", () => {
  clearTimeout(limit);
  const pv = moves.map((m) => m.from + m.to).join(" ");
  const match = report
    .split("\n")
    .find((l) => l.includes("score mate 4") && l.includes("pv " + pv));
  if (!match) throw Error("Mate line not confirmed");
  console.log(match);
});
sf.stdin.write("uci\nposition fen " + b.fen() + "\ngo depth 15\n");

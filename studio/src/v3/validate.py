from base import *
import chess, chess.syzygy, jsonschema

cfg = spec("episode")
rules = spec("chess")
jsonschema.validate(cfg, read(Path("src/v3/schema.json")))
assert cfg["id"] == ID
shots = spec("shots")
events = spec("music")["events"]
voice = spec("narration")
assert shots[0][0] == 0
for seq in [shots, voice["lines"]]:
    times = [row[0] for row in seq]
    assert times == sorted(set(times)) and all(
        isinstance(t, int) and 0 <= t < cfg["frames"] for t in times
    )
for arr in events.values():
    assert all(type(f) == int and 0 <= f < cfg["frames"] for f in arr)
sp.run(["node", "src/v3/rules.cjs"], check=True)
s = read(O / "positions.json")
for f, kind, key, direction, *opts in shots:
    assert key in s and direction
for k, row in s.items():
    b = chess.Board(row["fen"])
    assert (
        b.is_valid()
        and sorted(m.uci() for m in b.legal_moves) == row["legal"]
        and b.is_check() == row["check"]
    )
    for sq, attacks in row["attacks"].items():
        assert sorted(
            chess.square_name(x) for x in b.attacks(chess.parse_square(sq))
        ) == sorted(attacks)
    result = (
        "stalemate"
        if b.is_stalemate()
        else (
            "mate"
            if b.is_checkmate()
            else "material" if b.is_insufficient_material() else "live"
        )
    )
    assert result == row["result"]
for key, line in rules["branches"].items():
    b = chess.Board(rules["fen"])
    for i, m in enumerate(line):
        b.push_uci(m)
        assert b.fen(en_passant="legal") == s[f"{key}:{i+1}"]["fen"]
sf = sp.Popen(
    ["node", "node_modules/stockfish/bin/stockfish-19-lite-single.js"],
    stdin=-1,
    stdout=-1,
    text=True,
)
sf.stdin.write("uci\nposition fen " + rules["fen"] + "\ngo depth 16\n")
sf.stdin.flush()
log = []
for l in sf.stdout:
    log.append(l.strip())
    if l.startswith("bestmove"):
        break
sf.stdin.write("quit\n")
sf.stdin.flush()
sf.wait(10)
pv = " ".join(rules["branches"][rules["principal"]])
if rules.get("mate"):
    assert any(f"score mate {rules['mate']}" in l and "pv " + pv in l for l in log)
if ID == "wrong-crown":
    assert (
        s["rook:1"]["legal"] == ["a7a6"]
        and s["rook:3"]["result"] == "mate"
        and not s["queen:1"]["check"]
        and not s["queen:1"]["legal"]
    )
    assert s["knight:1"]["check"]
    assert (
        "a6" not in s["rook:1"]["attacks"]["c8"]
        and "a6" in s["queen:1"]["attacks"]["c8"]
    )
wdl = {}
if Path(os.getenv("SYZYGY", "../../studio/syz")).is_dir():
    with chess.syzygy.open_tablebase(os.getenv("SYZYGY", "../../studio/syz")) as tb:
        for m in s["start"]["legal"]:
            b = chess.Board(rules["fen"])
            b.push_uci(m)
            try:
                wdl[m] = -tb.probe_wdl(b)
            except KeyError:
                pass
save(
    O / "chess-validation.json",
    dict(chessjs=s, pythonChess=chess.__version__, stockfish=log, whiteWDL=wdl),
)
print(log[-2], wdl)

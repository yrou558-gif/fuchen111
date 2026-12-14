import os
import uuid
from flask import Flask, jsonify, request, send_from_directory
from game import engine, cards

app = Flask(__name__, static_folder="static", static_url_path="/static")
GAMES = {}  # 記憶體存放；Render 請只用 1 個 worker（見 README）


def _run(fn, *args):
    d = request.get_json(silent=True) or {}
    s = GAMES.get(d.get("gid"))
    if not s:
        return jsonify(error="找不到遊戲，請重新開局"), 404
    try:
        steps = fn(s, *[d.get(a) if isinstance(a, str) else a for a in args])
    except (ValueError, TypeError) as e:
        return jsonify(error=str(e)), 400
    return jsonify(state=engine.public(s), steps=steps)


@app.get("/")
def index():
    return send_from_directory("static", "index.html")


@app.get("/api/cards")
def api_cards():
    return jsonify(cards.catalog())


@app.post("/api/start")
def api_start():
    d = request.get_json(silent=True) or {}
    s = engine.new_game(d.get("players", 2), bool(d.get("ai")))
    gid = uuid.uuid4().hex
    GAMES[gid] = s
    while len(GAMES) > 200:
        GAMES.pop(next(iter(GAMES)))
    return jsonify(gid=gid, state=engine.public(s))


@app.post("/api/play")
def api_play():
    d = request.get_json(silent=True) or {}
    idx = d.get("card"); idx = -1 if idx is None else idx
    return _run(lambda s: engine.play_card(s, idx, d.get("target")))


@app.post("/api/draw")
def api_draw(): return _run(engine.draw)


@app.post("/api/end")
def api_end(): return _run(engine.end_turn)


@app.post("/api/ai")
def api_ai(): return _run(engine.ai_turn)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=False)

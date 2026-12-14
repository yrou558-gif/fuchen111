"""遊戲引擎：回合拆成 play → draw → end 三段，每段回傳動畫 steps 給前端播放。"""
import random
from .cards import LANDSCAPE_CARDS, SKILL_CARDS, EVENT_CARDS
from .effects import apply_skill, apply_event


def new_game(n=2, ai=False):
    n = max(2, min(4, int(n)))
    deck = [dict(c) for c in LANDSCAPE_CARDS] + [dict(c) for c in SKILL_CARDS]
    random.shuffle(deck)
    events = [dict(e) for e in EVENT_CARDS]
    random.shuffle(events)
    players = []
    for i in range(n):
        is_ai = ai and i > 0
        players.append({"id": i, "name": f"玩家 {i+1}" + (" (電腦)" if is_ai else ""), "is_ai": is_ai,
                        "eco": 0, "cul": 0, "hand": [deck.pop() for _ in range(3)], "board": [],
                        "skip_turn": False, "next_cul_bonus": 0})
    return {"players": players, "num_players": n, "main_deck": deck, "event_deck": events,
            "turn": 0, "actions_in_round": 0, "round_count": 0, "phase": "play",
            "logs": [f"🎲 遊戲開始（{n} 人局：每 {n} 人行動完一圈翻 1 張事件牌）！"],
            "game_over": False, "winner": None, "result": None, "last_event": None}


def public(s):
    d = {k: v for k, v in s.items() if k not in ("main_deck", "event_deck")}
    d["main_deck"] = len(s["main_deck"]); d["event_deck"] = len(s["event_deck"])
    d["players"] = [dict(p, total=p["eco"] + p["cul"]) for p in s["players"]]
    return d


def _snap(s): return [(p["eco"], p["cul"]) for p in s["players"]]


def _deltas(s, before):
    return [{"pid": p["id"], "eco": p["eco"] - b[0], "cul": p["cul"] - b[1]}
            for p, b in zip(s["players"], before) if (p["eco"], p["cul"]) != b]


def _log(s, m):
    s["logs"].insert(0, m); del s["logs"][80:]


def play_card(s, idx, target=None):
    if s["game_over"] or s["phase"] != "play": raise ValueError("現在不能出牌")
    me = s["players"][s["turn"]]
    if me["skip_turn"]:
        me["skip_turn"] = False; s["phase"] = "end"
        _log(s, f"⏸️ {me['name']} 本回合因稽查停工，跳過一次！")
        return [{"type": "skip", "player": me["id"]}]
    if not 0 <= idx < len(me["hand"]): raise ValueError("無效的牌")
    card, before = me["hand"].pop(idx), _snap(s)
    if card["type"] in ("eco", "cul"):
        bonus = me["next_cul_bonus"] if card["type"] == "cul" else 0
        me["next_cul_bonus"] = 0
        me["eco"] = max(0, me["eco"] + card["eco"]); me["cul"] = max(0, me["cul"] + card["cul"] + bonus)
        me["board"].append(card)
        _log(s, f"🃏 {me['name']} 打出地景【{card['name']}】（生態 {card['eco']:+d}, 文化 {card['cul']+bonus:+d}）")
        step = {"type": "build", "player": me["id"], "card": card}
    else:
        others = [p["id"] for p in s["players"] if p["id"] != me["id"]]
        tid = target if target in others else others[0]
        tp = s["players"][tid]
        note, removed = apply_skill(s, me, card, tp)
        _log(s, f"⚡ {me['name']} 使用了技能【{card['name']}】對付 {tp['name']}！{note}")
        step = {"type": "skill", "player": me["id"], "card": card,
                "targets": others if card["id"] == 9 else [tid],
                "removed": removed["name"] if removed else None, "removed_pid": tid}
    step["deltas"] = _deltas(s, before)
    s["phase"] = "draw"
    return [step]


def draw(s):
    if s["game_over"] or s["phase"] != "draw": raise ValueError("現在不能抽牌")
    me = s["players"][s["turn"]]
    got = bool(s["main_deck"])
    if got: me["hand"].append(s["main_deck"].pop())
    s["phase"] = "end"
    return [{"type": "draw", "player": me["id"], "got": got}]


def _check_win(s):
    if s["main_deck"]: return False
    s["game_over"] = True
    rank = sorted(({"id": p["id"], "name": p["name"], "eco": p["eco"], "cul": p["cul"],
                    "total": p["eco"] + p["cul"], "eliminated": p["eco"] < 5} for p in s["players"]),
                  key=lambda r: (r["eliminated"], -r["total"]))
    ok = [r for r in rank if not r["eliminated"]]
    if ok:
        w = ok[0]
        s["winner"] = f"🏆 恭喜 {w['name']} 獲勝！（總分 {w['total']} 分：生態 {w['eco']} + 文化 {w['cul']}）"
    else:
        s["winner"] = "💀 全員生態皆低於 5 分！府城環境崩壞，無人獲得奪冠資格！"
    s["result"] = rank
    _log(s, s["winner"])
    return True


def end_turn(s):
    if s["game_over"] or s["phase"] != "end": raise ValueError("現在不能結束回合")
    if _check_win(s): return [{"type": "end"}]
    steps, n = [], s["num_players"]
    s["actions_in_round"] += 1
    s["turn"] = (s["turn"] + 1) % n
    s["phase"] = "play"
    if s["actions_in_round"] >= n:
        s["actions_in_round"] = 0; s["round_count"] += 1
        if not s["event_deck"]:
            s["event_deck"] = [dict(e) for e in EVENT_CARDS]; random.shuffle(s["event_deck"])
            _log(s, "🔄 21 張事件牌已抽完，重新洗牌！")
        ev = s["event_deck"].pop(); s["last_event"] = ev
        _log(s, f"📢 【第 {s['round_count']} 圈結束抽事件：{ev['name']}】{ev['desc']}")
        before = _snap(s); apply_event(s, ev)
        steps.append({"type": "event", "event": ev, "deltas": _deltas(s, before)})
    return steps


def ai_turn(s):
    me = s["players"][s["turn"]]
    if not me["is_ai"]: raise ValueError("目前不是電腦回合")
    idx = -1
    if not me["skip_turn"]:
        eco_i = [i for i, c in enumerate(me["hand"]) if c.get("eco", 0) > 0]
        idx = eco_i[0] if (me["eco"] < 6 and eco_i) else random.randrange(len(me["hand"]))
    tgt = random.choice([p["id"] for p in s["players"] if p["id"] != me["id"]])
    steps = play_card(s, idx, tgt)
    if s["phase"] == "draw": steps += draw(s)
    return steps + end_turn(s)

import http.server
import json
import random
import socketserver
import threading
import urllib.parse
import webbrowser

PORT = 8000

LANDSCAPE_CARDS = [
    # 生態 x 19
    {"name": "黑面琵鷺保護區（七股）", "type": "eco", "eco": 5, "cul": 0, "tags": ["黑面琵鷺", "保護區", "濕地", "七股"]},
    {"name": "七股鹽田（曬鹽景觀）", "type": "eco", "eco": 3, "cul": 1, "tags": ["七股"]},
    {"name": "四草綠色隧道（紅樹林）", "type": "eco", "eco": 4, "cul": 1, "tags": ["紅樹林"]},
    {"name": "曾文水庫風景區", "type": "eco", "eco": 3, "cul": 0, "tags": ["水庫"]},
    {"name": "梅嶺風景區（楠西）", "type": "eco", "eco": 4, "cul": 0, "tags": ["山林", "楠西"]},
    {"name": "虎頭埤風景區（新化）", "type": "eco", "eco": 3, "cul": 1, "tags": ["水庫"]},
    {"name": "北門潟湖濕地", "type": "eco", "eco": 4, "cul": 0, "tags": ["濕地"]},
    {"name": "走馬瀨農場（大內）", "type": "eco", "eco": 3, "cul": 1, "tags": ["農場"]},
    {"name": "烏山頭水庫與風景區", "type": "eco", "eco": 3, "cul": 1, "tags": ["水庫"]},
    {"name": "頂山廢鹽灘（賞鳥勝地）", "type": "eco", "eco": 4, "cul": 0, "tags": ["七股", "濕地"]},
    {"name": "雙春濱海遊憩區（紅樹林）", "type": "eco", "eco": 4, "cul": 0, "tags": ["紅樹林"]},
    {"name": "崁頂福安宮後山竹林（南化）", "type": "eco", "eco": 3, "cul": 0, "tags": ["山林"]},
    {"name": "左鎮化石園區周邊山林", "type": "eco", "eco": 3, "cul": 1, "tags": ["山林"]},
    {"name": "學甲濕地生態園區", "type": "eco", "eco": 4, "cul": 0, "tags": ["濕地"]},
    {"name": "官田水雉生態教育園區", "type": "eco", "eco": 4, "cul": 1, "tags": ["濕地"]},
    {"name": "南化水庫源頭保護區", "type": "eco", "eco": 4, "cul": 0, "tags": ["水庫", "保護區"]},
    {"name": "大內酪梨田與果園", "type": "eco", "eco": 2, "cul": 1, "tags": ["果園", "農場"]},
    {"name": "玉井芒果園區（山林農業）", "type": "eco", "eco": 2, "cul": 1, "tags": ["山林", "果園"]},
    {"name": "生態復育志工站（應急卡）", "type": "eco", "eco": 3, "cul": 0, "tags": []},
    # 文化 x 19
    {"name": "安平古堡", "type": "cul", "eco": -1, "cul": 4, "tags": ["古蹟", "市區"]},
    {"name": "赤嵌樓", "type": "cul", "eco": -1, "cul": 4, "tags": ["古蹟", "市區"]},
    {"name": "台南孔廟（全台首學）", "type": "cul", "eco": 0, "cul": 4, "tags": ["古蹟", "市區"]},
    {"name": "台南市美術館（一館/二館）", "type": "cul", "eco": 0, "cul": 4, "tags": ["博物館", "市區"]},
    {"name": "國立臺灣歷史博物館（安南）", "type": "cul", "eco": 0, "cul": 4, "tags": ["博物館"]},
    {"name": "奇美博物館（仁德）", "type": "cul", "eco": 0, "cul": 4, "tags": ["博物館"]},
    {"name": "藍曬圖文創園區", "type": "cul", "eco": -1, "cul": 3, "tags": ["文創", "市區"]},
    {"name": "億載金城（二鯤鯓砲台）", "type": "cul", "eco": -1, "cul": 3, "tags": ["古蹟"]},
    {"name": "鹽水武廟（蜂炮發源地）", "type": "cul", "eco": -3, "cul": 4, "tags": ["廟會", "古蹟"]},
    {"name": "正統鹿耳門聖母廟", "type": "cul", "eco": -2, "cul": 4, "tags": ["廟會", "古蹟"]},
    {"name": "神農街老街聚落", "type": "cul", "eco": -1, "cul": 3, "tags": ["老街", "小吃", "市區"]},
    {"name": "林百貨（摩登五棧樓）", "type": "cul", "eco": 0, "cul": 4, "tags": ["古蹟", "市區"]},
    {"name": "台灣文學館", "type": "cul", "eco": 0, "cul": 4, "tags": ["博物館", "古蹟", "市區"]},
    {"name": "大天后宮（府城媽祖廟）", "type": "cul", "eco": -2, "cul": 3, "tags": ["廟會", "古蹟", "市區"]},
    {"name": "台南棒球場", "type": "cul", "eco": -2, "cul": 4, "tags": ["市區"]},
    {"name": "水交社文化園區", "type": "cul", "eco": -1, "cul": 3, "tags": ["古蹟", "文創"]},
    {"name": "樹屋與德記洋行（安平）", "type": "cul", "eco": 0, "cul": 3, "tags": ["古蹟"]},
    {"name": "後壁菁寮老街（俗女村）", "type": "cul", "eco": 0, "cul": 3, "tags": ["老街", "小吃"]},
    {"name": "文化祭典大遊行（應急卡）", "type": "cul", "eco": -3, "cul": 5, "tags": ["廟會"]},
]

SKILL_CARDS = [
    {"id": 1, "name": "重劃區超大型開發案", "type": "skill", "desc": "指定對手生態 -3，你文化 +2"},
    {"id": 2, "name": "無牌夜市違法佔地", "type": "skill", "desc": "指定對手生態 -2、文化 -2"},
    {"id": 3, "name": "觀光客暴增之垃圾圍城", "type": "skill", "desc": "指定對手生態 -4"},
    {"id": 4, "name": "古蹟夜間光雕秀超時汙染", "type": "skill", "desc": "指定對手文化 -3，你生態 +1"},
    {"id": 5, "name": "農地違章工廠悄悄動工", "type": "skill", "desc": "指定對手生態直接歸零"},
    {"id": 6, "name": "惡意檢舉：違法砍樹擴建", "type": "skill", "desc": "指定對手文化 -3"},
    {"id": 7, "name": "地下觀光客搶奪戰", "type": "skill", "desc": "偷取指定對手 2 點文化分"},
    {"id": 8, "name": "生態保育團體強勢抗爭", "type": "skill", "desc": "迫使對手棄置一張最高分文化/古蹟牌"},
    {"id": 9, "name": "枯水期限水危機", "type": "skill", "desc": "除了你以外，全體玩家生態 -2"},
    {"id": 10, "name": "文化局突擊稽查", "type": "skill", "desc": "若對手生態 < 6，下回合停牌一次"},
]

EVENT_CARDS = [
    {"id": 1, "name": "春分候鳥大舉過境", "desc": "有黑面琵鷺/濕地牌者生態+2；其餘生態-1"},
    {"id": 2, "name": "曾文水庫枯水期警報", "desc": "全體生態-2（有水庫/保護區牌免疫）"},
    {"id": 3, "name": "台南建城慶典與煙火秀", "desc": "全體文化+2，生態-1"},
    {"id": 4, "name": "蜂炮轟炸與廟會熱潮", "desc": "廟會/古蹟最多者文化+3；生態<7者額外生態-2"},
    {"id": 5, "name": "國際觀光客大評比（豐收年）", "desc": "文化最高者文化+2；生態最高者生態+2"},
    {"id": 6, "name": "環保署突擊抽查（綠色警報）", "desc": "生態低於 7 分的玩家，文化 -3"},
    {"id": 7, "name": "文旦柚與在地農產品大豐收", "desc": "有山林/果園牌者，生態+2、文化+1"},
    {"id": 8, "name": "梅雨季暴雨襲擊山區", "desc": "有山林牌者不變；無山林牌者生態-1"},
    {"id": 9, "name": "文創市集熱鬧開張", "desc": "全體文化+1；有2張以上古蹟者額外文化+1"},
    {"id": 10, "name": "黑面琵鷺保育國際大獎", "desc": "生態牌最多者生態+3；其餘玩家生態+1"},
    {"id": 11, "name": "鹽水蜂炮萬人爭睹", "desc": "有廟會/古蹟牌者文化+3；全體生態-1"},
    {"id": 12, "name": "府城巷弄深夜排隊牛肉湯熱潮", "desc": "有老街牌者文化+2；其餘生態-1"},
    {"id": 13, "name": "頂山廢鹽灘黑面琵鷺數量破紀錄", "desc": "有七股區域牌者生態+3"},
    {"id": 14, "name": "官田水雉復育大成功", "desc": "有水雉/農場/果園牌者生態+2、文化+1"},
    {"id": 15, "name": "曾文溪暴漲防汛警報", "desc": "每有1張生態牌，生態-1（抵禦水患）"},
    {"id": 16, "name": "國家古蹟修復工程啟動", "desc": "有2張以上古蹟/博物館者文化-2，下張古蹟文化+2"},
    {"id": 17, "name": "南科園區回饋在地綠化專案", "desc": "當前生態最低的玩家，生態+3"},
    {"id": 18, "name": "紅樹林綠色隧道船隻過載警報", "desc": "有紅樹林牌者文化+2、生態-2"},
    {"id": 19, "name": "台南美食節與國宴米其林推廣", "desc": "全體文化+2；有小吃/老街/市區牌者額外文化+1"},
    {"id": 20, "name": "颱風直撲府城", "desc": "全體生態-2、文化-1（有保護區/水庫牌少扣1生態）"},
    {"id": 21, "name": "府城古都國際馬拉松開跑", "desc": "全體自動以生態-1換取文化+2（生態>=5時執行）"},
]

GAME_STATE = {}


def setup_board(num_players=2):
    global GAME_STATE
    num_players = max(2, min(4, int(num_players)))
    main_deck = [dict(c) for c in LANDSCAPE_CARDS] + [dict(c) for c in SKILL_CARDS]
    random.shuffle(main_deck)

    event_deck = [dict(e) for e in EVENT_CARDS]
    random.shuffle(event_deck)

    players = []
    for i in range(num_players):
        hand = [main_deck.pop() for _ in range(3)]
        players.append({
            "id": i,
            "name": f"玩家 {i+1}" + (" (電腦)" if i > 0 else " (你)"),
            "is_ai": i > 0,
            "eco": 0,
            "cul": 0,
            "hand": hand,
            "board": [],
            "skip_turn": False,
            "next_cul_bonus": 0,
        })

    GAME_STATE = {
        "players": players,
        "num_players": num_players,
        "main_deck": main_deck,
        "event_deck": event_deck,
        "turn": 0,
        "actions_in_round": 0,
        "round_count": 0,
        "logs": [f"🎲 遊戲開始（{num_players} 人局：每 {num_players} 人行動完一圈抽 1 張事件牌，事件牌共 {len(event_deck)} 張）！"],
        "game_over": False,
        "winner": None,
        "last_event": None,
    }
    return GAME_STATE


def draw_card(player):
    if GAME_STATE["main_deck"]:
        card = GAME_STATE["main_deck"].pop()
        player["hand"].append(card)
        return card
    return None


def apply_skill(player, card, target_idx):
    players = GAME_STATE["players"]
    target = players[target_idx]
    sid = card["id"]
    msg = f"⚡ {player['name']} 使用了技能【{card['name']}】對付 {target['name']}！"

    if sid == 1:
        target["eco"] = max(0, target["eco"] - 3)
        player["cul"] += 2
    elif sid == 2:
        target["eco"] = max(0, target["eco"] - 2)
        target["cul"] = max(0, target["cul"] - 2)
    elif sid == 3:
        target["eco"] = max(0, target["eco"] - 4)
    elif sid == 4:
        target["cul"] = max(0, target["cul"] - 3)
        player["eco"] += 1
    elif sid == 5:
        target["eco"] = 0
    elif sid == 6:
        target["cul"] = max(0, target["cul"] - 3)
    elif sid == 7:
        stolen = min(2, target["cul"])
        target["cul"] -= stolen
        player["cul"] += stolen
    elif sid == 8:
        cul_cards = [c for c in target["board"] if c["type"] == "cul"]
        if cul_cards:
            highest = max(cul_cards, key=lambda x: x["cul"])
            target["board"].remove(highest)
            target["cul"] = max(0, target["cul"] - highest["cul"])
            msg += f"（迫使棄置了 {highest['name']}）"
    elif sid == 9:
        for p in players:
            if p["id"] != player["id"]:
                p["eco"] = max(0, p["eco"] - 2)
    elif sid == 10:
        if target["eco"] < 6:
            target["skip_turn"] = True
            msg += f"（{target['name']} 生態低於6，下回合暫停一次！）"
        else:
            msg += f"（但 {target['name']} 生態達標，稽查過關！）"

    GAME_STATE["logs"].insert(0, msg)


def trigger_event():
    if not GAME_STATE["event_deck"]:
        new_events = [dict(e) for e in EVENT_CARDS]
        random.shuffle(new_events)
        GAME_STATE["event_deck"] = new_events
        GAME_STATE["logs"].insert(0, "🔄 21 張事件牌已抽完，重新洗牌洗入 21 張事件牌！")

    ev = GAME_STATE["event_deck"].pop()
    GAME_STATE["last_event"] = ev
    eid = ev["id"]
    players = GAME_STATE["players"]
    GAME_STATE["logs"].insert(0, f"📢 【第 {GAME_STATE['round_count']} 圈結束抽事件：{ev['name']}】{ev['desc']}")

    for p in players:
        tags = [t for c in p["board"] for t in c.get("tags", [])]
        eco_cards = [c for c in p["board"] if c["type"] == "eco"]

        if eid == 1:
            if "黑面琵鷺" in tags or "濕地" in tags:
                p["eco"] += 2
            else:
                p["eco"] = max(0, p["eco"] - 1)
        elif eid == 2:
            if "水庫" not in tags and "保護區" not in tags:
                p["eco"] = max(0, p["eco"] - 2)
        elif eid == 3:
            p["cul"] += 2
            p["eco"] = max(0, p["eco"] - 1)
        elif eid == 4:
            if p["eco"] < 7:
                p["eco"] = max(0, p["eco"] - 2)
        elif eid == 6:
            if p["eco"] < 7:
                p["cul"] = max(0, p["cul"] - 3)
        elif eid == 7:
            if "山林" in tags or "果園" in tags:
                p["eco"] += 2
                p["cul"] += 1
        elif eid == 8:
            if "山林" not in tags:
                p["eco"] = max(0, p["eco"] - 1)
        elif eid == 9:
            p["cul"] += 1
            if tags.count("古蹟") >= 2:
                p["cul"] += 1
        elif eid == 11:
            if "廟會" in tags or "古蹟" in tags:
                p["cul"] += 3
            p["eco"] = max(0, p["eco"] - 1)
        elif eid == 12:
            if "老街" in tags:
                p["cul"] += 2
            else:
                p["eco"] = max(0, p["eco"] - 1)
        elif eid == 13:
            if "七股" in tags:
                p["eco"] += 3
        elif eid == 14:
            if "農場" in tags or "果園" in tags or any("水雉" in c["name"] for c in p["board"]):
                p["eco"] += 2
                p["cul"] += 1
        elif eid == 15:
            p["eco"] = max(0, p["eco"] - len(eco_cards))
        elif eid == 16:
            if tags.count("古蹟") + tags.count("博物館") >= 2:
                p["cul"] = max(0, p["cul"] - 2)
                p["next_cul_bonus"] = 2
        elif eid == 18:
            if "紅樹林" in tags:
                p["cul"] += 2
                p["eco"] = max(0, p["eco"] - 2)
        elif eid == 19:
            p["cul"] += 2
            if any(t in tags for t in ["小吃", "老街", "市區"]):
                p["cul"] += 1
        elif eid == 20:
            deduct = 1 if ("保護區" in tags or "水庫" in tags) else 2
            p["eco"] = max(0, p["eco"] - deduct)
            p["cul"] = max(0, p["cul"] - 1)
        elif eid == 21:
            if p["eco"] >= 5:
                p["eco"] -= 1
                p["cul"] += 2

    if eid == 4:
        best = max(
            players,
            key=lambda x: sum(1 for c in x["board"] if "古蹟" in c.get("tags", []) or "廟會" in c.get("tags", [])),
        )
        best["cul"] += 3
    elif eid == 5:
        max(players, key=lambda x: x["cul"])["cul"] += 2
        max(players, key=lambda x: x["eco"])["eco"] += 2
    elif eid == 10:
        best_eco = max(players, key=lambda x: sum(1 for c in x["board"] if c["type"] == "eco"))
        for p in players:
            p["eco"] += 3 if p == best_eco else 1
    elif eid == 17:
        min(players, key=lambda x: x["eco"])["eco"] += 3


def check_win():
    if len(GAME_STATE["main_deck"]) == 0:
        GAME_STATE["game_over"] = True
        qualified = []
        for p in GAME_STATE["players"]:
            p["total"] = p["eco"] + p["cul"]
            if p["eco"] >= 5:
                qualified.append(p)

        if qualified:
            winner = max(qualified, key=lambda x: x["total"])
            GAME_STATE["winner"] = f"🏆 恭喜 {winner['name']} 獲勝！（總分 {winner['total']} 分：生態 {winner['eco']} + 文化 {winner['cul']}）"
        else:
            GAME_STATE["winner"] = "💀 全員生態皆低於 5 分！府城環境崩壞，無人獲得奪冠資格！"
        GAME_STATE["logs"].insert(0, GAME_STATE["winner"])
        return True
    return False


def player_turn(card_idx, target_idx=1):
    if GAME_STATE["game_over"]:
        return GAME_STATE

    players = GAME_STATE["players"]
    num_players = GAME_STATE["num_players"]
    curr_idx = GAME_STATE["turn"]
    player = players[curr_idx]

    if player["skip_turn"]:
        player["skip_turn"] = False
        GAME_STATE["logs"].insert(0, f"⏸️ {player['name']} 本回合因稽查停工，跳過一次！")
    else:
        if 0 <= card_idx < len(player["hand"]):
            card = player["hand"].pop(card_idx)
            if card["type"] in ["eco", "cul"]:
                bonus = player["next_cul_bonus"] if card["type"] == "cul" else 0
                player["next_cul_bonus"] = 0
                player["eco"] = max(0, player["eco"] + card["eco"])
                player["cul"] = max(0, player["cul"] + card["cul"] + bonus)
                player["board"].append(card)
                GAME_STATE["logs"].insert(
                    0,
                    f"🃏 {player['name']} 打出地景【{card['name']}】（生態 {card['eco']:+d}, 文化 {card['cul']+bonus:+d}）",
                )
            else:
                valid_targets = [p["id"] for p in players if p["id"] != curr_idx]
                actual_target = target_idx if target_idx in valid_targets else (valid_targets[0] if valid_targets else curr_idx)
                apply_skill(player, card, actual_target)

            draw_card(player)

    if check_win():
        return GAME_STATE

    GAME_STATE["actions_in_round"] += 1
    next_idx = (curr_idx + 1) % num_players
    GAME_STATE["turn"] = next_idx

    if GAME_STATE["actions_in_round"] >= num_players:
        GAME_STATE["actions_in_round"] = 0
        GAME_STATE["round_count"] += 1
        trigger_event()

    if players[next_idx]["is_ai"] and not GAME_STATE["game_over"]:
        ai_player = players[next_idx]
        if ai_player["hand"]:
            eco_indices = [i for i, c in enumerate(ai_player["hand"]) if c.get("eco", 0) > 0]
            chosen = eco_indices[0] if (ai_player["eco"] < 6 and eco_indices) else random.randrange(len(ai_player["hand"]))
            opponents = [p["id"] for p in players if p["id"] != next_idx]
            player_turn(chosen, random.choice(opponents))

    return GAME_STATE


HTML_PAGE = """<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<title>《府城手札：山海交會》單機版</title>
<style>
  body { font-family: "Microsoft JhengHei", sans-serif; background: #f4f1ea; color: #2c3e50; margin: 0; padding: 20px; }
  .container { max-width: 1100px; margin: auto; }
  header { background: #2d5a27; color: white; padding: 15px 25px; border-radius: 12px; display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
  .status-bar { display: flex; gap: 15px; margin: 15px 0; flex-wrap: wrap; }
  .player-box { flex: 1; min-width: 220px; background: white; padding: 15px; border-radius: 10px; box-shadow: 0 2px 6px rgba(0,0,0,0.1); border-left: 6px solid #2d5a27; }
  .player-box.ai { border-left-color: #b84a39; }
  .score { font-size: 1.2em; font-weight: bold; margin: 8px 0; }
  .eco-text { color: #27ae60; } .cul-text { color: #c0392b; }
  .warn { color: #e74c3c; font-size: 0.85em; font-weight: bold; }
  .board-tags { font-size: 0.85em; color: #555; margin-top: 8px; line-height: 1.6; }
  .tag { background: #eef2f3; padding: 2px 6px; border-radius: 4px; display: inline-block; margin: 2px; }
  .hand-area { background: #fffdf9; padding: 20px; border-radius: 12px; border: 2px solid #d5c9b1; margin-bottom: 15px; }
  .cards { display: flex; gap: 15px; flex-wrap: wrap; }
  .card { width: 260px; background: white; border-radius: 10px; padding: 15px; box-shadow: 0 3px 8px rgba(0,0,0,0.12); cursor: pointer; transition: 0.2s; border-top: 8px solid #27ae60; display: flex; flex-direction: column; justify-content: space-between; }
  .card:hover { transform: translateY(-5px); box-shadow: 0 6px 14px rgba(0,0,0,0.18); }
  .card.cul { border-top-color: #c0392b; }
  .card.skill { border-top-color: #8e44ad; }
  .card h4 { margin: 0 0 8px 0; font-size: 1.05em; }
  .log-box { background: #2c3e50; color: #ecf0f1; padding: 15px; border-radius: 10px; height: 200px; overflow-y: auto; font-size: 0.95em; line-height: 1.6; }
  button { background: #e67e22; color: white; border: none; padding: 8px 16px; border-radius: 6px; cursor: pointer; font-size: 1em; }
  button:hover { background: #d35400; }
  .banner { background: #f39c12; color: white; padding: 15px; border-radius: 10px; font-size: 1.2em; font-weight: bold; text-align: center; margin-bottom: 15px; display: none; }
</style>
</head>
<body>
<div class="container">
  <header>
    <div>
      <h2 style="margin:0;">🌿 《府城手札：山海交會》</h2>
      <small>剩餘主牌堆：<span id="deck-count">0</span> 張 ｜ 剩餘事件牌：<span id="event-count">21</span> 張 ｜ 已完成圈數：<span id="round-count">0</span> ｜ 本圈進度：<span id="round-progress">0/0</span></small>
    </div>
    <div>
      <select id="player-num" style="padding:6px; border-radius:5px;">
        <option value="2">2 人一圈 (2人行動後抽事件)</option>
        <option value="3">3 人一圈 (3人行動後抽事件)</option>
        <option value="4">4 人一圈 (4人行動後抽事件)</option>
      </select>
      <button onclick="startGame()">重新開局</button>
    </div>
  </header>

  <div id="winner-banner" class="banner"></div>
  <div class="status-bar" id="players-area"></div>

  <div class="hand-area">
    <h3 style="margin-top:0;">🖐️ 你的手牌（點擊卡片出牌）</h3>
    <div style="margin-bottom:10px;">
      指定技能目標對手：<select id="target-select"></select>
    </div>
    <div class="cards" id="hand-cards"></div>
  </div>

  <h3>📜 府城動態紀錄</h3>
  <div class="log-box" id="game-logs"></div>
</div>

<script>
async function startGame() {
  const num = document.getElementById('player-num').value;
  const res = await fetch('/api/start?players=' + encodeURIComponent(num));
  render(await res.json());
}

async function playCard(idx) {
  const target = document.getElementById('target-select').value || 1;
  const res = await fetch(`/api/play?card=${encodeURIComponent(idx)}&target=${encodeURIComponent(target)}`);
  render(await res.json());
}

function render(state) {
  document.getElementById('deck-count').innerText = state.main_deck.length;
  document.getElementById('event-count').innerText = state.event_deck.length;
  document.getElementById('round-count').innerText = state.round_count;
  document.getElementById('round-progress').innerText = `${state.actions_in_round}/${state.num_players}`;

  const banner = document.getElementById('winner-banner');
  if (state.game_over) {
    banner.style.display = 'block';
    banner.innerText = state.winner;
  } else {
    banner.style.display = 'none';
  }

  const pArea = document.getElementById('players-area');
  const tSelect = document.getElementById('target-select');
  const prevTarget = tSelect.value;
  pArea.innerHTML = '';
  tSelect.innerHTML = '';

  state.players.forEach((p, idx) => {
    if (idx > 0) {
      tSelect.innerHTML += `<option value="${idx}">${p.name}</option>`;
    }
    const warn = p.eco < 5 ? '<span class="warn">⚠️ 生態未滿5分(淘汰危險)</span>' : '<span style="color:#27ae60;font-size:0.85em;">✅ 生態達標</span>';
    const tags = p.board.map(c => `<span class="tag">${c.name}</span>`).join('');
    pArea.innerHTML += `
      <div class="player-box ${p.is_ai ? 'ai' : ''}">
        <strong>${p.name}</strong> ${warn}
        <div class="score">
          <span class="eco-text">🌱 生態：${p.eco}</span> ｜
          <span class="cul-text">🏮 文化：${p.cul}</span> ｜
          <span>總分：${p.eco + p.cul}</span>
        </div>
        <div class="board-tags">已建設領地 (${p.board.length})：<br>${tags || '尚無建設'}</div>
      </div>`;
  });

  if (prevTarget && [...tSelect.options].some(o => o.value === prevTarget)) {
    tSelect.value = prevTarget;
  }

  const hArea = document.getElementById('hand-cards');
  hArea.innerHTML = '';
  const myHand = (state.players[0] && state.players[0].hand) ? state.players[0].hand : [];
  myHand.forEach((c, idx) => {
    let info = '';
    if (c.type === 'skill') {
      info = `<p style="color:#8e44ad;">⚡ 技能效果：${c.desc}</p>`;
    } else {
      const tagText = (c.tags && c.tags.length) ? c.tags.join('、') : '無';
      info = `
        <p>🌱 生態：<b>${c.eco >= 0 ? '+' + c.eco : c.eco}</b> ｜ 🏮 文化：<b>${c.cul >= 0 ? '+' + c.cul : c.cul}</b></p>
        <div style="font-size:0.82em;color:#666;">標籤：${tagText}</div>
      `;
    }
    hArea.innerHTML += `
      <div class="card ${c.type}" onclick="playCard(${idx})">
        <div>
          <h4>${c.name}</h4>
          ${info}
        </div>
        <small style="color:#888;margin-top:10px;">點擊打出此牌</small>
      </div>`;
  });

  const logBox = document.getElementById('game-logs');
  logBox.innerHTML = (state.logs || []).map(line => `<div>${line}</div>`).join('');
}

window.addEventListener('DOMContentLoaded', startGame);
</script>
</body>
</html>
"""


class GameRequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)

        if parsed.path == "/":
            content = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        elif parsed.path == "/api/start":
            num_players = int(params.get("players", ["2"])[0])
            state = setup_board(num_players)
            self._send_json(state)
        elif parsed.path == "/api/play":
            card_idx = int(params.get("card", ["0"])[0])
            target_idx = int(params.get("target", ["1"])[0])
            state = player_turn(card_idx, target_idx)
            self._send_json(state)
        else:
            self.send_response(404)
            self.end_headers()

    def _send_json(self, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format, *args):
        pass


def open_browser():
    webbrowser.open(f"http://localhost:{PORT}")


if __name__ == "__main__":
    setup_board(2)
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", PORT), GameRequestHandler) as httpd:
        print(f"《府城手札：山海交會》已啟動：http://localhost:{PORT}")
        print("按 Ctrl+C 可結束伺服器。")
        threading.Timer(0.8, open_browser).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n伺服器已關閉。")

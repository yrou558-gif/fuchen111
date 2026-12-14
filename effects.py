"""技能與事件效果（逐條對應原始 apply_skill / trigger_event）。"""


def _lose(p, k, n):
    p[k] = max(0, p[k] - n)


def apply_skill(s, me, card, t):
    """回傳 (附註, 被棄置的牌或 None)。t 為目標玩家 dict。"""
    sid, note, removed = card["id"], "", None
    if sid == 1: _lose(t, "eco", 3); me["cul"] += 2
    elif sid == 2: _lose(t, "eco", 2); _lose(t, "cul", 2)
    elif sid == 3: _lose(t, "eco", 4)
    elif sid == 4: _lose(t, "cul", 3); me["eco"] += 1
    elif sid == 5: t["eco"] = 0
    elif sid == 6: _lose(t, "cul", 3)
    elif sid == 7:
        n = min(2, t["cul"]); t["cul"] -= n; me["cul"] += n
    elif sid == 8:
        cc = [c for c in t["board"] if c["type"] == "cul"]
        if cc:
            removed = max(cc, key=lambda x: x["cul"])
            t["board"].remove(removed); _lose(t, "cul", removed["cul"])
            note = f"（迫使棄置了 {removed['name']}）"
    elif sid == 9:
        for p in s["players"]:
            if p["id"] != me["id"]: _lose(p, "eco", 2)
    elif sid == 10:
        if t["eco"] < 6:
            t["skip_turn"] = True
            note = f"（{t['name']} 生態低於6，下回合暫停一次！）"
        else:
            note = f"（但 {t['name']} 生態達標，稽查過關！）"
    return note, removed


def apply_event(s, ev):
    eid, ps = ev["id"], s["players"]
    for p in ps:
        tags = [t for c in p["board"] for t in c.get("tags", [])]
        n_eco = sum(1 for c in p["board"] if c["type"] == "eco")
        if eid == 1:
            if "黑面琵鷺" in tags or "濕地" in tags: p["eco"] += 2
            else: _lose(p, "eco", 1)
        elif eid == 2:
            if "水庫" not in tags and "保護區" not in tags: _lose(p, "eco", 2)
        elif eid == 3: p["cul"] += 2; _lose(p, "eco", 1)
        elif eid == 4:
            if p["eco"] < 7: _lose(p, "eco", 2)
        elif eid == 6:
            if p["eco"] < 7: _lose(p, "cul", 3)
        elif eid == 7:
            if "山林" in tags or "果園" in tags: p["eco"] += 2; p["cul"] += 1
        elif eid == 8:
            if "山林" not in tags: _lose(p, "eco", 1)
        elif eid == 9:
            p["cul"] += 1 + (1 if tags.count("古蹟") >= 2 else 0)
        elif eid == 11:
            if "廟會" in tags or "古蹟" in tags: p["cul"] += 3
            _lose(p, "eco", 1)
        elif eid == 12:
            if "老街" in tags: p["cul"] += 2
            else: _lose(p, "eco", 1)
        elif eid == 13:
            if "七股" in tags: p["eco"] += 3
        elif eid == 14:
            if "農場" in tags or "果園" in tags or any("水雉" in c["name"] for c in p["board"]):
                p["eco"] += 2; p["cul"] += 1
        elif eid == 15: _lose(p, "eco", n_eco)
        elif eid == 16:
            if tags.count("古蹟") + tags.count("博物館") >= 2:
                _lose(p, "cul", 2); p["next_cul_bonus"] = 2
        elif eid == 18:
            if "紅樹林" in tags: p["cul"] += 2; _lose(p, "eco", 2)
        elif eid == 19:
            p["cul"] += 2 + (1 if any(t in tags for t in ("小吃", "老街", "市區")) else 0)
        elif eid == 20:
            _lose(p, "eco", 1 if ("保護區" in tags or "水庫" in tags) else 2); _lose(p, "cul", 1)
        elif eid == 21:
            if p["eco"] >= 5: p["eco"] -= 1; p["cul"] += 2
    if eid == 4:
        max(ps, key=lambda x: sum(1 for c in x["board"] if "古蹟" in c.get("tags", []) or "廟會" in c.get("tags", [])))["cul"] += 3
    elif eid == 5:
        max(ps, key=lambda x: x["cul"])["cul"] += 2
        max(ps, key=lambda x: x["eco"])["eco"] += 2
    elif eid == 10:
        best = max(ps, key=lambda x: sum(1 for c in x["board"] if c["type"] == "eco"))
        for p in ps: p["eco"] += 3 if p is best else 1
    elif eid == 17:
        min(ps, key=lambda x: x["eco"])["eco"] += 3

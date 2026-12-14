"""卡牌資料：直接沿用原始檔 fucheng_game.py（單一資料來源，原檔保持不變）。"""
from fucheng_game import LANDSCAPE_CARDS, SKILL_CARDS, EVENT_CARDS  # noqa: F401


def catalog():
    return {
        "eco": [c for c in LANDSCAPE_CARDS if c["type"] == "eco"],
        "cul": [c for c in LANDSCAPE_CARDS if c["type"] == "cul"],
        "skill": SKILL_CARDS,
        "event": EVENT_CARDS,
    }

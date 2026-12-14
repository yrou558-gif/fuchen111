# 府城手札 山海交會（Flask + Three.js）

2～4 人回合制桌遊網頁版：建設台南地景、互相陷害、承受事件，並守住生態 5 分生死線。

## 專案結構
- `app.py`：Flask 主程式（`app`），JSON API：`/api/start`、`/api/play`、`/api/draw`、`/api/end`、`/api/ai`、`/api/cards`
- `game/cards.py`：卡牌資料（直接引用原始檔）｜`game/effects.py`：技能與事件效果｜`game/engine.py`：牌堆、回合、結算、勝負
- `fucheng_game.py`：**原始檔，保持不變**
- `static/`：`index.html`、`style.css`、`js/scene.js`（Three.js 程序化場景與特效）、`js/main.js`（介面與流程）

## Windows 本機啟動
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
用 Chrome 開 http://127.0.0.1:5000 。（Three.js 由 CDN 載入，需要網路。）

## 部署到 Render
- Build Command：`pip install -r requirements.txt`
- Start Command：`gunicorn app:app --workers 1 --threads 4`
- 遊戲狀態存在記憶體，**請維持 1 個 worker**；服務重啟後進行中的對局會消失。

## 玩法
每回合：① 選牌→「確認出牌」 ② 「抽牌」 ③ 「結束回合」。全員行動一圈後翻事件牌。
動畫播放期間操作按鈕自動鎖定。主牌堆抽光即結算，生態 < 5 者淘汰。

const $ = s => document.querySelector(s), sleep = ms => new Promise(r => setTimeout(r, ms));
const PC = ['#d9473b', '#3b78d9', '#e8b923', '#3fa34d'];
const WEATHER = { 1: 'birds', 2: 'dust', 3: 'fireworks', 4: 'fireworks', 5: 'lanterns', 6: 'dust', 7: 'lanterns', 8: 'rain', 9: 'lanterns', 10: 'birds', 11: 'fireworks', 12: 'lanterns', 13: 'birds', 14: 'birds', 15: 'storm', 16: 'dust', 17: 'lanterns', 18: 'rain', 19: 'lanterns', 20: 'storm', 21: 'fireworks' };
let gid, S, busy = false, sel = null, tgt = null, cfg = { n: 2, ai: true }, CAT = null;

async function api(path, body = {}) {
  const r = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ gid, ...body }) });
  const j = await r.json(); if (!r.ok) throw new Error(j.error || '伺服器錯誤'); return j;
}
const cur = () => S.players[S.turn], isAI = () => cur().is_ai;
function lock(b) { busy = b; document.body.classList.toggle('locked', b); buttons(); }
const sg = n => (n > 0 ? '+' : '') + n;

function render() {
  $('#round').textContent = S.round_count + 1; $('#deck').textContent = S.main_deck; $('#evdeck').textContent = S.event_deck;
  $('#left').innerHTML = $('#right').innerHTML = '';
  S.players.forEach((p, i) => {
    const d = document.createElement('div'); d.className = 'pp' + (i === S.turn && !S.game_over ? ' cur' : '') + (p.eco < 5 ? ' danger' : '');
    d.innerHTML = `<h4><span class="av" style="background:${PC[i]}">👷</span>${p.name}</h4>
      <div class="sc"><span class="s-c">文化 ${p.cul}</span><span class="s-e">生態 ${p.eco}</span><span class="s-t">總 ${p.eco + p.cul}</span></div>
      <div>${p.eco < 5 ? '<span class="warn">⚠ 生態低於 5（淘汰線）</span>' : '✅ 生態達標'}${p.skip_turn ? ' ⏸停工' : ''}</div><div class="tg">領地 ${p.board.length} 張</div>`;
    $(i % 2 ? '#right' : '#left').appendChild(d);
  });
  const me = cur(); $('#turnlab').textContent = S.game_over ? '遊戲結束' : `輪到：${me.name}　${{ play: '① 出牌', draw: '② 抽牌', end: '③ 結束回合' }[S.phase]}`;
  const hand = $('#hand'); hand.innerHTML = '';
  me.hand.forEach((c, i) => {
    const d = document.createElement('div');
    if (me.is_ai) { d.className = 'hc back'; d.textContent = '🂠'; }
    else { d.className = `hc ${c.type}` + (sel === i ? ' sel' : ''); d.innerHTML = cardHTML(c); d.onclick = () => { if (busy || S.phase !== 'play') return; sel = i; render(); }; }
    hand.appendChild(d);
  });
  const t = $('#targets'); t.innerHTML = '';
  const c = sel !== null && me.hand[sel];
  if (c && c.type === 'skill' && c.id !== 9) {
    const opp = S.players.filter(p => p.id !== me.id); if (!opp.some(p => p.id === tgt)) tgt = opp[0].id;
    t.append('指定目標：'); opp.forEach(p => { const b = document.createElement('button'); b.textContent = p.name; b.className = p.id === tgt ? 'on act' : 'act'; b.onclick = () => { tgt = p.id; render(); }; t.appendChild(b); });
  }
  $('#toast').textContent = S.logs[0]; Scene.setScores(S.players); buttons();
}
function cardHTML(c) {
  if (c.type === 'skill') return `<b>⚡ ${c.name}</b>${c.desc}`;
  return `<b>${c.name}</b>🌱 生態 ${sg(c.eco)}　🏮 文化 ${sg(c.cul)}<div class="tg">${(c.tags || []).join('、') || '應急卡'}</div>`;
}
function buttons() {
  const me = S && !S.game_over ? cur() : null, ok = me && !busy && !me.is_ai;
  $('#bPlay').disabled = !(ok && S.phase === 'play' && (sel !== null || me.skip_turn));
  $('#bPlay').textContent = ok && me.skip_turn && S.phase === 'play' ? '⏸ 停工中（跳過）' : '✅ 確認出牌';
  $('#bDraw').disabled = !(ok && S.phase === 'draw'); $('#bEnd').disabled = !(ok && S.phase === 'end');
}

async function floats(deltas) {
  for (const d of deltas) {
    if (d.cul) { Scene.floatText(d.pid, `${sg(d.cul)} 文化`, d.cul > 0 ? '#c2452d' : '#555'); await sleep(150); }
    if (d.eco) { Scene.floatText(d.pid, `${sg(d.eco)} 生態`, d.eco > 0 ? '#2f9e4f' : '#555'); await sleep(150); }
  }
  await sleep(800);
}
async function playSteps(steps) {
  for (const st of steps) {
    if (st.type === 'build') { await Scene.build(st.player, st.card); await floats(st.deltas); await Scene.overview(); }
    else if (st.type === 'skill') {
      if (st.removed) Scene.removeLandmark(st.removed_pid, st.removed);
      await Scene.attack(st.targets, st.deltas); await floats(st.deltas); await Scene.overview();
    }
    else if (st.type === 'skip') await Scene.shake(st.player);
    else if (st.type === 'draw') { $('#hand').style.transform = 'translateY(-10px)'; await sleep(300); $('#hand').style.transform = ''; }
    else if (st.type === 'event') {
      const e = $('#evcard'); $('#evn').textContent = '📜 ' + st.event.name; $('#evd').textContent = st.event.desc; e.className = 'show'; await sleep(60); e.classList.add('flip');
      await Scene.event(WEATHER[st.event.id] || 'lanterns'); await floats(st.deltas); e.className = ''; await Scene.overview();
    }
  }
}
async function step(path, body) {
  lock(true);
  try { const r = await api(path, body); S = r.state; await playSteps(r.steps); sel = null; render(); } catch (e) { alert(e.message); }
  lock(false);
}
async function afterTurn() {
  while (!S.game_over && isAI()) {
    lock(true); await sleep(700);
    try { const r = await api('/api/ai'); S = r.state; await playSteps(r.steps); sel = null; render(); } catch (e) { alert(e.message); break; }
  }
  lock(false); if (S.game_over) showResult();
}
$('#bPlay').onclick = () => step('/api/play', { card: sel ?? -1, target: tgt });
$('#bDraw').onclick = () => step('/api/draw');
$('#bEnd').onclick = async () => { await step('/api/end'); await afterTurn(); };

function showResult() {
  $('#rwin').textContent = S.winner;
  $('#rrank').innerHTML = S.result.map((r, i) => `<div><span>${i + 1}. ${r.name}</span><span>文化 ${r.cul} ＋ 生態 ${r.eco} ＝ ${r.total}</span>${r.eliminated ? '<span class="out">淘汰（生態&lt;5）</span>' : '<span>✔ 合格</span>'}</div>`).join('');
  $('#result').classList.add('show');
}
async function start() {
  $('#menu').classList.remove('show'); $('#result').classList.remove('show');
  const r = await fetch('/api/start', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(cfg) }).then(r => r.json());
  gid = r.gid; S = r.state; sel = null; tgt = null; Scene.setPlayers(S.players); lock(false); render();
}
$('#bStart').onclick = () => { cfg = { players: +$('#selN').value, ai: $('#chkAI').checked }; start(); };
$('#bAgain').onclick = start;
$('#bBack').onclick = $('#bMenu').onclick = () => { $('#result').classList.remove('show'); $('#menu').classList.add('show'); };

// 圖鑑與規則
const RULES = `<div class="txt"><b>目標</b>：遊戲結束時（主牌堆抽光）總分＝文化分＋生態分，<b>生態低於 5 分者失去奪冠資格</b>。<br>
<b>每回合</b>：①打出 1 張牌（地景放入領地，或使用技能）→ ②從主牌堆抽 1 張補回 3 張手牌 → ③結束回合。<br>
<b>事件</b>：每位玩家都行動完一圈後，翻開 1 張事件牌，所有玩家同步結算。<br>
<b>牌堆</b>：主牌堆 48 張（生態 19＋文化 19＋技能 10）、事件牌 21 張。<br>
<b>在地理由</b>：生態卡守護七股濕地、楠西山林與水庫；文化卡代表安平古堡、孔廟、鹽水蜂炮等府城記憶，但廟會、鞭炮與開發常讓生態付出代價——這就是「山海交會」的拉鋸。<br>
分數不會低於 0。操作中（動畫播放時）按鈕會自動鎖定。</div>`;
async function guide(tab) {
  CAT = CAT || await fetch('/api/cards').then(r => r.json()); const b = $('#gbody');
  if (tab === 'rules') b.innerHTML = RULES;
  else if (tab === 'logs') b.innerHTML = `<div class="txt">${S ? S.logs.map(l => `<div>${l}</div>`).join('') : '尚未開局'}</div>`;
  else b.innerHTML = CAT[tab].map(c => `<div class="gc ${tab === 'event' ? 'event' : c.type}">${tab === 'event' ? `<b>${c.name}</b>${c.desc}` : cardHTML(c)}</div>`).join('');
}
const openGuide = () => { $('#guide').classList.add('show'); guide('rules'); };
$('#bGuide').onclick = $('#bGuide2').onclick = openGuide; $('#bGClose').onclick = () => $('#guide').classList.remove('show');
document.querySelectorAll('.tabs [data-t]').forEach(b => b.onclick = () => guide(b.dataset.t));

Scene.init($('#c'), $('#fx'));

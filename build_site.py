#!/usr/bin/env python3
"""episodes.json から index.html を生成する。

使い方: python3 build_site.py
- episodes.json を編集したら、このスクリプトを実行すると index.html が再生成される。
- 公開中／公開予定の表示判定は、閲覧者のブラウザ側で「閲覧日」と各話の公開日を
  比較して行うため、予約分は公開日を過ぎると自動でリンク表示に切り替わる。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

TEMPLATE = r"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>世界クリーチャー図鑑 | 全300体のクリーチャー図鑑</title>
<meta name="description" content="YouTubeチャンネル「世界クリーチャー図鑑」の公式サイト。深海・古代・危険・UMA・伝説・オリジナルまで、本当にいる（かもしれない）生き物300体を毎日1本ずつ動画で紹介しています。">
<meta property="og:title" content="世界クリーチャー図鑑 | 全300体のクリーチャー図鑑">
<meta property="og:description" content="本当にいる生き物、300体。深海・古代・危険・UMA・伝説のクリーチャーを動画で紹介する図鑑サイト。">
<meta property="og:type" content="website">
<style>
  :root{
    --bg:#070b18; --bg2:#0d1430; --card:#111a38; --card2:#0b1128;
    --text:#eef1ff; --muted:#9aa7d0; --line:#26336b;
    --accent:#ffd23f; --accent2:#ff5e8a; --accent3:#37c8ff;
    --live:#2fe07c; --soon:#ffb02e; --making:#37c8ff; --planned:#5a6490;
  }
  *{box-sizing:border-box; margin:0; padding:0;}
  body{background:linear-gradient(180deg,var(--bg) 0%,var(--bg2) 60%,var(--bg) 100%);
    color:var(--text); font-family:"Hiragino Kaku Gothic ProN","Hiragino Sans",
    "Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif; line-height:1.6;
    overflow-x:hidden;}
  a{color:inherit;}
  header{padding:56px 20px 30px; text-align:center;
    background:radial-gradient(ellipse at 50% -20%, rgba(55,200,255,.18), transparent 60%),
               radial-gradient(ellipse at 85% 0%, rgba(255,94,138,.14), transparent 55%);}
  .logo{font-size:.85rem; letter-spacing:.35em; color:var(--accent3); font-weight:700;}
  h1{font-size:clamp(26px,8.4vw,64px); font-weight:900; letter-spacing:.02em; line-height:1.15; white-space:nowrap;
    background:linear-gradient(92deg,#ffd23f 5%,#ff8a3f 35%,#ff5e8a 65%,#b06bff 100%);
    -webkit-background-clip:text; background-clip:text; color:transparent;
    text-shadow:none; margin:.15em 0 .1em;}
  .catch{font-size:clamp(1.05rem,3.4vw,1.5rem); font-weight:800; letter-spacing:.06em;}
  .sub{color:var(--muted); font-size:.92rem; margin-top:.6em;}
  .cta{margin-top:22px; display:flex; gap:12px; justify-content:center; flex-wrap:wrap;}
  .btn{display:inline-block; padding:12px 26px; border-radius:999px; font-weight:800;
    text-decoration:none; font-size:.95rem; border:2px solid transparent;}
  .btn-sub{background:linear-gradient(92deg,#ff3b30,#ff5e8a); color:#fff;
    box-shadow:0 6px 24px rgba(255,60,90,.35);}
  .btn-list{background:transparent; color:var(--text); border-color:var(--line);}
  .btn-list:hover{border-color:var(--accent3);}
  .stats{display:flex; gap:14px; justify-content:center; flex-wrap:wrap; margin:30px auto 4px; max-width:720px; padding:0 16px;}
  .stat{background:rgba(17,26,56,.75); border:1px solid var(--line); border-radius:14px;
    padding:12px 22px; min-width:130px; text-align:center;}
  .stat .num{font-size:1.7rem; font-weight:900; line-height:1.1;}
  .stat .lbl{font-size:.78rem; color:var(--muted); letter-spacing:.12em;}
  .stat.live .num{color:var(--live);} .stat.soon .num{color:var(--soon);} .stat.all .num{color:var(--accent);}
  main{max-width:1180px; margin:0 auto; padding:26px 16px 70px;}
  .controls{position:sticky; top:0; z-index:10; padding:14px 0 10px;
    background:linear-gradient(180deg,var(--bg2) 75%,transparent);}
  .search{width:100%; padding:13px 18px; border-radius:12px; border:1px solid var(--line);
    background:var(--card2); color:var(--text); font-size:1rem; outline:none;}
  .search:focus{border-color:var(--accent3);}
  .chips{display:flex; gap:8px; flex-wrap:wrap; margin-top:12px;}
  .chip{padding:6px 15px; border-radius:999px; border:1px solid var(--line); cursor:pointer;
    background:var(--card2); color:var(--muted); font-size:.85rem; font-weight:700; user-select:none;}
  .chip.on{background:linear-gradient(92deg,#ffd23f,#ff8a3f); color:#241300; border-color:transparent;}
  .grid{display:grid; grid-template-columns:repeat(auto-fill,minmax(250px,1fr)); gap:16px; margin-top:18px;}
  .card{background:linear-gradient(180deg,var(--card),var(--card2)); border:1px solid var(--line);
    border-radius:16px; overflow:hidden; display:flex; flex-direction:column;
    text-decoration:none; transition:transform .15s, border-color .15s;}
  a.card:hover{transform:translateY(-3px); border-color:var(--accent3);}
  .thumb{aspect-ratio:16/9; background:#05070f; display:block; width:100%; object-fit:cover;}
  .thumb-ph{aspect-ratio:16/9; display:flex; align-items:center; justify-content:center;
    background:radial-gradient(ellipse at 50% 120%, rgba(55,200,255,.14), transparent 70%), #05070f;
    font-size:2.6rem; font-weight:900; color:#2a3a75; letter-spacing:.05em;}
  .body{padding:13px 15px 15px; display:flex; flex-direction:column; gap:6px; flex:1;}
  .no{font-size:.75rem; font-weight:800; letter-spacing:.18em; color:var(--accent3);}
  .name{font-size:1.12rem; font-weight:900; line-height:1.35;}
  .cat{display:inline-block; align-self:flex-start; font-size:.72rem; font-weight:700;
    color:var(--accent); border:1px solid rgba(255,210,63,.4); padding:1px 9px; border-radius:999px;}
  .hook{font-size:.85rem; color:var(--muted); flex:1;}
  .badges{display:flex; gap:6px; flex-wrap:wrap; margin-top:4px;}
  .badge{font-size:.72rem; font-weight:800; padding:3px 10px; border-radius:999px; letter-spacing:.04em;}
  .b-live{background:rgba(47,224,124,.16); color:var(--live); border:1px solid rgba(47,224,124,.5);}
  .b-soon{background:rgba(255,176,46,.14); color:var(--soon); border:1px solid rgba(255,176,46,.5);}
  .b-making{background:rgba(55,200,255,.13); color:var(--making); border:1px solid rgba(55,200,255,.5);}
  .b-planned{background:rgba(120,135,180,.12); color:#8494bd; border:1px solid rgba(120,135,180,.35);}
  .b-early{background:linear-gradient(92deg,#ffd23f,#ff5e8a); color:#1c0b14;}
  .card.planned{opacity:.62;}
  .empty{grid-column:1/-1; text-align:center; color:var(--muted); padding:44px 0;}
  footer{border-top:1px solid var(--line); padding:28px 16px 40px; text-align:center; color:var(--muted); font-size:.85rem;}
  footer a{color:var(--accent3); text-decoration:none;}
  footer .links{display:flex; gap:22px; justify-content:center; flex-wrap:wrap; margin-bottom:10px;}
  @media (max-width:640px){
    header{padding:40px 16px 24px;}
    .logo{font-size:.78rem; letter-spacing:.28em;}
    .catch{white-space:nowrap; font-size:clamp(1rem,4.8vw,1.5rem);}
    .sub{text-align:left; font-size:15px; line-height:1.9;}
    .cta{gap:10px;}
    .btn{padding:11px 20px; font-size:.9rem;}
    .stats{flex-wrap:nowrap; gap:8px; padding:0 4px;}
    .stat{flex:1 1 0; min-width:0; padding:10px 4px; border-radius:12px;}
    .stat .num{font-size:clamp(1.05rem,5.4vw,1.7rem); white-space:nowrap;}
    .stat .lbl{font-size:11px; white-space:nowrap; letter-spacing:.05em;}
    main{padding:20px 12px 56px;}
    .chip{padding:5px 11px; font-size:.8rem;}
    .grid{grid-template-columns:repeat(2,1fr); gap:10px;}
    .thumb-ph{font-size:1.7rem;}
    .body{padding:10px 11px 12px; gap:5px;}
    .name{font-size:.98rem;}
    .hook{font-size:.78rem;}
    .badge{font-size:.66rem; padding:2px 8px;}
  }
</style>
</head>
<body>
<header>
  <div class="logo">WORLD CREATURE ZUKAN</div>
  <h1>世界クリーチャー図鑑</h1>
  <p class="catch">本当にいる生き物、300体。</p>
  <p class="sub">深海・古代・危険・UMA・伝説――名前は知っているのに、実像は知らない生き物たちを、毎日1本ずつ動画で解き明かす図鑑チャンネルの公式サイトです。</p>
  <div class="cta">
    <a class="btn btn-sub" href="https://www.youtube.com/@world_creature_zukan?sub_confirmation=1" target="_blank" rel="noopener">▶ チャンネル登録</a>
    <a class="btn btn-list" href="https://www.youtube.com/playlist?list=PLOZLUPs_fgis" target="_blank" rel="noopener">本編プレイリスト</a>
  </div>
  <div class="stats">
    <div class="stat live"><div class="num" id="stLive">-</div><div class="lbl">公開中</div></div>
    <div class="stat soon"><div class="num" id="stSoon">-</div><div class="lbl">公開予定</div></div>
    <div class="stat all"><div class="num" id="stAll">300</div><div class="lbl">全クリーチャー</div></div>
  </div>
</header>
<main>
  <div class="controls">
    <input class="search" id="q" type="search" placeholder="名前で検索（例：メガロドン、トラ、クラーケン）" aria-label="名前で検索">
    <div class="chips" id="chips"></div>
  </div>
  <div class="grid" id="grid"></div>
</main>
<footer>
  <div class="links">
    <a href="https://www.youtube.com/@world_creature_zukan" target="_blank" rel="noopener">YouTubeチャンネル</a>
    <a href="https://www.youtube.com/playlist?list=PLOZLUPs_fgis" target="_blank" rel="noopener">本編プレイリスト</a>
    <a href="privacy.html">プライバシーポリシー</a>
  </div>
  <div>© 世界クリーチャー図鑑</div>
</footer>
<script>
const EPISODES = __DATA__;
const CHIP_KEYS = ["実在","古代","深海","危険","身近な危険","身近","UMA","伝説","オリジナル","偉人","絶滅","特例"];
const pad = n => String(n).padStart(2, "0");
const now = new Date();
const todayStr = now.getFullYear() + "-" + pad(now.getMonth() + 1) + "-" + pad(now.getDate());

function eff(e){
  if (e.youtube_url && (e.status === "published" || (e.date && e.date <= todayStr))) return "live";
  if (e.status === "in_production") return "making";
  if (e.status === "scheduled") return "soon";
  return "planned";
}
function catKeys(cat){ return CHIP_KEYS.filter(k => cat === k || cat.startsWith(k + "・") || cat.includes("・" + k)); }
function fmtDate(d){ if(!d) return ""; const p = d.split("-"); return Number(p[1]) + "月" + Number(p[2]) + "日"; }
function ytId(url){ return url ? url.split("/").pop() : ""; }
function esc(s){ return String(s||"").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }

let curChip = "すべて";
let curQuery = "";

function renderChips(){
  const wrap = document.getElementById("chips");
  const keys = CHIP_KEYS.filter(k => EPISODES.some(e => catKeys(e.category).includes(k)));
  wrap.innerHTML = "";
  ["すべて", ...keys].forEach(k => {
    const el = document.createElement("span");
    el.className = "chip" + (k === curChip ? " on" : "");
    el.textContent = k;
    el.onclick = () => { curChip = k; renderChips(); render(); };
    wrap.appendChild(el);
  });
}

function render(){
  const grid = document.getElementById("grid");
  const list = EPISODES.filter(e =>
    (curChip === "すべて" || catKeys(e.category).includes(curChip)) &&
    (!curQuery || e.name.includes(curQuery))
  );
  if (!list.length){
    grid.innerHTML = '<div class="empty">見つかりませんでした。別の名前や分類で探してみてください。</div>';
    return;
  }
  grid.innerHTML = list.map(e => {
    const st = eff(e);
    const no = "No." + String(e.no).padStart(3, "0");
    let badge = "";
    if (st === "live") badge = '<span class="badge b-live">公開中</span>';
    else if (st === "soon") badge = '<span class="badge b-soon">' + fmtDate(e.date) + ' 18:00公開予定</span>';
    else if (st === "making") badge = '<span class="badge b-making">制作中' + (e.date ? "・" + fmtDate(e.date) + "公開予定" : "") + '</span>';
    else badge = '<span class="badge b-planned">制作予定</span>';
    if (e.no === 298) badge += '<span class="badge b-early">先行公開</span>';
    const media = st === "live"
      ? '<img class="thumb" loading="lazy" src="https://i.ytimg.com/vi/' + ytId(e.youtube_url) + '/hqdefault.jpg" alt="' + esc(e.name) + '">'
      : '<div class="thumb-ph">' + String(e.no).padStart(3, "0") + '</div>';
    const inner = media +
      '<div class="body"><div class="no">' + no + '</div>' +
      '<div class="name">' + esc(e.name) + '</div>' +
      '<span class="cat">' + esc(e.category) + '</span>' +
      (e.hook ? '<p class="hook">' + esc(e.hook) + '</p>' : '<p class="hook"></p>') +
      '<div class="badges">' + badge + '</div></div>';
    return st === "live"
      ? '<a class="card" href="' + e.youtube_url + '" target="_blank" rel="noopener">' + inner + '</a>'
      : '<div class="card' + (st === "planned" ? " planned" : "") + '">' + inner + '</div>';
  }).join("");
}

function renderStats(){
  let live = 0, soon = 0;
  EPISODES.forEach(e => { const s = eff(e); if (s === "live") live++; else if (s === "soon" || s === "making") soon++; });
  document.getElementById("stLive").textContent = live + "体";
  document.getElementById("stSoon").textContent = soon + "体";
  document.getElementById("stAll").textContent = EPISODES.length + "体";
}

document.getElementById("q").addEventListener("input", ev => { curQuery = ev.target.value.trim(); render(); });
renderChips(); renderStats(); render();
</script>
</body>
</html>
"""


def main():
    with open(os.path.join(HERE, "episodes.json"), encoding="utf-8") as f:
        episodes = json.load(f)
    html = TEMPLATE.replace("__DATA__", json.dumps(episodes, ensure_ascii=False))
    out = os.path.join(HERE, "index.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"generated {out} ({len(html)} bytes, {len(episodes)} episodes)")


if __name__ == "__main__":
    main()

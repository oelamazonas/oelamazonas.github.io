#!/usr/bin/env python3
"""episodes.json から index.html を生成する。

使い方: python3 build_site.py
- episodes.json を編集したら、このスクリプトを実行すると index.html が再生成される。
- 公開中／公開予定の表示判定は、閲覧者のブラウザ側で「閲覧日」と各話の公開日を
  比較して行うため、予約分は公開日を過ぎると自動でリンク表示に切り替わる。

ネタバレ防止（2026-12-01 追加仕様・範囲明確化済み）:
- 原則は「公開中（eff() が live）だけ本名表示、それ以外は全てマスク」。
  公開予定・制作中・制作予定・日付未定を含め、未公開は一律マスク側に倒す。
- マスク中は名前を「？？？」にし、フック文はティーザー文に差し替え、
  サムネイル枠も「？？？」表示にする。No.・公開日・バッジ・分類は表示する。
- マスク判定は閲覧日ベース（公開日を過ぎれば自動で本名＋サムネ＋リンク表示）。
- 検索は公開中以外の名前を対象外にする（本名で検索してもヒットしない）。

デザイン（2026-12-01 リニューアル）:
  80年代アメリカ映画ポスター×アメコミ。深海の紺黒に黄・赤・シアンのポップ3色、
  ロゴ風タイトル（金属グラデーション＋太い縁取り＋ハードシャドウ）、
  サンバースト＋ハーフトーン、太枠＋ベタ影のカード、傾けたステッカー風No.バッジ。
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
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@700;800&family=Zen+Kaku+Gothic+New:wght@700;900&display=swap" rel="stylesheet">
<style>
  :root{
    --bg:#04060f; --bg2:#081026; --panel:#0d173a; --panel2:#080f26;
    --text:#f2f0e6; --muted:#a9b2cf; --line2:#2c3d78;
    --yellow:#ffd23f; --red:#ff4136; --cyan:#2fc4ff;
    --live:#2fe07c; --soon:#ffb02e; --making:#2fc4ff; --planned:#6b7699;
    --display:"Zen Kaku Gothic New","Hiragino Kaku Gothic ProN","Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif;
    --pop:"M PLUS Rounded 1c","Hiragino Maru Gothic ProN","Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif;
  }
  *{box-sizing:border-box; margin:0; padding:0;}
  body{
    background:
      radial-gradient(rgba(130,160,255,.07) 1.2px, transparent 1.4px),
      linear-gradient(180deg,var(--bg) 0%,var(--bg2) 55%,var(--bg) 100%);
    background-size:22px 22px, 100% 100%;
    color:var(--text); font-family:"Hiragino Kaku Gothic ProN","Hiragino Sans",
    "Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif; line-height:1.6;
    overflow-x:hidden;}
  a{color:inherit;}
  ::selection{background:var(--yellow); color:#191100;}

  /* ===== ヒーロー：映画ポスター ===== */
  header{position:relative; overflow:hidden; padding:54px 20px 40px; text-align:center;
    background:
      repeating-conic-gradient(from -90deg at 50% -12%, rgba(255,210,63,.07) 0deg 6deg, transparent 6deg 13deg),
      radial-gradient(ellipse at 50% -10%, rgba(47,196,255,.20), transparent 55%),
      radial-gradient(ellipse at 88% 0%, rgba(255,65,54,.13), transparent 50%),
      linear-gradient(180deg,#0a1434 0%, #050914 88%);
    border-bottom:6px solid #000;}
  header::after{content:""; position:absolute; left:0; right:0; bottom:0; height:10px;
    background:repeating-linear-gradient(45deg,var(--yellow) 0 18px,#07070a 18px 36px);}
  .logo{display:inline-block; font-family:var(--pop); font-size:.85rem; font-weight:800;
    letter-spacing:.32em; color:#fff; background:linear-gradient(180deg,#ff5a3c,#e8232a);
    border:3px solid #000; border-radius:8px; box-shadow:5px 5px 0 #000;
    padding:6px 16px 6px 20px; transform:rotate(-2.5deg);}
  h1{font-family:var(--display); font-size:clamp(26px,8.4vw,72px); font-weight:900;
    letter-spacing:.02em; line-height:1.18; white-space:nowrap; margin:.28em 0 .12em;
    background:linear-gradient(180deg,#fff8d0 0%,#ffd23f 34%,#ff9a1f 62%,#ff5e1a 88%,#e83a12 100%);
    -webkit-background-clip:text; background-clip:text; color:transparent;
    -webkit-text-stroke:2px #140a00;
    filter:drop-shadow(4px 4px 0 rgba(0,0,0,.92)) drop-shadow(11px 11px 0 rgba(255,65,54,.38));}
  .catch{font-family:var(--display); font-size:clamp(1.05rem,3.4vw,1.55rem); font-weight:900;
    letter-spacing:.05em; color:#fff; -webkit-text-stroke:1.2px rgba(0,0,0,.9);
    text-shadow:3px 3px 0 #000;}
  .catch .n300{color:var(--yellow); font-size:1.32em; -webkit-text-stroke:1.2px #000;
    text-shadow:4px 4px 0 #000;}
  .sub{color:var(--muted); font-size:.92rem; margin:.7em auto 0; max-width:660px;}
  .cta{margin-top:24px; display:flex; gap:14px; justify-content:center; flex-wrap:wrap;}
  .btn{display:inline-block; font-family:var(--pop); padding:12px 26px; border-radius:12px;
    font-weight:800; text-decoration:none; font-size:.95rem; border:3px solid #000;
    box-shadow:6px 6px 0 rgba(0,0,0,.65); transition:transform .12s, box-shadow .12s;}
  .btn:active{transform:translate(3px,3px); box-shadow:3px 3px 0 rgba(0,0,0,.65);}
  .btn-sub{background:linear-gradient(180deg,#ff5a3c,#e8232a); color:#fff; transform:rotate(-1.2deg);}
  .btn-sub:hover{transform:rotate(0deg) translateY(-2px);}
  .btn-list{background:#0d173a; color:var(--cyan); border-color:var(--cyan);
    box-shadow:6px 6px 0 rgba(0,0,0,.65);}
  .btn-list:hover{color:#fff;}

  /* ===== 統計：能力値パネル ===== */
  .stats{display:grid; grid-template-columns:repeat(3,1fr); gap:16px;
    max-width:780px; margin:36px auto 8px; padding:0 16px;}
  .stat{background:linear-gradient(180deg,#14235c,#0a1230); border:3px solid #000;
    border-top:9px solid var(--cyan); border-radius:10px; box-shadow:8px 8px 0 rgba(0,0,0,.6);
    padding:16px 10px 14px; text-align:center;}
  .stat.live{border-top-color:var(--live);}
  .stat.soon{border-top-color:var(--soon);}
  .stat .num{font-family:var(--display); font-size:clamp(1.8rem,5.6vw,2.9rem); font-weight:900;
    line-height:1.1; text-shadow:3px 3px 0 rgba(0,0,0,.65); white-space:nowrap;}
  .stat.live .num{color:var(--live);} .stat.soon .num{color:var(--soon);}
  .stat .lbl{font-family:var(--pop); font-size:.8rem; font-weight:800; color:var(--text);
    letter-spacing:.16em; margin-top:3px; white-space:nowrap;}
  .stat.all{border:3px solid var(--yellow); border-top:9px solid var(--red);
    background:linear-gradient(180deg,#42101c,#0d1030);
    transform:rotate(-1.6deg) scale(1.05); z-index:1;}
  .stat.all .num{font-size:clamp(2.3rem,7.2vw,3.7rem); color:var(--yellow);
    text-shadow:4px 4px 0 #000;}

  /* ===== 検索・絞り込み ===== */
  main{max-width:1180px; margin:0 auto; padding:26px 16px 70px;}
  .controls{position:sticky; top:0; z-index:10; padding:14px 0 12px;
    background:linear-gradient(180deg,#050914 78%,transparent);}
  .search{width:100%; padding:13px 18px; border-radius:10px; border:3px solid var(--line2);
    box-shadow:6px 6px 0 rgba(0,0,0,.5); background:var(--panel2); color:var(--text);
    font-size:1rem; outline:none;}
  .search:focus{border-color:var(--yellow);}
  .search::placeholder{color:#7787b3;}
  .chips{display:flex; gap:9px; flex-wrap:wrap; margin-top:14px;}
  .chip{font-family:var(--pop); padding:6px 15px; border-radius:8px; border:2.5px solid var(--line2);
    box-shadow:3px 3px 0 rgba(0,0,0,.5); cursor:pointer; background:var(--panel2);
    color:var(--muted); font-size:.85rem; font-weight:800; user-select:none;
    transition:transform .1s;}
  .chip:hover{transform:translateY(-1px); color:var(--text);}
  .chip.on{background:var(--yellow); color:#191100; border-color:#000; box-shadow:3px 3px 0 #000;}

  /* ===== カード：コミックパネル ===== */
  .grid{display:grid; grid-template-columns:repeat(auto-fill,minmax(250px,1fr)); gap:18px; margin-top:20px;}
  .card{background:linear-gradient(180deg,var(--panel),var(--panel2));
    border:3px solid var(--line2); border-radius:12px; overflow:hidden;
    box-shadow:6px 6px 0 rgba(0,0,0,.55); display:flex; flex-direction:column;
    text-decoration:none; transition:transform .15s, box-shadow .15s, border-color .15s;}
  a.card:hover{transform:translate(-2px,-4px); box-shadow:11px 13px 0 rgba(0,0,0,.55);
    border-color:var(--yellow);}
  .media{position:relative; display:block;}
  .thumb{aspect-ratio:16/9; background:#05070f; display:block; width:100%; object-fit:cover;}
  .thumb-ph{aspect-ratio:16/9; display:flex; align-items:center; justify-content:center;
    background:
      radial-gradient(rgba(47,196,255,.16) 1.6px, transparent 1.8px),
      radial-gradient(ellipse at 50% 120%, rgba(47,196,255,.18), transparent 70%), #060b1e;
    background-size:15px 15px, 100% 100%;
    font-family:var(--display); font-size:3rem; font-weight:900; letter-spacing:.05em;
    color:transparent; -webkit-text-stroke:2px #3d5a94;}
  .thumb-ph.q{font-size:2.1rem; letter-spacing:.12em; -webkit-text-stroke:2px var(--yellow);}
  .sticker{position:absolute; top:10px; left:10px; z-index:2; font-family:var(--pop);
    font-size:.78rem; font-weight:800; letter-spacing:.08em; color:#191100;
    background:var(--yellow); border:2.5px solid #000; border-radius:6px;
    box-shadow:3px 3px 0 #000; padding:3px 10px; transform:rotate(-5deg);}
  .card:nth-child(even) .sticker{transform:rotate(3.5deg); background:var(--cyan);}
  .card:nth-child(3n) .sticker{background:var(--red); color:#fff;}
  .body{padding:13px 15px 15px; display:flex; flex-direction:column; gap:6px; flex:1;}
  .name{font-size:1.12rem; font-weight:900; line-height:1.35;}
  .cat{display:inline-block; align-self:flex-start; font-size:.72rem; font-weight:800;
    color:var(--yellow); border:2px solid rgba(255,210,63,.55); padding:1px 9px; border-radius:6px;}
  .hook{font-size:.85rem; color:var(--muted); flex:1;}
  .badges{display:flex; gap:6px; flex-wrap:wrap; margin-top:4px;}
  .badge{font-family:var(--pop); font-size:.72rem; font-weight:800; padding:3px 10px;
    border-radius:6px; letter-spacing:.04em; border:2px solid #000; box-shadow:2px 2px 0 #000;}
  .b-live{background:var(--live); color:#04140a;}
  .b-soon{background:var(--soon); color:#1d1200;}
  .b-making{background:var(--making); color:#03141d;}
  .b-planned{background:#39466e; color:#cfd8f5; border-color:#101736; box-shadow:2px 2px 0 rgba(0,0,0,.6);}
  .b-early{background:var(--red); color:#fff; transform:rotate(-2deg);}
  .card.planned{opacity:.6;}
  .empty{grid-column:1/-1; text-align:center; color:var(--muted); padding:44px 0;}

  footer{border-top:4px solid var(--yellow); background:#05070f;
    padding:28px 16px 40px; text-align:center; color:var(--muted); font-size:.85rem;}
  footer a{color:var(--cyan); text-decoration:none; font-weight:700;}
  footer .links{display:flex; gap:22px; justify-content:center; flex-wrap:wrap; margin-bottom:10px;}

  @media (max-width:640px){
    header{padding:40px 16px 30px;}
    .logo{font-size:.72rem; letter-spacing:.22em; padding:5px 12px 5px 15px;}
    h1{font-size:clamp(25px,8.4vw,72px); -webkit-text-stroke:1.5px #140a00;
      filter:drop-shadow(3px 3px 0 rgba(0,0,0,.92)) drop-shadow(7px 7px 0 rgba(255,65,54,.38));}
    .catch{white-space:nowrap; font-size:clamp(.95rem,4.6vw,1.55rem);}
    .sub{text-align:left; font-size:15px; line-height:1.9;}
    .cta{gap:10px;}
    .btn{padding:11px 20px; font-size:.9rem;}
    .stats{gap:8px; padding:0 4px; margin-top:28px;}
    .stat{min-width:0; padding:11px 4px 10px; border-top-width:7px; box-shadow:5px 5px 0 rgba(0,0,0,.6);}
    .stat .num{font-size:clamp(1.25rem,6vw,2.9rem);}
    .stat.all{border-top-width:7px;}
    .stat.all .num{font-size:clamp(1.6rem,7.6vw,3.7rem);}
    .stat .lbl{font-size:11px; letter-spacing:.06em;}
    main{padding:20px 12px 56px;}
    .chip{padding:5px 11px; font-size:.8rem;}
    .grid{grid-template-columns:repeat(2,1fr); gap:11px;}
    .thumb-ph{font-size:1.9rem; -webkit-text-stroke:1.5px #3d5a94;}
    .thumb-ph.q{font-size:1.35rem; -webkit-text-stroke:1.5px var(--yellow);}
    .sticker{font-size:.68rem; padding:2px 8px; top:8px; left:8px;}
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
  <p class="catch">本当にいる生き物、<span class="n300">300体</span>。</p>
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
  const list = EPISODES.filter(e => {
    if (!(curChip === "すべて" || catKeys(e.category).includes(curChip))) return false;
    if (!curQuery) return true;
    const s = eff(e);
    if (s !== "live") return false; /* 公開中以外はネタバレ防止のため名前を検索対象外にする */
    return e.name.includes(curQuery);
  });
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
    const masked = (st !== "live"); /* 公開中以外は全てネタバレ防止マスク（デフォルトはマスク側） */
    const media = st === "live"
      ? '<img class="thumb" loading="lazy" src="https://i.ytimg.com/vi/' + ytId(e.youtube_url) + '/hqdefault.jpg" alt="' + esc(e.name) + '">'
      : '<div class="thumb-ph' + (masked ? ' q' : '') + '">' + (masked ? '？？？' : String(e.no).padStart(3, "0")) + '</div>';
    const dispName = masked ? '？？？' : esc(e.name);
    const dispHook = masked ? 'その正体は、公開日の18:00に明かされる――乞うご期待！' : (e.hook ? esc(e.hook) : '');
    const inner = '<div class="media">' + media + '<div class="sticker">' + no + '</div></div>' +
      '<div class="body">' +
      '<div class="name">' + dispName + '</div>' +
      '<span class="cat">' + esc(e.category) + '</span>' +
      '<p class="hook">' + dispHook + '</p>' +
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

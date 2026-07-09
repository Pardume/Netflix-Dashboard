"""Build self-contained interactive dashboard.html (Plotly.js + vanilla JS filters)."""
import json
import pandas as pd

df = pd.read_csv("data/netflix_cleaned.csv")
df["genres"] = df["listed_in"].str.split(", ")

genre_list = sorted({g.strip() for gs in df["genres"] for g in gs})
gidx = {g: i for i, g in enumerate(genre_list)}
country_list = sorted(df["main_country"].fillna("Unknown").unique())
cidx = {c: i for i, c in enumerate(country_list)}
rating_list = sorted(df["rating"].unique())
ridx = {r: i for i, r in enumerate(rating_list)}

records = [
    [
        1 if t == "TV Show" else 0,
        int(ry), int(ya) if pd.notna(ya) else None,
        ridx[r], int(d),
        cidx.get(mc if pd.notna(mc) else "Unknown", 0),
        [gidx[g.strip()] for g in gs],
        ttl,
    ]
    for t, ry, ya, r, d, mc, gs, ttl in zip(
        df["type"], df["release_year"], df["year_added"], df["rating"],
        df["duration_int"], df["main_country"], df["genres"], df["title"])
]

data = {"genres": genre_list, "countries": country_list, "ratings": rating_list,
        "rows": records}

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Netflix Content Analytics Dashboard</title>
<script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
<style>
  :root { --red:#E50914; --dark:#141414; --card:#1f1f1f; --txt:#f5f5f1; --mut:#9c9c9c; }
  * { box-sizing:border-box; margin:0; }
  body { background:var(--dark); color:var(--txt); font-family:'Segoe UI',Helvetica,Arial,sans-serif; }
  header { padding:18px 28px; display:flex; align-items:baseline; gap:14px; border-bottom:1px solid #2c2c2c; }
  header h1 { color:var(--red); font-size:26px; letter-spacing:1px; }
  header span { color:var(--mut); font-size:13px; }
  nav { display:flex; gap:4px; padding:0 28px; border-bottom:1px solid #2c2c2c; }
  nav button { background:none; border:none; color:var(--mut); padding:12px 18px; font-size:14px; cursor:pointer; border-bottom:3px solid transparent; }
  nav button.active { color:var(--txt); border-bottom-color:var(--red); }
  .filters { display:flex; flex-wrap:wrap; gap:16px; padding:14px 28px; background:#181818; align-items:center; }
  .filters label { font-size:12px; color:var(--mut); display:block; margin-bottom:3px; }
  select, input[type=range] { background:var(--card); color:var(--txt); border:1px solid #333; border-radius:4px; padding:6px; font-size:13px; }
  .kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:14px; padding:18px 28px; }
  .kpi { background:var(--card); border-radius:8px; padding:14px 18px; border-left:4px solid var(--red); }
  .kpi .v { font-size:26px; font-weight:700; }
  .kpi .l { font-size:12px; color:var(--mut); margin-top:2px; }
  .grid { display:grid; grid-template-columns:1fr 1fr; gap:14px; padding:0 28px 28px; }
  .chart { background:var(--card); border-radius:8px; padding:6px; min-height:360px; }
  .chart.wide { grid-column:1 / -1; }
  .hint { padding:0 28px 10px; color:var(--mut); font-size:12px; }
  .page { display:none; } .page.active { display:block; }
  #drill { padding:0 28px 24px; font-size:13px; color:var(--mut); }
  #drill table { width:100%; border-collapse:collapse; margin-top:6px; }
  #drill td, #drill th { padding:4px 8px; border-bottom:1px solid #2a2a2a; text-align:left; color:var(--txt); }
  button.clear { background:var(--red); color:#fff; border:none; border-radius:4px; padding:7px 14px; cursor:pointer; }
</style>
</head>
<body>
<header><h1>NETFLIX</h1><span>Content Analytics Dashboard &mdash; data through Jan 2020</span></header>
<nav>
  <button class="active" data-p="overview">Overview</button>
  <button data-p="genres">Genres</button>
  <button data-p="geo">Geography</button>
  <button data-p="dur">Duration &amp; Ratings</button>
</nav>
<div class="filters">
  <div><label>Type</label><select id="fType"><option value="">All</option><option>Movie</option><option>TV Show</option></select></div>
  <div><label>Genre</label><select id="fGenre"><option value="">All</option></select></div>
  <div><label>Release year ≥ <b id="y1l"></b></label><input type="range" id="fY1"></div>
  <div><label>Release year ≤ <b id="y2l"></b></label><input type="range" id="fY2"></div>
  <div><label>&nbsp;</label><button class="clear" onclick="resetF()">Reset filters</button></div>
</div>
<div class="kpis">
  <div class="kpi"><div class="v" id="kTotal"></div><div class="l">Titles</div></div>
  <div class="kpi"><div class="v" id="kMov"></div><div class="l">Movies</div></div>
  <div class="kpi"><div class="v" id="kTv"></div><div class="l">TV Shows</div></div>
  <div class="kpi"><div class="v" id="kDur"></div><div class="l">Median movie length</div></div>
  <div class="kpi"><div class="v" id="kCtry"></div><div class="l">Countries</div></div>
  <div class="kpi"><div class="v" id="kMa"></div><div class="l">TV-MA share</div></div>
</div>
<div class="hint">Click a bar in any genre / country / rating chart to drill down to matching titles below.</div>

<div id="overview" class="page active"><div class="grid">
  <div class="chart" id="cPie"></div><div class="chart" id="cAdd"></div>
  <div class="chart wide" id="cRel"></div>
</div></div>
<div id="genres" class="page"><div class="grid">
  <div class="chart wide" id="cGen"></div><div class="chart wide" id="cHeat"></div>
</div></div>
<div id="geo" class="page"><div class="grid">
  <div class="chart wide" id="cCtry"></div>
</div></div>
<div id="dur" class="page"><div class="grid">
  <div class="chart" id="cHist"></div><div class="chart" id="cSea"></div>
  <div class="chart" id="cRat"></div><div class="chart" id="cBox"></div>
</div></div>
<div id="drill"></div>

<script>
const D = __DATA__;
const R = D.rows; // [isTV, relYear, yearAdded, ratingIdx, dur, countryIdx, [genreIdx], title]
const RED="#E50914", GREY="#564d4d";
const L = {paper_bgcolor:"#1f1f1f", plot_bgcolor:"#1f1f1f", font:{color:"#f5f5f1",size:12},
           margin:{t:48,l:60,r:20,b:60}, xaxis:{gridcolor:"#333"}, yaxis:{gridcolor:"#333"}};
const yrs = R.map(r=>r[1]), yMin=Math.min(...yrs), yMax=Math.max(...yrs);
let drill = null; // {kind, value}

const gSel = document.getElementById("fGenre");
D.genres.forEach((g,i)=>{ const o=document.createElement("option"); o.value=i; o.textContent=g; gSel.appendChild(o); });
const y1=document.getElementById("fY1"), y2=document.getElementById("fY2");
y1.min=y2.min=yMin; y1.max=y2.max=yMax; y1.value=yMin; y2.value=yMax;

function filt(){
  const t=document.getElementById("fType").value, g=gSel.value,
        a=+y1.value, b=+y2.value;
  return R.filter(r =>
    (t==="" || (t==="TV Show")===(r[0]===1)) &&
    (g==="" || r[6].includes(+g)) &&
    r[1]>=a && r[1]<=b);
}
const fmt = n => n.toLocaleString();
const median = a => { if(!a.length) return 0; a=[...a].sort((x,y)=>x-y); return a[Math.floor(a.length/2)]; };

function counts(rows, key){ const m=new Map(); rows.forEach(r=>{ const k=key(r); m.set(k,(m.get(k)||0)+1); }); return m; }
function topN(map, n){ return [...map.entries()].sort((a,b)=>b[1]-a[1]).slice(0,n); }

function render(){
  const F = filt();
  const mov=F.filter(r=>r[0]===0), tv=F.filter(r=>r[0]===1);
  document.getElementById("kTotal").textContent=fmt(F.length);
  document.getElementById("kMov").textContent=fmt(mov.length);
  document.getElementById("kTv").textContent=fmt(tv.length);
  document.getElementById("kDur").textContent=median(mov.map(r=>r[4]))+" min";
  document.getElementById("kCtry").textContent=new Set(F.map(r=>r[5])).size;
  document.getElementById("kMa").textContent=F.length? (100*F.filter(r=>D.ratings[r[3]]==="TV-MA").length/F.length).toFixed(1)+"%" : "–";

  Plotly.react("cPie", [{type:"pie", labels:["Movie","TV Show"],
    values:[mov.length, tv.length], marker:{colors:[RED,GREY]}, hole:.45}],
    {...L, title:"Content by Type"});

  const add = counts(F.filter(r=>r[2]), r=>r[2]);
  const ay=[...add.keys()].sort();
  Plotly.react("cAdd", [{x:ay, y:ay.map(k=>add.get(k)), type:"scatter", mode:"lines+markers", line:{color:RED,width:3}}],
    {...L, title:"Titles Added to Netflix by Year"});

  const rel=counts(F.filter(r=>r[1]>=1990), r=>r[1]); const ry=[...rel.keys()].sort();
  Plotly.react("cRel", [{x:ry, y:ry.map(k=>rel.get(k)), type:"scatter", fill:"tozeroy", line:{color:RED}}],
    {...L, title:"Titles by Release Year (1990+)"});

  const gm=new Map(); F.forEach(r=>r[6].forEach(g=>gm.set(g,(gm.get(g)||0)+1)));
  const g15=topN(gm,15).reverse();
  Plotly.react("cGen", [{y:g15.map(e=>D.genres[e[0]]), x:g15.map(e=>e[1]), type:"bar", orientation:"h", marker:{color:RED}}],
    {...L, title:"Top 15 Genres (click to drill down)", margin:{...L.margin,l:200}, height:480});

  const tg=topN(gm,10).map(e=>e[0]);
  const z=tg.map(a=>tg.map(b=>{ if(a===b) return 0;
    return F.filter(r=>r[6].includes(a)&&r[6].includes(b)).length; }));
  Plotly.react("cHeat", [{z, x:tg.map(i=>D.genres[i]), y:tg.map(i=>D.genres[i]), type:"heatmap", colorscale:"Reds"}],
    {...L, title:"Genre Co-occurrence (top 10)", height:520, margin:{...L.margin,l:200,b:140}});

  const cm=counts(F.filter(r=>D.countries[r[5]]!=="Unknown"), r=>r[5]);
  const c15=topN(cm,15).reverse();
  Plotly.react("cCtry", [{y:c15.map(e=>D.countries[e[0]]), x:c15.map(e=>e[1]), type:"bar", orientation:"h", marker:{color:RED}}],
    {...L, title:"Top 15 Producing Countries (click to drill down)", margin:{...L.margin,l:160}, height:520});

  Plotly.react("cHist", [{x:mov.map(r=>r[4]), type:"histogram", nbinsx:40, marker:{color:RED}}],
    {...L, title:"Movie Duration (min)"});

  const sm=counts(tv, r=>r[4]); const sk=[...sm.keys()].sort((a,b)=>a-b);
  Plotly.react("cSea", [{x:sk, y:sk.map(k=>sm.get(k)), type:"bar", marker:{color:GREY}}],
    {...L, title:"TV Shows by Seasons"});

  const rm=counts(F, r=>r[3]); const rk=topN(rm,14);
  Plotly.react("cRat", [{x:rk.map(e=>D.ratings[e[0]]), y:rk.map(e=>e[1]), type:"bar", marker:{color:RED}}],
    {...L, title:"Maturity Ratings (click to drill down)"});

  const t6=topN(rm,6).map(e=>e[0]);
  Plotly.react("cBox", t6.map(ri=>({y:mov.filter(r=>r[3]===ri).map(r=>r[4]), type:"box",
    name:D.ratings[ri], marker:{color:RED}})),
    {...L, title:"Movie Duration by Rating", showlegend:false});

  renderDrill(F);
}

function renderDrill(F){
  const el=document.getElementById("drill");
  if(!drill){ el.innerHTML=""; return; }
  let rows, label;
  if(drill.kind==="genre"){ const gi=D.genres.indexOf(drill.value); rows=F.filter(r=>r[6].includes(gi)); label="genre: "+drill.value; }
  else if(drill.kind==="country"){ const ci=D.countries.indexOf(drill.value); rows=F.filter(r=>r[5]===ci); label="country: "+drill.value; }
  else { const ri=D.ratings.indexOf(drill.value); rows=F.filter(r=>r[3]===ri); label="rating: "+drill.value; }
  const top=rows.slice(0,25);
  el.innerHTML = `<b style="color:#f5f5f1">Drill-down — ${label} (${fmt(rows.length)} titles, showing ${top.length})</b>
    <button class="clear" style="margin-left:12px" onclick="drill=null;render()">Clear</button>
    <table><tr><th>Title</th><th>Type</th><th>Year</th><th>Rating</th><th>Duration</th><th>Country</th></tr>` +
    top.map(r=>`<tr><td>${r[7]}</td><td>${r[0]?"TV Show":"Movie"}</td><td>${r[1]}</td><td>${D.ratings[r[3]]}</td><td>${r[4]}${r[0]?" seasons":" min"}</td><td>${D.countries[r[5]]}</td></tr>`).join("") + "</table>";
}

function hook(id, kind, val){
  document.getElementById(id).on("plotly_click", ev=>{
    drill={kind, value: val(ev.points[0])}; render();
    document.getElementById("drill").scrollIntoView({behavior:"smooth"});
  });
}

["fType","fGenre"].forEach(i=>document.getElementById(i).addEventListener("change", render));
[y1,y2].forEach(s=>s.addEventListener("input", ()=>{ lbl(); render(); }));
function lbl(){ document.getElementById("y1l").textContent=y1.value; document.getElementById("y2l").textContent=y2.value; }
function resetF(){ document.getElementById("fType").value=""; gSel.value=""; y1.value=yMin; y2.value=yMax; drill=null; lbl(); render(); }

document.querySelectorAll("nav button").forEach(b=>b.addEventListener("click", ()=>{
  document.querySelectorAll("nav button").forEach(x=>x.classList.remove("active"));
  document.querySelectorAll(".page").forEach(x=>x.classList.remove("active"));
  b.classList.add("active"); document.getElementById(b.dataset.p).classList.add("active");
  window.dispatchEvent(new Event("resize"));
}));

lbl(); render();
hook("cGen","genre", p=>p.y); hook("cCtry","country", p=>p.y); hook("cRat","rating", p=>p.x);
</script>
</body>
</html>
"""

html = HTML.replace("__DATA__", json.dumps(data, separators=(",", ":")))
with open("dashboard.html", "w") as f:
    f.write(html)
print("dashboard.html", len(html) // 1024, "KB")

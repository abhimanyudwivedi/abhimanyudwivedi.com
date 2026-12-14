#!/usr/bin/env python3
"""Builds the static site into public/ from site.json and the old Blogger posts.

    python3 build.py

No dependencies. Vercel serves public/ as-is, so run this and commit public/ after every
content change, then `vercel --prod --yes`. Design follows tryzipply.com's homepage (Dec 2026):
red wash hero, chat bubbles, cards rolling round a phone, a red line drawn by scroll,
graph-paper bands, a dark band. Copy rules: no italics, no em dashes, no exclamation marks.
"""
import datetime, html, json, re, pathlib

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "public"
S = json.loads((ROOT / "site.json").read_text())
E = html.escape

CSS = r"""
:root{--ink:#0a0a0a;--red:#cc1d2a;--red2:#a3151f;--deep:#8f1520;--soft:#fbe2df;--paper:#faf7f2;--muted:#6b6b6b;--line:#e8e5e0}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{background:#fff;color:var(--ink);font-family:Geist,system-ui,-apple-system,sans-serif;font-size:17px;line-height:1.6;-webkit-font-smoothing:antialiased}
::selection{background:var(--red);color:#fff}
em,i{font-style:normal;font-weight:600}
a{color:inherit}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}
.narrow{max-width:720px;margin:0 auto;padding:0 20px}
.red{color:var(--red)}
.eyebrow{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.22em;color:var(--red)}
.h-xl{font-weight:900;letter-spacing:-.04em;line-height:1.02;font-size:clamp(42px,7vw,76px)}
.h-l{font-weight:900;letter-spacing:-.03em;line-height:1.03;font-size:clamp(34px,5vw,54px)}
.h-m{font-weight:900;letter-spacing:-.03em;line-height:1.05;font-size:clamp(26px,3.4vw,38px)}
.lead{font-size:18px;color:#404040;line-height:1.65}
.muted{color:var(--muted)}
.small{font-size:13px;color:var(--muted)}
.btn{display:inline-flex;align-items:center;gap:8px;height:48px;padding:0 24px;border-radius:999px;font-weight:600;font-size:15px;text-decoration:none;transition:background .2s,transform .15s}
.btn:active{transform:scale(.97)}
.btn-red{background:var(--red);color:#fff;box-shadow:0 10px 24px rgba(204,29,42,.25)}
.btn-red:hover{background:var(--red2)}
.btn-line{background:#fff;color:var(--ink);box-shadow:inset 0 0 0 1px rgba(10,10,10,.12)}
.btn-line:hover{box-shadow:inset 0 0 0 1px var(--red);color:var(--red)}
.paper{background:var(--paper);background-image:linear-gradient(#0a0a0a0a 1px,transparent 1px),linear-gradient(90deg,#0a0a0a0a 1px,transparent 1px);background-size:36px 36px}

/* nav */
header.top{position:sticky;top:0;z-index:40;background:rgba(255,255,255,.82);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-bottom:1px solid rgba(0,0,0,.06)}
header.top .wrap{display:flex;align-items:center;height:64px;gap:20px}
.brand{font-weight:900;letter-spacing:-.03em;font-size:19px;text-decoration:none;flex:1}
.brand span{color:var(--red)}
nav a{font-size:14px;color:#525252;text-decoration:none;margin-left:22px}
nav a:hover,nav a.on{color:var(--red)}
nav .btn{height:36px;padding:0 16px;font-size:14px;margin-left:22px;color:#fff;box-shadow:none}
nav .btn:hover{color:#fff}
@media(max-width:640px){nav a.hide-sm{display:none}nav a{margin-left:14px}.brand{font-size:16px}}

/* hero */
.hero{position:relative;overflow:hidden;background:radial-gradient(1200px 520px at 50% -10%,#fde3e3 0%,#fbf3ee 50%,#faf7f2 100%)}
.hero .wrap{position:relative;z-index:2;padding-top:72px;padding-bottom:88px;text-align:center}
.hero .h-xl{margin:16px auto 0;max-width:900px}
.hero .lead{max-width:640px;margin:22px auto 0}
.chat{max-width:560px;margin:44px auto 0;display:flex;flex-direction:column;gap:22px;text-align:left}
.bubble{position:relative;display:inline-block;max-width:92%;border-radius:18px;padding:11px 16px;font-size:15px;line-height:1.4;box-shadow:0 10px 28px rgba(10,10,10,.10);opacity:0;transform:translateY(10px);animation:rise .6s cubic-bezier(.2,.8,.2,1) forwards}
.bubble:after{content:"";position:absolute;bottom:-8px;width:14px;height:12px;background:inherit;clip-path:polygon(0 0,100% 0,15% 100%)}
.b-r{align-self:flex-end}.b-r:after{right:16px;transform:scaleX(-1)}
.b-l{align-self:flex-start}.b-l:after{left:16px}
.t-ink{background:var(--ink);color:#fff}.t-soft{background:var(--soft);color:var(--deep)}.t-line{background:#fff;color:#262626;box-shadow:0 10px 28px rgba(10,10,10,.10),inset 0 0 0 1px rgba(0,0,0,.08)}
.chat .bubble:nth-child(2){animation-delay:.5s}.chat .bubble:nth-child(3){animation-delay:1.1s}
@keyframes rise{to{opacity:1;transform:none}}
.ctas{margin-top:40px;display:flex;gap:12px;justify-content:center;flex-wrap:wrap}
.float{position:absolute;z-index:1;border-radius:4px 10px 10px 4px;opacity:.55;filter:blur(1px);box-shadow:0 14px 30px rgba(10,10,10,.18);animation:float 7s ease-in-out infinite;pointer-events:none}
@keyframes float{0%,100%{transform:translateY(0) rotate(var(--r))}50%{transform:translateY(-12px) rotate(var(--r))}}
@media(max-width:1100px){.float{display:none}}

/* rolling cards */
.roll{position:relative;height:320vh}
.roll .stage{position:sticky;top:0;height:100vh;overflow:hidden}
.roll .title{position:absolute;left:0;right:0;top:11vh;text-align:center;z-index:20;padding:0 20px}
.rcard{position:absolute;left:50%;top:104vh;will-change:transform}
.card{width:240px;height:270px;border-radius:34px;padding:28px;box-shadow:0 24px 50px rgba(10,10,10,.16);text-align:left}
.card h3{font-weight:900;letter-spacing:-.03em;font-size:32px;line-height:1.02}
.card ul{list-style:none;margin-top:18px}
.card li{display:flex;gap:10px;font-size:15px;line-height:1.35;margin-bottom:7px}
.card li:before{content:"";width:6px;height:6px;border-radius:9px;margin-top:8px;flex:none;background:currentColor;opacity:.6}
.c-red{background:var(--red);color:#fff}.c-ink{background:var(--ink);color:#fff}.c-soft{background:var(--soft);color:var(--deep)}.c-line{background:#fff;color:var(--ink);box-shadow:0 24px 50px rgba(10,10,10,.16),inset 0 0 0 1px rgba(0,0,0,.1)}.c-deep{background:var(--deep);color:#fff}
.c-line li:before{background:var(--red);opacity:1}
.phone{position:absolute;left:50%;transform:translateX(-50%);top:64vh;z-index:30;width:290px;border-radius:48px;background:var(--ink);padding:12px;box-shadow:0 30px 70px rgba(10,10,10,.28)}
.phone .scr{height:420px;border-radius:38px;background:#fbf8f4;display:flex;flex-direction:column;align-items:center}
.phone .notch{margin-top:12px;width:96px;height:28px;border-radius:99px;background:var(--ink)}
.phone .name{margin-top:60px;font-weight:900;letter-spacing:-.04em;font-size:44px;color:var(--red)}
.phone .q{margin-top:22px;border-radius:16px;background:#fff;box-shadow:inset 0 0 0 1px rgba(0,0,0,.1);padding:10px 16px;font-size:14px}
.roll-sm{display:none;padding:64px 20px}
.roll-sm .cards{margin-top:36px;display:flex;flex-direction:column;align-items:center;gap:20px}
.roll-sm .card{height:auto}
@media(max-width:820px){.roll{display:none}.roll-sm{display:block}}

/* numbers */
.numbers{padding:96px 0}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:36px}
.stat{background:var(--red);color:#fff;border-radius:22px;padding:24px 22px 22px;min-height:150px;display:flex;flex-direction:column;justify-content:space-between;gap:16px}
.stat:nth-child(2){background:var(--ink)}.stat:nth-child(3){background:var(--deep)}.stat:nth-child(4){background:#fff;color:var(--ink);box-shadow:inset 0 0 0 1px rgba(0,0,0,.1)}
.stat b{font-size:clamp(34px,4vw,46px);font-weight:900;letter-spacing:-.04em;line-height:1}
.stat span{font-size:11.5px;font-weight:600;text-transform:uppercase;letter-spacing:.14em;opacity:.9;line-height:1.5}
@media(max-width:820px){.stats{grid-template-columns:repeat(2,1fr)}}

/* journey */
.journey{padding:96px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.thread{position:relative;margin-top:24px}
.thread svg{position:absolute;left:0;top:0;pointer-events:none}
.thread .mline{display:none;position:absolute;left:14px;top:8px;bottom:8px;width:3px;border-radius:9px;background:rgba(204,29,42,.25)}
.station{position:relative;display:grid;grid-template-columns:1fr 1fr;gap:64px;align-items:center;padding:56px 0}
.station.flip .words{order:2}
.station h3{margin-top:12px}
.station p.body{margin-top:14px;color:#525252;max-width:440px}
.station .dot{display:none}
.chip{display:inline-flex;align-items:center;gap:8px;border-radius:999px;background:#fff;box-shadow:inset 0 0 0 1px rgba(0,0,0,.1);padding:6px 12px;font-size:13px;font-weight:600}
.chip i{width:8px;height:8px;border-radius:9px;background:var(--red)}
.panel{border-radius:26px;background:rgba(255,255,255,.88);box-shadow:0 20px 50px rgba(10,10,10,.08),inset 0 0 0 1px rgba(0,0,0,.05);padding:28px 28px 34px;display:flex;flex-direction:column;gap:22px}
.panel .year{font-weight:900;letter-spacing:-.04em;font-size:56px;line-height:1}
.panel .bubble{opacity:1;transform:none;animation:none}
@media(max-width:820px){.station{grid-template-columns:1fr;gap:22px;padding:34px 0 34px 44px}.station.flip .words{order:0}.thread svg{display:none}.thread .mline{display:block}.station .dot{display:block;position:absolute;left:5px;top:40px;width:22px;height:22px;border-radius:99px;background:var(--red);box-shadow:0 0 0 4px var(--paper)}}

/* dark band */
.dark{background:var(--ink);color:#fff;padding:96px 0}
.dark .red{color:#ff5a5f}
.dark .lead{color:rgba(255,255,255,.8)}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:40px}
.duo a{display:block;text-decoration:none;border-radius:22px;padding:28px;background:rgba(255,255,255,.06);box-shadow:inset 0 0 0 1px rgba(255,255,255,.16);transition:background .2s}
.duo a:hover{background:rgba(255,255,255,.1)}
.duo a.hot{background:rgba(204,29,42,.22);box-shadow:inset 0 0 0 1px rgba(255,90,95,.55)}
.duo h3{font-size:24px;font-weight:800;letter-spacing:-.02em}
.duo p{margin-top:10px;color:rgba(255,255,255,.8);font-size:15.5px}
.duo .go{margin-top:18px;font-size:13px;font-weight:600;color:#ff8a8a}
@media(max-width:820px){.duo{grid-template-columns:1fr}}

/* books */
.books-sec{padding:96px 0}
.shelf{display:grid;grid-template-columns:repeat(auto-fill,minmax(168px,1fr));gap:40px 26px;margin-top:36px}
.book{position:relative}
.book .cover{position:relative;aspect-ratio:2/3;border-radius:4px 12px 12px 4px;background:#eee;box-shadow:0 18px 36px rgba(10,10,10,.18),0 2px 6px rgba(10,10,10,.12);transition:transform .35s cubic-bezier(.2,.8,.2,1),box-shadow .35s}
.book .cover img{width:100%;height:100%;object-fit:cover;display:block;border-radius:inherit}
.book .cover:before{content:"";position:absolute;left:0;top:0;bottom:0;width:10px;border-radius:4px 0 0 4px;background:linear-gradient(90deg,rgba(0,0,0,.30),rgba(255,255,255,.18) 60%,transparent);z-index:2}
.book:hover .cover{transform:translateY(-8px) rotate(-1.5deg);box-shadow:0 30px 50px rgba(10,10,10,.24)}
.book .tag{position:absolute;top:10px;right:-8px;z-index:3;font-size:10px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;border-radius:99px;padding:4px 9px;background:var(--red);color:#fff;box-shadow:0 6px 14px rgba(204,29,42,.3)}
.book .tag.read{background:var(--ink);box-shadow:0 6px 14px rgba(0,0,0,.25)}
.book h3{margin-top:16px;font-size:15.5px;font-weight:700;letter-spacing:-.01em;line-height:1.3}
.book .by{font-size:13px;color:var(--muted);margin-top:3px}
.book .who{margin-top:10px;font-size:12.5px;line-height:1.45;color:#404040}
.book .who b{color:var(--red);font-weight:600}
.shelf.mini{grid-template-columns:repeat(6,1fr)}
.shelf.mini .who{display:none}
@media(max-width:820px){.shelf.mini{grid-template-columns:repeat(3,1fr)}.shelf{grid-template-columns:repeat(2,1fr)}}

/* writing */
.posts{list-style:none;margin-top:28px}
.posts a{display:flex;justify-content:space-between;align-items:baseline;gap:20px;padding:20px 0;border-bottom:1px solid var(--line);text-decoration:none}
.posts a:hover h3{color:var(--red)}
.posts h3{font-size:19px;font-weight:700;letter-spacing:-.015em;transition:color .2s}
.posts .d{font-size:13px;color:var(--muted);white-space:nowrap}

/* contact */
.contact .wrap,.contact .narrow{padding-top:96px;padding-bottom:96px;text-align:center}

/* article */
article.post{padding:72px 0 40px;font-size:18.5px;line-height:1.75}
article.post h1{margin:14px 0 8px}
article.post p{margin-bottom:20px}
article.post .date{font-size:14px;color:var(--muted);margin-bottom:34px}

footer{background:var(--ink);color:rgba(255,255,255,.7);padding:48px 0;font-size:14px}
footer .wrap{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;align-items:center}
footer .wm{font-weight:900;letter-spacing:-.03em;font-size:22px;color:#fff}
footer .wm span{color:#ff5a5f}
footer a{color:rgba(255,255,255,.75);text-decoration:none;margin-left:18px}
footer a:hover{color:#fff}

.reveal{opacity:0;transform:translateY(18px);transition:opacity .7s cubic-bezier(.2,.8,.2,1),transform .7s cubic-bezier(.2,.8,.2,1)}
.reveal.in{opacity:1;transform:none}
@media(prefers-reduced-motion:reduce){.reveal{opacity:1;transform:none;transition:none}.bubble{opacity:1;transform:none;animation:none}.float{animation:none}}
/* books I wrote */
.written{padding:96px 0;background:radial-gradient(900px 420px at 80% 0%,#fde3e3 0%,#fbf3ee 55%,#faf7f2 100%)}
.wbooks{display:grid;grid-template-columns:1fr 1fr;gap:28px;margin-top:40px}
.wbook{display:grid;grid-template-columns:170px 1fr;gap:26px;align-items:center;text-decoration:none;background:#fff;border-radius:26px;padding:24px;box-shadow:0 20px 50px rgba(10,10,10,.08),inset 0 0 0 1px rgba(0,0,0,.05);transition:transform .3s cubic-bezier(.2,.8,.2,1),box-shadow .3s}
.wbook:hover{transform:translateY(-4px);box-shadow:0 30px 60px rgba(10,10,10,.12),inset 0 0 0 1px rgba(204,29,42,.25)}
.wbook .cover{position:relative;aspect-ratio:2/3;border-radius:4px 12px 12px 4px;box-shadow:0 18px 36px rgba(10,10,10,.22);transform:rotate(-3deg);transition:transform .3s}
.wbook:hover .cover{transform:rotate(0deg) scale(1.03)}
.wbook .cover img{width:100%;height:100%;object-fit:cover;border-radius:inherit;display:block}
.wbook .free{display:inline-block;font-size:10px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;background:var(--red);color:#fff;border-radius:99px;padding:4px 10px}
.wbook h3{margin-top:12px;font-size:22px;font-weight:900;letter-spacing:-.02em;line-height:1.15}
.wbook p{margin-top:10px;font-size:14.5px;color:#525252;line-height:1.55}
.wbook .go{margin-top:14px;font-size:14px;font-weight:600;color:var(--red)}
@media(max-width:900px){.wbooks{grid-template-columns:1fr}.wbook{grid-template-columns:120px 1fr;gap:18px}}
/* me in numbers */
.me{padding:96px 0}
.mgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:40px}
.mtile{border-radius:22px;padding:24px 22px;background:#fff;box-shadow:inset 0 0 0 1px rgba(0,0,0,.09);display:flex;flex-direction:column;gap:10px;transition:transform .3s cubic-bezier(.2,.8,.2,1),box-shadow .3s}
.mtile:hover{transform:translateY(-4px);box-shadow:0 20px 40px rgba(10,10,10,.08),inset 0 0 0 1px rgba(204,29,42,.3)}
.mtile b{font-size:clamp(36px,4vw,50px);font-weight:900;letter-spacing:-.04em;line-height:1}
.mtile .l{font-size:11.5px;font-weight:600;text-transform:uppercase;letter-spacing:.14em;line-height:1.5}
.mtile .n{font-size:13.5px;color:#525252;line-height:1.5}
.mtile.hero1{grid-column:span 2;background:var(--ink);color:#fff;box-shadow:none}
.mtile.hero1 b{color:#ff5a5f;font-size:clamp(56px,7vw,88px)}
.mtile.hero1 .n{color:rgba(255,255,255,.75);font-size:15px;max-width:420px}
.mtile.hero2{grid-column:span 2;background:var(--red);color:#fff;box-shadow:none}
.mtile.hero2 b{font-size:clamp(56px,7vw,88px)}
.mtile.hero2 .n{color:rgba(255,255,255,.85);font-size:15px}
@media(max-width:820px){.mgrid{grid-template-columns:1fr 1fr}.mtile.hero1,.mtile.hero2{grid-column:span 2}}
"""

JS = r"""
(function(){
  var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12});
  document.querySelectorAll('.reveal').forEach(function(el){io.observe(el)});
  var roll=document.querySelector('.roll');
  if(roll){
    var cards=[].slice.call(roll.querySelectorAll('.rcard'));
    var upd=function(){var r=roll.getBoundingClientRect(),vh=innerHeight;var p=Math.min(1,Math.max(0,-r.top/Math.max(1,r.height-vh)));var a=p*(cards.length-1),R=Math.min(560,vh*.62);
      cards.forEach(function(c,i){var o=i-a;c.style.transform='translate(-50%,-50%) rotate('+(o*40)+'deg) translateY('+(-R)+'px)';c.style.opacity=Math.max(0,Math.min(1,2.4-Math.abs(o)));c.style.zIndex=10-Math.round(Math.abs(o)*2)})};
    var q=0;addEventListener('scroll',function(){if(!q)q=requestAnimationFrame(function(){q=0;upd()})},{passive:true});addEventListener('resize',upd);upd();
  }
  var th=document.querySelector('.thread');
  if(th){
    var D="M500 0 C 515 70, 485 140, 500 200 S 515 330, 500 385 C 490 405, 540 420, 555 400 C 570 380, 530 360, 512 380 C 495 400, 485 440, 500 480 S 515 620, 500 680 S 485 820, 500 870 C 505 900, 470 925, 500 1000";
    var svg=th.querySelector('svg'),path=svg.querySelector('path'),len=0,ys=[],N=400;
    var draw=function(){if(!len)return;if(reduce){path.style.strokeDashoffset=0;return}var t=innerHeight*.6-th.getBoundingClientRect().top,k=0;while(k<N&&ys[k+1]<=t)k++;path.style.strokeDashoffset=len-(t<=0?0:len*k/N)};
    var build=function(){var w=th.clientWidth,h=th.clientHeight;if(!w||!h)return;svg.setAttribute('width',w);svg.setAttribute('height',h);svg.setAttribute('viewBox','0 0 '+w+' '+h);
      path.setAttribute('d',D.replace(/(-?\d+(?:\.\d+)?)[ ,]+(-?\d+(?:\.\d+)?)/g,function(_,x,y){return (x*w/1000).toFixed(1)+' '+(y*h/1000).toFixed(1)}));
      len=path.getTotalLength();path.style.strokeDasharray=len+' '+len;ys=[];var m=0;for(var k=0;k<=N;k++){m=Math.max(m,path.getPointAtLength(len*k/N).y);ys.push(m)}draw()};
    var q2=0;addEventListener('scroll',function(){if(!q2)q2=requestAnimationFrame(function(){q2=0;draw()})},{passive:true});
    new ResizeObserver(build).observe(th);
  }
})();
"""

NAV = [("/now/", "Now", ""), ("/reading/", "Reading", ""), ("/writing/", "Writing", "hide-sm")]


def page(title, body, active="", desc="", js=True):
    desc = desc or S["tagline"]
    nav = "".join(f'<a href="{h}" class="{c}{" on" if h == active else ""}">{E(t)}</a>' for h, t, c in NAV)
    links = "".join(f'<a href="{E(l["href"])}" rel="me noopener" target="_blank">{E(l["label"])}</a>' for l in S["contact"]["links"][:3])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="me" href="https://mastodon.social/@slurped"><link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/svg+xml" href="/favicon.svg"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="theme-color" content="#0a0a0a">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta name="twitter:card" content="summary">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header class="top"><div class="wrap"><a class="brand" href="/">Abhimanyu Dwivedi<span>.</span></a><nav>{nav}<a class="btn btn-red" href="/#contact">Say hello</a></nav></div></header>
<main>{body}</main>
<footer><div class="wrap"><div class="wm">Abhimanyu Dwivedi<span>.</span></div><div>Building <a style="margin:0;color:#fff" href="https://tryzipply.com">Zipply</a> in public from Bangalore.{links}</div></div></footer>
{"<script>" + JS + "</script>" if js else ""}
</body></html>"""


def write(path, text):
    p = OUT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def nice(d):
    return datetime.date.fromisoformat(d).strftime("%-d %b %Y")


# ---------------------------------------------------------------- old Blogger posts
def clean_post(h):
    h = re.sub(r"<(\w+)([^>]*)>", lambda m: f"<{m.group(1)}>" if m.group(1).lower() in ("p", "b", "strong", "ul", "ol", "li", "br", "h2", "h3") else ("" if m.group(1).lower() in ("span", "div", "font") else f"<{m.group(1)}{m.group(2)}>"), h)
    h = re.sub(r"</(span|div|font)>", "", h)
    h = h.replace("&nbsp;", " ")
    h = re.sub(r"<p>\s*(<br\s*/?>)?\s*</p>", "", h)
    h = re.sub(r"(<br\s*/?>\s*){2,}", "</p><p>", h)
    return h.strip()


posts = []
for e in json.loads((ROOT / "blogger-export.json").read_text())["feed"]["entry"]:
    link = [l["href"] for l in e["link"] if l["rel"] == "alternate"][0]
    posts.append({"title": e["title"]["$t"].strip(), "date": e["published"]["$t"][:10],
                  "path": "/" + link.split("abhimanyudwivedi.com/")[1], "html": clean_post(e["content"]["$t"])})
posts.sort(key=lambda p: p["date"], reverse=True)

for p in posts:
    body = f'<div class="narrow"><article class="post"><div class="eyebrow">Writing</div><h1 class="h-l">{E(p["title"])}</h1><p class="date">{nice(p["date"])}</p>{p["html"]}</article><p style="padding-bottom:80px"><a class="btn btn-line" href="/writing/">All writing</a></p></div>'
    write(p["path"].lstrip("/"), page(p["title"] + " | Abhimanyu Dwivedi", body, "/writing/", js=False))


# ---------------------------------------------------------------- pieces
def bubble(tone, side, text):
    return f'<span class="bubble t-{tone} b-{side}">{E(text)}</span>'


def stats_block():
    n = S["now"]
    cards = "".join(f'<div class="stat"><b>{E(s["value"])}</b><span>{E(s["label"])}</span></div>' for s in n["stats"])
    return f'<div class="stats reveal">{cards}</div><p class="small" style="margin-top:14px">As of {E(n["asOf"])}. {E(n["note"])}</p>'


def book_html(b):
    tag = f'<span class="tag{" read" if b["status"] == "read" else ""}">{E(b["status"])}</span>'
    who = f'<p class="who"><b>{E(b["by"])}</b>: {E(b["why"])}</p>' if b.get("by") else f'<p class="who">{E(b["why"])}</p>'
    return (f'<div class="book reveal"><div class="cover">{tag}<img loading="lazy" src="/{E(b["cover"])}" alt="Cover of {E(b["title"])}"></div>'
            f'<h3>{E(b["title"])}</h3><p class="by">{E(b["author"])}</p>{who}</div>')


def written_block(eyebrow="I wrote"):
    items = "".join(f'<a class="wbook reveal" href="{E(w["href"])}" target="_blank" rel="noopener"><div class="cover"><img loading="lazy" src="/{E(w["cover"])}" alt="Cover of {E(w["title"])}"></div><div><span class="free">Free ebook</span><h3>{E(w["title"])}</h3><p>{E(w["body"])}</p><p class="go">Get the free book &rarr;</p></div></a>' for w in S["written"])
    return (f'<section class="written"><div class="wrap"><div class="reveal" style="max-width:720px"><div class="eyebrow">{E(eyebrow)}</div>'
            f'<h2 class="h-l" style="margin-top:14px">Two books.<br><span class="red">Both free.</span></h2>'
            f'<p class="lead" style="margin-top:16px">Everything I have learned applying for real job seekers, written down. One for software, one for data.</p></div>'
            f'<div class="wbooks">{items}</div></div></section>')


def me_block():
    m = S["me"]
    tiles = []
    for i, st in enumerate(m["stats"]):
        cls = " hero1" if i == 0 else (" hero2" if i == 1 else "")
        tiles.append(f'<div class="mtile reveal{cls}"><b>{E(st["value"])}</b><span class="l">{E(st["label"])}</span><span class="n">{E(st["note"])}</span></div>')
    return (f'<section id="numbers" class="me paper" style="border-top:1px solid var(--line)"><div class="wrap"><div class="reveal" style="max-width:720px"><div class="eyebrow">Overall</div>'
            f'<h2 class="h-l" style="margin-top:14px">{E(m["title"][0])}<br><span class="red">{E(m["title"][1])}</span></h2></div>'
            f'<div class="mgrid">{"".join(tiles)}</div></div></section>')


def contact_block():
    c = S["contact"]
    mail = "".join(f'<a class="btn btn-red" href="mailto:{E(m)}">{E(m)}</a>' for m in c["emails"])
    links = "".join(f'<a class="btn btn-line" href="{E(l["href"])}" rel="me noopener" target="_blank">{E(l["label"])}</a>' for l in c["links"])
    return (f'<section id="contact" class="contact hero"><div class="narrow"><div class="eyebrow">Contact</div>'
            f'<h2 class="h-l" style="margin-top:14px">Say hello.<br><span class="red">I read everything.</span></h2>'
            f'<p class="lead" style="margin-top:18px">Questions about Zipply, a job search you are stuck on, or something you are building.</p>'
            f'<div class="ctas">{mail}</div><div class="ctas" style="margin-top:12px">{links}</div></div></section>')


# ---------------------------------------------------------------- home
h1, h2 = S["headline"]
floats = "".join(
    f'<img class="float" src="/{E(b["cover"])}" alt="" style="width:{w}px;left:{x}%;top:{y}%;--r:{r}deg;animation-delay:{d}s">'
    for b, w, x, y, r, d in zip([x for x in S["reading"] if x["status"] != "read"][:6], [74, 64, 70, 66, 72, 62], [3, 9, 4, 89, 93, 87], [14, 50, 76, 12, 46, 78], [-8, 6, -4, 7, -6, 5], [0, 1.5, 3, .8, 2.2, 3.6]))
chat = "".join(bubble(t, s, x) for t, s, x in S["bubbles"])
hero = f"""<section class="hero">{floats}<div class="wrap">
<div class="eyebrow">Founder, Zipply</div>
<h1 class="h-xl">{E(h1)}<br><span class="red">{E(h2)}</span></h1>
<p class="lead">{E(S["intro"][0])}</p>
<div class="chat">{chat}</div>
<div class="ctas"><a class="btn btn-red" href="#numbers">See the numbers</a><a class="btn btn-line" href="#contact">Say hello</a></div>
</div></section>"""


def card(c, extra=""):
    return f'<div class="card c-{c["tone"]}"{extra}><h3>{E(c["title"])}</h3><ul>{"".join(f"<li>{E(p)}</li>" for p in c["points"])}</ul></div>'


roll_title = '<p class="h-l">What I do,<br><span class="red">most days.</span></p>'
roll = f"""<section class="paper" style="border-top:1px solid var(--line);border-bottom:1px solid var(--line)">
<div class="roll"><div class="stage"><div class="title">{roll_title}</div>{"".join(f'<div class="rcard">{card(c)}</div>' for c in S["cards"])}
<div class="phone"><div class="scr"><div class="notch"></div><p class="name">Abhi.</p><span class="q">what are you working on?</span></div></div></div></div>
<div class="roll-sm" style="text-align:center">{roll_title}<div class="cards">{"".join(card(c, f' style="transform:rotate({-3 if i % 2 == 0 else 3}deg)"') for i, c in enumerate(S["cards"]))}</div></div></section>"""

numbers = f"""<section id="numbers" class="numbers"><div class="wrap">
<div class="reveal" style="max-width:720px"><div class="eyebrow">Where we're at</div><h2 class="h-l" style="margin-top:14px">Zipply, in numbers.<br><span class="red">As they are.</span></h2>
<p class="lead" style="margin-top:16px">{E(S["intro"][1])}</p></div>{stats_block()}</div></section>"""

stations = []
for i, j in enumerate(S["journey"]):
    flip = " flip" if i % 2 else ""
    stations.append(f"""<div class="station{flip}"><span class="dot"></span>
<div class="words reveal"><span class="chip"><i></i>{E(j["org"])}</span><h3 class="h-m">{E(j["title"])}</h3><p class="body">{E(j["body"])}</p></div>
<div class="reveal"><div class="panel"><p class="year">{E(j["year"])}</p>{bubble("soft" if i % 2 else "ink", "l" if i % 2 else "r", j["note"])}</div></div></div>""")
journey = f"""<section class="journey paper"><div class="wrap">
<div class="reveal" style="text-align:center;max-width:680px;margin:0 auto"><div class="eyebrow">How I got here</div><h2 class="h-l" style="margin-top:14px">From spreadsheets<br><span class="red">to shipping.</span></h2>
<p class="lead" style="margin-top:16px">Years in data and operations, then I started building my own thing.</p></div>
<div class="thread"><svg aria-hidden="true"><path fill="none" stroke="#cc1d2a" stroke-width="10" stroke-linecap="round"/></svg><span class="mline"></span>{"".join(stations)}</div></div></section>"""

bld = S["building"]
dark = f"""<section class="dark"><div class="wrap">
<div class="reveal" style="text-align:center;max-width:720px;margin:0 auto"><div class="eyebrow" style="color:#ff8a8a">Right now</div>
<h2 class="h-l" style="margin-top:14px">Building. <span class="red">Teaching.</span></h2><p class="lead" style="margin-top:16px">{E(S["intro"][2])}</p></div>
<div class="duo reveal"><a class="hot" href="{E(bld[0]["href"])}"><h3>{E(bld[0]["title"])}</h3><p>{E(bld[0]["body"])}</p><p class="go">tryzipply.com</p></a>
<a href="/now/"><h3>{E(bld[1]["title"])}</h3><p>{E(bld[1]["body"])}</p><p class="go">Polaris School of Technology</p></a></div></div></section>"""

books = f"""<section class="books-sec"><div class="wrap">
<div class="reveal" style="display:flex;justify-content:space-between;align-items:flex-end;gap:20px;flex-wrap:wrap"><div><div class="eyebrow">Reading</div><h2 class="h-l" style="margin-top:14px">On my shelf.<br><span class="red">And on my list.</span></h2></div>
<a class="btn btn-line" href="/reading/">All {len(S["reading"])} books</a></div>
<div class="shelf mini">{"".join(book_html(b) for b in [x for x in S["reading"] if x["status"] != "read"][:6])}</div></div></section>"""

writing = f"""<section class="paper" style="padding:96px 0;border-top:1px solid var(--line)"><div class="narrow">
<div class="eyebrow reveal">Writing</div><h2 class="h-l reveal" style="margin-top:14px">Notes.</h2>
<ul class="posts">{"".join(f'<li><a href="{p["path"]}"><h3>{E(p["title"])}</h3><span class="d">{nice(p["date"])}</span></a></li>' for p in posts[:4])}</ul></div></section>"""

write("index.html", page("Abhimanyu Dwivedi | Building Zipply in public", hero + roll + me_block() + journey + written_block() + books + writing + contact_block(), "/", S["intro"][0]))

# ---------------------------------------------------------------- inner pages
now = f"""<section class="hero"><div class="wrap" style="padding-bottom:40px"><div class="eyebrow">Now</div><h1 class="h-xl">Where we're at.<br><span class="red">As it is.</span></h1>
<p class="lead">What I am working on, and the choices behind it.</p></div></section>
{me_block()}{contact_block()}"""
write("now/index.html", page("Now | Abhimanyu Dwivedi", now, "/now/", "What Abhimanyu Dwivedi is working on now."))

read_list = [b for b in S["reading"] if b["status"] == "read"]
to_read = [b for b in S["reading"] if b["status"] != "read"]
reading = f"""<section class="hero"><div class="wrap" style="padding-bottom:56px"><div class="eyebrow">Reading</div><h1 class="h-xl">Books on<br><span class="red">my shelf.</span></h1>
<p class="lead">What I have read, what is next, and who sent me to each one.</p></div></section>
<section class="books-sec" style="padding-top:56px"><div class="wrap">
<div class="eyebrow">Up next: {len(to_read)} favourites of people I admire</div>
<div class="shelf">{"".join(book_html(b) for b in to_read)}</div>
<div class="eyebrow" style="margin-top:72px">Read</div><div class="shelf">{"".join(book_html(b) for b in read_list)}</div>
<p class="small" style="margin-top:48px;max-width:640px">{E(S["readingSource"])} Covers from Open Library.</p></div></section>"""
write("reading/index.html", page("Reading | Abhimanyu Dwivedi", reading + written_block("And the ones I wrote"), "/reading/", "Books on Abhimanyu Dwivedi's reading list."))

wl = "".join(f'<li><a href="{p["path"]}"><h3>{E(p["title"])}</h3><span class="d">{nice(p["date"])}</span></a></li>' for p in posts)
write("writing/index.html", page("Writing | Abhimanyu Dwivedi", f'<section class="hero"><div class="wrap" style="padding-bottom:48px"><div class="eyebrow">Writing</div><h1 class="h-xl">Notes.</h1><p class="lead">Things I have written down, mostly to think more clearly.</p></div></section><div class="narrow" style="padding:24px 20px 96px"><ul class="posts">{wl}</ul></div>', "/writing/", "Notes and essays by Abhimanyu Dwivedi."))

write("404.html", page("Not found | Abhimanyu Dwivedi", '<section class="hero"><div class="wrap"><div class="eyebrow">404</div><h1 class="h-xl">Nothing here.</h1><div class="ctas"><a class="btn btn-red" href="/">Go home</a></div></div></section>'))

urls = ["/", "/now/", "/reading/", "/writing/"] + [p["path"] for p in posts]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{S['url']}{u}</loc></url>" for u in urls) + "</urlset>")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {S['url']}/sitemap.xml\n")
print("built", len(urls), "pages")

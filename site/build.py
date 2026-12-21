"""Write the Ornix Labs branded web pages for the F-Droid repository.

Run from the fdroid/ folder after `fdroid update`. Reads repo/index-v2.json
and the fingerprint from fdroidserver's own repo/index.html, then writes
repo/index.html and a copy at the site root (index.html).
"""
import html
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('.')
REPO = ROOT / 'repo'


def text(value, lang='en-US'):
    if isinstance(value, dict):
        return value.get(lang) or next(iter(value.values()), '')
    return value or ''


def esc(value):
    return html.escape(str(value), quote=True)


def size(n):
    return f'{n / 1_000_000:.1f} MB'


def date(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime('%-d %B %Y')


MARK = '''<svg viewBox="0 0 100 100" width="{s}" height="{s}" aria-hidden="true" focusable="false"><defs><linearGradient id="foil{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F7DFA0"/><stop offset=".45" stop-color="#D8A548"/><stop offset=".7" stop-color="#F2D28A"/><stop offset="1" stop-color="#9C6B1E"/></linearGradient></defs><circle cx="50" cy="50" r="38" fill="none" stroke="url(#foil{i})" stroke-width="{w}"/><path d="M18 58 C30 50 40 47 47 52 C55 42 66 33 84 27 C70 40 60 50 54 58 L56 70 L50 62 L44 66 L46 58 C38 56 28 56 18 58 Z" fill="#F5F0E6"/></svg>'''

CSS = '''
:root{--midnight:#0B1020;--onyx:#151B2E;--line:rgba(169,177,198,.16);--line-hi:rgba(216,165,72,.42);--mist:#A9B1C6;--ivory:#F5F0E6;--gold:#D8A548;--gold-lt:#F7DFA0;--glass:rgba(21,27,46,.55);--ease:cubic-bezier(.2,.7,.2,1);--serif:Besley,Georgia,serif;--sans:"Hanken Grotesk",system-ui,sans-serif}
*{box-sizing:border-box}
html{background:var(--midnight)}
body{margin:0;min-height:100vh;color:var(--ivory);font:16px/1.65 var(--sans);background:var(--midnight);position:relative;overflow-x:hidden;-webkit-font-smoothing:antialiased}
body::before,body::after{content:"";position:fixed;z-index:-1;border-radius:50%;filter:blur(90px);pointer-events:none}
body::before{width:640px;height:640px;top:-160px;right:-120px;background:radial-gradient(circle,rgba(216,165,72,.26),transparent 65%)}
body::after{width:720px;height:720px;bottom:-320px;left:-260px;background:radial-gradient(circle,rgba(70,92,170,.28),transparent 65%)}
a{color:var(--gold-lt);text-underline-offset:3px;text-decoration-thickness:1px;transition:color .2s var(--ease)}a:hover{color:#FFFFFF}
:focus-visible{outline:2px solid var(--gold);outline-offset:3px;border-radius:8px}
.wrap{max-width:1080px;margin:0 auto;padding:0 24px}
header.top{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:28px 0}
.brand{display:flex;align-items:center;gap:14px;text-decoration:none;color:var(--ivory)}
.word{font-family:var(--sans);font-weight:600;font-size:17px;letter-spacing:.3em}
.word span{font-size:11px;letter-spacing:.42em;color:var(--gold);margin-left:10px;padding-left:12px;border-left:1px solid var(--gold)}
.eyebrow{font-family:var(--sans);font-size:12px;font-weight:600;letter-spacing:.32em;color:var(--gold);margin:0}
.hero{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:48px;align-items:center;padding:48px 0 72px}
h1{font-family:var(--serif);font-weight:500;font-size:clamp(38px,5.6vw,60px);line-height:1.08;margin:16px 0 20px;letter-spacing:-.015em}
h1 em{font-style:italic;color:var(--gold-lt)}
.lead{color:var(--mist);font-size:18px;margin:0 0 30px;max-width:540px}
.hint{margin:16px 0 0;color:var(--mist);font-size:14px}
.note{margin:-12px 0 16px;color:var(--mist);max-width:640px}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.actions{display:flex;flex-wrap:wrap;gap:12px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 24px;border-radius:999px;text-decoration:none;border:1px solid var(--line-hi);cursor:pointer;font:600 15px var(--sans);transition:background-color .25s var(--ease),box-shadow .25s var(--ease),border-color .25s var(--ease),color .25s var(--ease)}
.btn.primary{background:linear-gradient(135deg,#F7DFA0,#D8A548 60%,#C08A35);color:var(--midnight);border-color:transparent}
.btn.primary:hover{color:var(--midnight);box-shadow:0 0 0 4px rgba(216,165,72,.16),0 12px 32px -12px rgba(216,165,72,.6)}
.btn.ghost{background:rgba(255,255,255,.02);color:var(--gold-lt);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px)}
.btn.ghost:hover{background:rgba(216,165,72,.08);border-color:var(--gold);color:var(--gold-lt)}
.card,.steps li{position:relative;isolation:isolate;overflow:hidden;background:var(--glass);border:1px solid var(--line);border-radius:24px;padding:28px;backdrop-filter:blur(18px) saturate(140%);-webkit-backdrop-filter:blur(18px) saturate(140%);box-shadow:inset 0 1px 0 rgba(255,255,255,.05),0 20px 50px -30px rgba(0,0,0,.7);transition:border-color .35s var(--ease),box-shadow .35s var(--ease)}
.card::before,.steps li::before{content:"";position:absolute;inset:0;z-index:-1;opacity:0;background:radial-gradient(420px circle at var(--x,50%) var(--y,0%),rgba(216,165,72,.16),transparent 60%);transition:opacity .4s var(--ease)}
.card:hover,.steps li:hover{border-color:var(--line-hi);box-shadow:inset 0 1px 0 rgba(255,255,255,.07),0 24px 60px -28px rgba(216,165,72,.28)}
.card:hover::before,.steps li:hover::before{opacity:1}
.qr{display:flex;flex-direction:column;align-items:center;gap:18px;text-align:center}
.qr img{width:216px;height:216px;border-radius:16px;background:#FFFFFF;padding:12px;image-rendering:pixelated}
.qr p{margin:0;color:var(--mist);font-size:14px}
.field{display:flex;gap:8px;width:100%}
.field input{flex:1;min-width:0;min-height:44px;background:rgba(11,16,32,.7);color:var(--ivory);border:1px solid var(--line);border-radius:12px;padding:0 12px;font:13px ui-monospace,SFMono-Regular,Menlo,monospace}
.field button{min-height:44px;padding:0 16px;border-radius:12px;border:1px solid var(--line);background:rgba(30,39,66,.8);color:var(--ivory);font:600 14px var(--sans);cursor:pointer;transition:border-color .2s var(--ease)}
.field button:hover{border-color:var(--gold)}
section{padding:24px 0 64px}
h2{font-family:var(--serif);font-weight:500;font-size:32px;line-height:1.2;margin:10px 0 26px;letter-spacing:-.01em}
.steps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin:0;padding:0;list-style:none;counter-reset:s}
.steps li{counter-increment:s;padding:26px;color:var(--mist)}
.steps li .n{display:block;font-family:var(--serif);font-size:30px;font-style:italic;line-height:1;color:var(--gold);margin-bottom:14px}
.steps strong{color:var(--ivory);display:block;margin-bottom:4px;font-size:17px}
.apps{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,460px),1fr));gap:20px}
.app{display:grid;grid-template-columns:88px minmax(0,1fr);gap:22px;align-items:start}
.app img{width:88px;height:88px;border-radius:22px;border:1px solid var(--line)}
.app h3{margin:0;font-family:var(--serif);font-size:26px;font-weight:500}
.app .alt{color:var(--gold);font-size:15px}
.app p{margin:6px 0 14px;color:var(--mist)}
.meta{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 16px;padding:0;list-style:none}
.meta li{font-size:13px;color:var(--mist);border:1px solid var(--line);border-radius:999px;padding:4px 12px;background:rgba(255,255,255,.02)}
.links{display:flex;flex-wrap:wrap;gap:18px;font-size:14px;font-weight:600}
.fp{font:12px/1.7 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--mist);word-break:break-all;margin:0}
footer{border-top:1px solid var(--line);padding:28px 0 48px;color:var(--mist);font-size:14px;display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px}
.reveal{opacity:0;transform:translateY(10px);transition:opacity .7s var(--ease),transform .7s var(--ease)}
.reveal.in{opacity:1;transform:none}
html:not(.js) .reveal{opacity:1;transform:none}
@media (max-width:820px){.hero{grid-template-columns:1fr;gap:32px;padding-top:24px}.steps{grid-template-columns:1fr}.word span{display:none}.hint{display:none}}
@media (max-width:520px){.app{grid-template-columns:1fr;gap:16px}.app img{width:72px;height:72px;border-radius:18px}}
@media (prefers-reduced-motion:reduce){.reveal{opacity:1;transform:none;transition:none}*{transition:none!important}}
'''


MOTION_JS = '''(function () {
  var items = document.querySelectorAll('.reveal');
  var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (still || !('IntersectionObserver' in window)) {
    items.forEach(function (el) { el.classList.add('in'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { threshold: 0.12 });
    items.forEach(function (el, i) { el.style.transitionDelay = Math.min(i, 3) * 70 + 'ms'; io.observe(el); });
  }
  document.querySelectorAll('.card, .steps li').forEach(function (el) {
    el.addEventListener('pointermove', function (ev) {
      var r = el.getBoundingClientRect();
      el.style.setProperty('--x', (ev.clientX - r.left) + 'px');
      el.style.setProperty('--y', (ev.clientY - r.top) + 'px');
    });
  });
})();'''


def page(prefix, data, fingerprint):
    repo = data['repo']
    address = repo['address']
    host_path = address.split('://', 1)[1]
    add_link = f'fdroidrepos://{host_path}?fingerprint={fingerprint}'
    share_link = f'{address}?fingerprint={fingerprint}'
    cards = []
    for app_id, pkg in sorted(data['packages'].items()):
        meta = pkg['metadata']
        latest = max(pkg['versions'].values(), key=lambda v: v['manifest']['versionCode'])
        name = text(meta.get('name')) or app_id
        name_bn = text(meta.get('name'), 'bn-BD')
        icon = text(meta.get('icon') or {})
        icon_src = prefix + icon['name'].lstrip('/') if isinstance(icon, dict) and icon.get('name') else prefix + 'icons/icon.png'
        apk = prefix + latest['file']['name'].lstrip('/')
        alt = f'<div class="alt" lang="bn">{esc(name_bn)}</div>' if name_bn and name_bn != name else ''
        apk_size = size(latest['file']['size'])
        links = [f'<a href="{esc(apk)}">Download APK ({apk_size})</a>']
        if meta.get('sourceCode'):
            links.append(f'<a href="{esc(meta["sourceCode"])}">Source code</a>')
        if meta.get('changelog'):
            links.append(f'<a href="{esc(meta["changelog"])}">Release notes</a>')
        cards.append(f'''<article class="card app">
<img src="{esc(icon_src)}" alt="">
<div>
<h3>{esc(name)}</h3>{alt}
<p>{esc(text(meta.get('summary')))}</p>
<ul class="meta"><li>Version {esc(latest['manifest']['versionName'])}</li><li>Updated {date(latest['added'])}</li><li>{esc(meta.get('license', ''))} licence</li></ul>
<div class="links">{' '.join(links)}</div>
</div>
</article>''')
    count = len(cards)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ornix Labs · F-Droid repository</title>
<meta name="description" content="Add the Ornix Labs repository to F-Droid and get our apps with automatic updates.">
<meta name="theme-color" content="#0B1020">
<meta property="og:title" content="Ornix Labs · F-Droid repository">
<meta property="og:description" content="Add the Ornix Labs repository to F-Droid and get our apps with automatic updates.">
<meta property="og:image" content="{address}/icons/icon.png">
<meta property="og:url" content="{address}/">
<link rel="icon" href="{prefix}icons/icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<script>document.documentElement.className="js"</script>
<link href="https://fonts.googleapis.com/css2?family=Besley:ital,wght@0,500;1,500&family=Hanken+Grotesk:wght@400;600&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<header class="top">
<a class="brand" href="{prefix}index.html" aria-label="Ornix Labs">{MARK.format(s=40, i=1, w=3.5)}<span class="word">ORNIX<span>LABS</span></span></a>
<a class="btn ghost" href="https://github.com/ornixlabs-collab">GitHub</a>
</header>
<main>
<div class="hero">
<div class="reveal">
<p class="eyebrow">F-DROID REPOSITORY</p>
<h1>Our apps, <em>straight</em> to your phone.</h1>
<p class="lead">Add this repository to F-Droid once. You get every Ornix Labs app, and each new version arrives as an automatic update, signed by Ornix Labs.</p>
<div class="actions">
<a class="btn primary" href="{esc(add_link)}">Add to F-Droid</a>
<a class="btn ghost" href="https://f-droid.org/">Get F-Droid</a>
</div>
<p class="hint">On a computer? Scan the QR code with your phone.</p>
</div>
<div class="card qr reveal">
<img src="{prefix}index.png" alt="QR code that adds this repository in F-Droid">
<p>Scan with F-Droid, or copy the link</p>
<div class="field"><label for="repo-link" class="sr">Repository link</label><input id="repo-link" value="{esc(share_link)}" readonly><button type="button" id="copy" aria-live="polite">Copy</button></div>
</div>
</div>
<section aria-labelledby="apps-h" class="reveal">
<p class="eyebrow">{count} APP{'S' if count != 1 else ''}</p>
<h2 id="apps-h">In this repository</h2>
<div class="apps">
{''.join(cards)}
</div>
</section>
<section aria-labelledby="how-h" class="reveal">
<p class="eyebrow">HOW TO ADD</p>
<h2 id="how-h">Three steps</h2>
<ol class="steps">
<li><span class="n" aria-hidden="true">01</span><strong>Install F-Droid</strong>Download it from <a href="https://f-droid.org/">f-droid.org</a> if it isn't on your phone yet.</li>
<li><span class="n" aria-hidden="true">02</span><strong>Add this repository</strong>Tap “Add to F-Droid” on your phone or scan the QR code. Or add the link under Settings → Repositories.</li>
<li><span class="n" aria-hidden="true">03</span><strong>Install the app</strong>Search for it in F-Droid and install it. New versions arrive as updates.</li>
</ol>
</section>
<section aria-labelledby="fp-h" class="reveal">
<p class="eyebrow">VERIFY</p>
<h2 id="fp-h">Repository fingerprint</h2>
<p class="note">F-Droid checks this SHA-256 fingerprint when you add the repository, so you know the apps come from Ornix Labs. The link and QR code above already contain it.</p>
<p class="fp">{esc(' '.join(fingerprint[i:i + 2] for i in range(0, len(fingerprint), 2)))}</p>
</section>
</main>
<footer><span>© {datetime.now(timezone.utc).year} Ornix Labs · <a href="https://github.com/ornixlabs-collab">GitHub</a> · <a href="https://github.com/ornixlabs-collab/fdroid">About this repository</a></span><span>Index updated {date(repo['timestamp'])}</span></footer>
</div>
<script>
{MOTION_JS}
document.getElementById('copy').addEventListener('click', function () {{
  var f = document.getElementById('repo-link'), b = this;
  (navigator.clipboard ? navigator.clipboard.writeText(f.value) : Promise.reject()).then(function () {{
    b.textContent = 'Copied';
  }}, function () {{ f.select(); document.execCommand('copy'); b.textContent = 'Copied'; }});
  setTimeout(function () {{ b.textContent = 'Copy'; }}, 2000);
}});
</script>
</body>
</html>
'''


def main():
    data = json.loads((REPO / 'index-v2.json').read_text())
    generated = (REPO / 'index.html').read_text()
    found = re.search(r'fingerprint=([A-Fa-f0-9]{64})', generated)
    if not found:
        sys.exit('No fingerprint found in repo/index.html')
    fingerprint = found.group(1).upper()
    (REPO / 'index.html').write_text(page('', data, fingerprint))
    (ROOT / 'index.html').write_text(page('repo/', data, fingerprint))


if __name__ == '__main__':
    main()

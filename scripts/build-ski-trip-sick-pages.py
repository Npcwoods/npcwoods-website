#!/usr/bin/env python3
"""Build NPCWoods ski-trip sick place pages from the /uti-treatment/ chassis.
Kitchen only. Writes landing-pages/ski-trip-sick/<slug>/index.html."""
import json, re, html, sys
from pathlib import Path
from urllib.parse import quote

REPO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
SRC = (REPO / 'landing-pages/uti-treatment/index.html').read_text(encoding='utf-8')
CREDITS = json.loads((REPO / 'scripts/data/ski-trip-sick-photo-credits.json').read_text())

def between(s, start, end, include_end=True):
    i = s.index(start); j = s.index(end, i)
    return s[i:j + (len(end) if include_end else 0)]

CHASSIS_CSS = between(SRC, '<link rel="preconnect" href="https://fonts.googleapis.com">', '</head>', include_end=False)
HEADER = between(SRC, '<!-- ===== SHARED HEADER INCLUDED EXACTLY', '<!-- ===== END SHARED HEADER ===== -->')
REVIEWS = between(SRC, '<!-- REVIEWS -->', '<!-- HOW IT WORKS -->', include_end=False)
FOOTER = between(SRC, '<!-- ===== INCLUDED SHARED FOOTER EXACTLY', '<!-- ===== END SHARED FOOTER ===== -->')
QR = between(SRC, '<!-- QR codes for desktop sms: CTAs -->', '<!-- NPCWoods Tracking: tracking.js -->', include_end=False)
FAQ_JS = between(SRC, '<script>\n// FAQ accordion', '</script>')
assert 'site.js' in HEADER and 'npc-site-footer' in FOOTER

# Reviews: one HTML copy of each card; JS clones the loop copy (same fix as the homepage, 2026-12-06).
rv_head, rv_tail = REVIEWS.split('<!-- Duplicate for infinite scroll -->', 1)
rv_tail = rv_tail[rv_tail.index('    </div>\n  </div>\n</section>'):]
REVIEWS = rv_head.rstrip() + '\n' + rv_tail
REVIEWS_JS = """<script>
(function(){var t=document.querySelector('.reviews .scroll-track');if(!t||t.dataset.looped)return;
Array.prototype.slice.call(t.children).forEach(function(c){var k=c.cloneNode(true);k.setAttribute('aria-hidden','true');t.appendChild(k);});t.dataset.looped='1';})();
</script>"""

PHONE = '(480) 639-4722'
def sms(body): return 'sms:4806394722?body=' + quote(body, safe='')
def esc(s): return html.escape(s, quote=True)
def strip_tags(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()

def credit_line(key, what):
    c = CREDITS[key]
    lic = c['license'].replace(' au', ' AU')
    artist = c['artist'].replace('  ', ' ').replace('MICHAEL JIROCH & …', 'Michael Jiroch (Panoramio)')
    date = c['date'].replace('Taken on\xa0', '').replace('Taken on ', '')
    return (f'Photo: {esc(what)}. By {esc(artist)}, {esc(date.split(" ")[0] if re.match(r"^\d{4}-", date) else date)}, '
            f'<a href="{c["page"]}" rel="noopener">Wikimedia Commons</a>, '
            f'<a href="{c["license_url"]}" rel="noopener license">{esc(lic)}</a>. Not an official resort or town photo, and not a partnership.')

EXTRA_CSS = """
<style>
/* Ski-trip place page (kitchen 2026-12-06): ghosted landmark, credited photos, clinician card. */
body{isolation:isolate}
.ghost-scene{position:fixed;inset:0;width:100%;height:100vh;max-width:none;object-fit:cover;object-position:right center;z-index:0;pointer-events:none;opacity:1;
  filter:brightness(.62) contrast(1.05) saturate(1.05);
  -webkit-mask-image:linear-gradient(to bottom left,#000 0%,rgba(0,0,0,.9) 18%,rgba(0,0,0,.66) 38%,rgba(0,0,0,.36) 58%,rgba(0,0,0,.12) 76%,transparent 92%);
  mask-image:linear-gradient(to bottom left,#000 0%,rgba(0,0,0,.9) 18%,rgba(0,0,0,.66) 38%,rgba(0,0,0,.36) 58%,rgba(0,0,0,.12) 76%,transparent 92%)}
.hero{background:transparent;position:relative;z-index:1}
.hero-inner,.phone-float{position:relative;z-index:2}
.hero-text{filter:drop-shadow(0 2px 18px rgba(0,0,0,.5))}
.hero h1{line-height:1.16;padding-bottom:.08em;overflow:visible}
.npc-atf-answer,.stats-band,.eeat-byline,main,.bottom-cta,.npc-site-footer,.section,.reviews,.vs-section,.clinician-line{position:relative;z-index:2}
.npc-atf-answer h2{font-family:Inter,-apple-system,BlinkMacSystemFont,sans-serif;font-size:13px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:#1d4ed8;margin:0 0 6px}
.npc-atf-answer p+p{margin-top:8px}
.place-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px;margin-top:28px}
.place-card{background:#fff;border:1px solid rgba(0,0,0,.08);border-radius:20px;overflow:hidden;display:flex;flex-direction:column}
.place-card img{width:100%;height:240px;object-fit:cover;display:block}
.place-card .pc-body{padding:20px 22px 22px}
.place-card h3{font-size:19px;line-height:1.3;color:#111114;margin:0 0 10px;font-weight:800}
.place-card p{font-size:15px;line-height:1.65;color:#3a3a40;margin:0 0 10px}
.place-card figcaption{font-size:12px;line-height:1.5;color:#6e6e73;margin-top:6px}
.place-card figcaption a,.credits-list a{color:var(--blue)}
.place-card figure{margin:0}
.clinician-card{display:flex;gap:22px;align-items:center;background:#fff;border:1px solid rgba(0,0,0,.08);border-radius:20px;padding:22px;margin:24px auto 0;max-width:760px;text-align:left}
.clinician-card img{width:128px;height:128px;border-radius:50%;object-fit:cover;border:3px solid var(--blue);flex-shrink:0}
.clinician-card p{margin:0 0 6px;font-size:15px;color:#3a3a40;line-height:1.55}
.clinician-card .name{font-weight:800;color:#111114;font-size:18px}
.credits-list{max-width:820px;margin:16px auto 0;padding:0 0 0 18px;font-size:13px;line-height:1.6;color:#3a3a40;text-align:left}
.credits-list li{margin:6px 0}
.altitude-note{max-width:740px;margin:18px auto 0;text-align:left;background:rgba(0,113,227,.06);border:1px solid rgba(0,113,227,.2);border-radius:14px;padding:16px 18px;font-size:15px;line-height:1.6;color:#2a2a30}
@media (max-width:760px){.place-grid{grid-template-columns:1fr}.place-card img{height:210px}.clinician-card{flex-direction:column;text-align:center}}
.skip-link{position:absolute;left:-999px;top:0}
.skip-link:focus{left:8px;top:8px;z-index:100000;background:#fff;color:#111;padding:8px 12px}
</style>
"""

LICENSE_LINE = '14 states, including Florida by telehealth registration'
CRED = 'MSN, APRN, FNP-C, AGACNP-BC'

def build(p):
    url = f"https://npcwoods.com/ski-trip-sick/{p['slug']}/"
    og = f"https://npcwoods.com/assets/img/share/ski-trip-sick-{p['slug']}-1200x630.jpg"
    body_sms = sms(p['sms'])
    title = f"{p['h1']} | NPCWoods"
    # JSON-LD
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in p['faq']]}
    biz_ld = {"@context": "https://schema.org", "@type": "MedicalBusiness", "@id": "https://npcwoods.com/#medical-business",
              "name": "NPCWoods Telemedicine", "url": url, "telephone": "+14806394722", "priceRange": "$59",
              "description": p['desc'],
              "areaServed": [{"@type": "City", "name": f"{p['city']}, {p['state']}"}, {"@type": "State", "name": p['state']}],
              "employee": {"@type": "Person", "name": "Chris Woods", "jobTitle": "Nurse Practitioner", "identifier": "1285125468",
                           "url": "https://npcwoods.com/about/"}}
    crumb_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://npcwoods.com/"},
        {"@type": "ListItem", "position": 2, "name": f"{p['state']} telemedicine", "item": p['state_url']},
        {"@type": "ListItem", "position": 3, "name": f"Sick in {p['city']}", "item": url}]}
    page_ld = {"@context": "https://schema.org", "@type": "MedicalWebPage", "url": url, "name": p['h1'],
               "lastReviewed": "2026-12-06",
               "author": {"@type": "Person", "name": "Chris Woods", "jobTitle": f"{CRED}, Nurse Practitioner", "url": "https://npcwoods.com/about/"},
               "reviewedBy": {"@type": "Person", "name": f"Chris Woods, {CRED}", "url": "https://npcwoods.com/credentials/"},
               "image": og}
    ld = '\n'.join(f'<script type="application/ld+json">\n{json.dumps(x, ensure_ascii=False)}\n</script>' for x in (biz_ld, page_ld, faq_ld, crumb_ld))

    head = f"""<!DOCTYPE html>
<html lang="en">
<head>
<!-- Health page: Meta Pixel, GTM, GA4, and Google Ads stay off (no BAA). The no-op fbq stub below keeps any injected pixel from loading. -->
<script>
window.fbq = function () {{}};
window.fbq.queue = [];
window.fbq.loaded = true;
window.fbq.version = '2.0';
window._fbq = window.fbq;
</script>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(p['desc'])}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/jpeg" href="https://npcwoods.com/wp-content/uploads/2026/03/npcwoods-logo.jpg">
<link rel="apple-touch-icon" href="https://npcwoods.com/wp-content/uploads/2026/03/npcwoods-logo.jpg">
<meta property="og:title" content="{esc(p['h1'])}">
<meta property="og:description" content="{esc(p['desc'])}">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="NPCWoods Telemedicine">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(p['og_alt'])}">
<meta property="article:modified_time" content="2026-12-06T00:00:00-05:00">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(p['h1'])}">
<meta name="twitter:description" content="{esc(p['desc'])}">
<meta name="twitter:image" content="{og}">
{ld}
{CHASSIS_CSS}{EXTRA_CSS}</head>
<body>
<img class="ghost-scene" src="{p['ghost']}" alt="" width="2000" height="{p['ghost_h']}" aria-hidden="true">
<a class="skip-link" href="#main">Skip to content</a>
"""
    header = HEADER.replace('sms:4806394722?body=Hi%20Chris%2C%20I%27d%20like%20to%20start%20a%20%2459%20visit', body_sms)

    bubbles = '\n'.join(f'            <div class="imsg-bubble {who}">{esc(t)}</div>' for who, t in p['thread'])
    hero = f"""
<!-- HERO -->
<section class="hero">
  <div class="hero-inner hero-split">
    <div class="hero-text">
      <div class="hero-kicker">
        <span class="hero-dot"></span>
        $59 Flat &nbsp;·&nbsp; No Waiting Room &nbsp;·&nbsp; {p['state']}
      </div>
      <h1>{esc(p['h1'])}</h1>
      <p class="hero-sub">{p['hero_sub']}</p>
      <div class="hero-actions">
        <a href="{body_sms}" class="btn-primary npc-sms-cta">Text Us Now: {PHONE}</a>
        <div class="npc-qr-cta" role="group" aria-label="Scan to text NPCWoods">
          <div class="npc-qr-code" data-sms="{body_sms}" aria-hidden="true"></div>
          <div class="npc-qr-meta">
            <span class="npc-qr-label">Scan to Text Us</span>
            <a class="npc-qr-phone" href="tel:+14806394722">{PHONE}</a>
            <span class="npc-qr-sub">$59 flat fee &middot; text to start</span>
          </div>
        </div>
        <a href="#how-it-works" class="btn-ghost">See how it works</a>
      </div>
      <div class="hero-trust">
        <span>🔒 HIPAA-Compliant</span>
        <span>⭐ 5.0 · 80+ Five-Star Google Reviews</span>
        <span>📍 For people physically in {p['state']}</span>
      </div>
    </div>
    <div class="phone-float">
      <div class="phone-frame">
        <div class="phone-notch"></div>
        <div class="phone-screen">
          <div class="imsg-header">
            <img src="https://npcwoods.com/wp-content/uploads/2026/04/chris-woods-headshot-160.webp" class="imsg-avatar" alt="Chris Woods, nurse practitioner">
            <div>
              <div class="imsg-name">Chris @ NPCWoods</div>
              <div class="imsg-status">● Available now</div>
            </div>
          </div>
          <div class="imsg-body">
            <div class="imsg-time">Tonight 8:41 PM</div>
{bubbles}
            <div class="imsg-rx">✓ Plan sent by text</div>
            <div class="imsg-time" style="margin-top:4px">8:52 PM</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>
"""
    answer = f"""<style>
  .npc-atf-answer {{ margin: 16px auto 24px; max-width: 65ch; padding: 18px 22px; border: 1px solid #dbe5f5; border-radius: 12px; background: #f8fbff; font-family: Inter, -apple-system, BlinkMacSystemFont, sans-serif; font-size: 1rem; line-height: 1.6; color: #25364f; }}
  .npc-atf-answer p {{ margin: 0; }}
  .npc-atf-answer a {{ color: #1d4ed8; font-weight: 600; }}
</style>
<div class="npc-atf-answer" data-npc-aeo="atf-answer" id="quick-answer">
  <h2>Quick answer</h2>
  <p>{p['answer']}</p>
  <p>Hurt on the mountain, short of breath, or confused at altitude? That needs 911 or the ER, not a text. <a href="#er-warning">See the warning signs</a>.</p>
</div>

<!-- STATS BAND -->
<div class="stats-band">
  <div class="stats-inner">
    <div class="stat"><div class="stat-n">$59</div><div class="stat-l">Flat, and only if I can treat you</div></div>
    <div class="stat"><div class="stat-n">14</div><div class="stat-l">States, including Florida by telehealth registration</div></div>
    <div class="stat"><div class="stat-n">By text</div><div class="stat-l">From the {p['stat_where']}</div></div>
  </div>
  <p class="rx-fee-note" style="max-width:var(--max);margin:20px auto 0;text-align:center;font-size:14px;color:var(--muted)">If you need a prescription, you pay your pharmacy for it. That's separate from the $59.</p>
</div>

<!-- EEAT Byline -->
<div class="eeat-byline" style="background:var(--panel-2);border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin:0 24px 24px;max-width:var(--max);margin-left:auto;margin-right:auto;font-size:13px;line-height:1.5;color:var(--body);">
  <p style="margin:0 0 8px 0;color:#fff;font-weight:600;">Written and clinically reviewed by <strong>Chris Woods, {CRED}</strong>, double board-certified Nurse Practitioner and founder of NPCWoods.</p>
  <p style="margin:0 0 4px 0;">For visitors who get sick on a ski trip in {p['city']}, {p['state']}. Not an official resort or town page, and not a partnership. <a href="https://npcwoods.com/about/" style="color:var(--blue-bright);text-decoration:underline;">About Chris</a> · <a href="https://npcwoods.com/credentials/" style="color:var(--blue-bright);text-decoration:underline;">Full credentials, NPI &amp; state licenses</a></p>
  <p style="margin:0;font-size:12px;color:var(--muted);">Last reviewed: <time datetime="2026-12-06">December 6, 2026</time></p>
</div>
"""
    cards = []
    for c in p['places']:
        cards.append(f"""      <article class="place-card">
        <figure>
          <img src="{c['img']}" alt="{esc(c['alt'])}" width="1400" height="{c['h']}" loading="lazy">
        </figure>
        <div class="pc-body">
          <h3>{esc(c['title'])}</h3>
          {''.join(f'<p>{x}</p>' for x in c['paras'])}
          <figcaption>{credit_line(c['key'], c['what'])}</figcaption>
        </div>
      </article>""")
    places = f"""
<!-- LOCAL LANDMARKS -->
<section id="around-town" class="section section-light dark-to-light">
  <div class="section-inner">
    <span class="section-kicker">Around {p['city']}</span>
    <h2 class="section-title">{p['places_title']}</h2>
    <p class="section-body">{p['places_intro']}</p>
    <div class="place-grid">
{chr(10).join(cards)}
    </div>
  </div>
</section>
"""
    vs = f"""
<!-- TEXT VISIT vs WALK-IN -->
<section class="vs-section" id="text-vs-walk-in" aria-label="Text visit compared to a walk-in clinic on a ski trip">
  <div class="vs-inner">
    <div class="vs-head">
      <span class="section-kicker">The honest comparison</span>
      <h2>Text visit vs. a walk-in clinic on a ski trip</h2>
      <p>Some things need a clinic. A lot of ski-trip sick days don't.</p>
    </div>
    <div class="vs-grid">
      <div class="vs-cell vs-corner"></div>
      <div class="vs-cell vs-us-head">NPCWoods text visit</div>
      <div class="vs-cell vs-them-head">Walk-in clinic</div>

      <div class="vs-cell vs-feature">Where you are</div>
      <div class="vs-cell vs-us"><span class="vs-check">✓</span>{p['vs_where']}</div>
      <div class="vs-cell vs-them">Drive, park, and wait in a lobby</div>

      <div class="vs-cell vs-feature">Price</div>
      <div class="vs-cell vs-us"><span class="vs-check">✓</span>$59 flat, only if I can treat you</div>
      <div class="vs-cell vs-them">Varies by clinic, so ask before you go</div>

      <div class="vs-cell vs-feature">Video or app</div>
      <div class="vs-cell vs-us"><span class="vs-check">✓</span>None. Just text</div>
      <div class="vs-cell vs-them">In person</div>

      <div class="vs-cell vs-feature">Who reads it</div>
      <div class="vs-cell vs-us"><span class="vs-check">✓</span>Me, Chris, every message</div>
      <div class="vs-cell vs-them">Whoever is on shift</div>

      <div class="vs-cell vs-feature">Injuries and X-rays</div>
      <div class="vs-cell vs-us">No. Go in person</div>
      <div class="vs-cell vs-them"><span class="vs-check">✓</span>Yes, that's what they're for</div>
    </div>
  </div>
</section>
"""
    how = f"""
<!-- HOW IT WORKS -->
<section id="how-it-works" class="section section-white">
  <div class="section-inner">
    <span class="section-kicker">How it works</span>
    <h2 class="section-title">Three texts from the {p['stat_where']}. That's it.</h2>
    <p class="section-body">No app, no portal, no video call. Just text.</p>
    <div class="bento">
      <div class="bento-card">
        <div class="step-num">1</div>
        <h3>Text Us</h3>
        <p>Text <a href="{body_sms}">{PHONE}</a>. Say you're in {p['city']}, {p['state']}, and what started. A parent or guardian runs the visit for a kid.</p>
      </div>
      <div class="bento-card">
        <div class="step-num">2</div>
        <img src="https://npcwoods.com/wp-content/uploads/2026/04/chris-woods-headshot-160.webp" class="chris-avatar" alt="Chris Woods NP">
        <h3>Chris Reviews</h3>
        <p>I read your message myself and ask a few quick follow-up questions. If it sounds like something that needs a clinic or the ER, I'll tell you straight.</p>
      </div>
      <div class="bento-card">
        <div class="step-num">3</div>
        <h3>Get a Plan</h3>
        <p>You get a clear plan by text. If a prescription fits, it goes to a pharmacy near where you're staying. A prescription is never promised.</p>
      </div>
    </div>
  </div>
</section>
"""
    symptoms = ''.join(f'<div class="symptom-card"><div class="symptom-icon">{i}</div><div><strong>{esc(a)}</strong><span>{esc(b)}</span></div></div>' for i, a, b in p['symptoms'])
    helps = f"""
<!-- WHAT I CAN HELP WITH -->
<section id="what-i-help-with" class="section section-light">
  <div class="section-inner" style="max-width:900px">
    <span class="section-kicker">Common ski-trip sick days</span>
    <h2 class="section-title">What I can help with by text in {p['city']}</h2>
    <p class="section-body">{p['help_intro']}</p>
    <div class="symptom-grid">{symptoms}</div>
    <div class="altitude-note"><strong>About the altitude:</strong> {p['altitude']}</div>
  </div>
</section>
"""
    er_items = '\n'.join(f'        <li>{x}</li>' for x in ER_ITEMS)
    er = f"""
<!-- ER WARNING -->
<section id="er-warning" class="section section-white">
  <div class="section-inner" style="max-width:740px;text-align:center">
    <span class="section-kicker">Safety first</span>
    <h2 class="section-title">When to call 911 or go to the ER instead</h2>
    <p class="section-body" style="max-width:100%">I'm a nurse practitioner, not a salesman. If something serious is going on, I want you seen in person, not texting me.</p>
    <div class="er-box" style="text-align:left">
      <h3>⚠ Call 911 or go to the ER now if any of these apply:</h3>
      <ul>
{er_items}
      </ul>
    </div>
    <p style="font-size:15px;color:var(--body);margin-top:20px;text-align:left"><strong>Injuries need in-person care.</strong> A text visit can't X-ray a wrist, check a knee, or look at a head injury. If you got hurt on the hill, get help from ski patrol, an ER, or an in-person clinic.</p>
    <p style="font-size:15px;color:var(--body);margin-top:12px;text-align:left"><strong>Mild altitude sickness</strong> is common the first day or two: a headache, poor sleep, low appetite, and feeling off. Rest, drink water, skip alcohol, and don't go higher. If it gets worse instead of better, go down in elevation and get seen in person.</p>
  </div>
</section>
"""
    fit = f"""
<!-- WHO IT'S FOR -->
<section id="who-its-for" class="section section-light">
  <div class="section-inner" style="max-width:900px">
    <span class="section-kicker">Is this right for you?</span>
    <h2 class="section-title">Who this is for (and who it isn't)</h2>
    <div class="fit-grid">
      <div class="fit-good">
        <div class="fit-label">Good fit ✓</div>
        <ul class="fit-list">
          <li>You're physically in {p['state']} right now, even if you live somewhere else</li>
          <li>A common illness: sinus, sore throat, cough, pink eye, UTI symptoms, a stomach bug, or a rash</li>
          <li>You can breathe fine, think clearly, and walk normally</li>
          <li>A parent or guardian texting for a kid</li>
        </ul>
      </div>
      <div class="fit-bad">
        <div class="fit-label">Needs in-person care ✗</div>
        <ul class="fit-list">
          <li>Any injury from skiing or riding, including a hit to the head</li>
          <li>Trouble breathing, chest pain, or confusion at altitude</li>
          <li>Altitude symptoms that are getting worse</li>
          <li>Anything that needs an exam, an X-ray, or stitches</li>
          <li>Requests for controlled substances. I don't prescribe them</li>
        </ul>
      </div>
    </div>
    <p style="font-size:13px;color:var(--muted);margin-top:16px;text-align:center">Not sure where you fall? Text me anyway. I'll point you to the right care.</p>
  </div>
</section>
"""
    faq_items = '\n'.join(f'      <div class="faq-item"><div class="faq-q">{esc(q)}</div><div class="faq-a"><p>{a}</p></div></div>' for q, a in p['faq'])
    faq = f"""
<!-- FAQ -->
<section id="faq" class="section section-white">
  <div class="section-inner" style="max-width:720px">
    <span class="section-kicker">FAQ</span>
    <h2 class="section-title" style="text-align:center;margin-bottom:36px">Common questions about getting sick in {p['city']}</h2>
    <div class="faq-list">
{faq_items}
    </div>
  </div>
</section>
"""
    who = f"""
<!-- WHO YOU'RE TEXTING -->
<section id="who-youre-texting" class="section section-light">
  <div class="section-inner" style="text-align:center">
    <span class="section-kicker">Who you're texting</span>
    <h2 class="section-title">A real nurse practitioner reads every text</h2>
    <div class="clinician-card">
      <img src="chris-woods-np.jpg" alt="Chris Woods, nurse practitioner, smiling with arms crossed" width="480" height="480" loading="lazy">
      <div>
        <p class="name">Chris Woods, {CRED}</p>
        <p>Double board-certified nurse practitioner and founder of NPCWoods. I'm licensed in {p['state']} as a nurse practitioner. The <a href="https://npcwoods.com/credentials/" style="color:var(--blue)">credentials page</a> lists {p['state']} with the {p['board']} and a verify link.</p>
        <p>NPI 1285125468. Licensed in 14 states, including Florida by telehealth registration (TPAN3355).</p>
      </div>
    </div>
  </div>
</section>
"""
    states = between(SRC, '<!-- STATES -->', '<!-- CITY UTI DOORS', include_end=False).replace(
        'If you live in any of these states, you can text us today.',
        f"What matters is where you are during the visit. This page is for people in {p['state']}. Traveling somewhere else? If you're in one of these states, you can text too.")
    more = ''.join(f'<a href="{u}" class="cross-link">{esc(t)}</a>' for t, u in p['more'])
    cross = f"""
<!-- MORE -->
<section class="section section-white">
  <div class="section-inner" style="text-align:center">
    <span class="section-kicker">Also helpful</span>
    <h2 class="section-title" style="margin-bottom:8px">More for travelers and {p['state']} visitors</h2>
    <div class="cross-wrap">{more}</div>
  </div>
</section>
"""
    cl = ''.join(f'<li>{credit_line(c["key"], c["what"])}{" Also used as the faded full-page background." if i == 0 else ""}</li>' for i, c in enumerate(p['places']))
    credits = f"""
<!-- PHOTO CREDITS -->
<section id="photo-credits" class="section section-light">
  <div class="section-inner" style="text-align:center">
    <span class="section-kicker">Photo credits</span>
    <h2 class="section-title" style="font-size:22px">Pictures on this page</h2>
    <ul class="credits-list">{cl}<li>Chris Woods: real photos of Chris, used with his permission.</li></ul>
    <p style="font-size:13px;color:var(--muted);margin-top:12px">Any sign or logo that appears inside a photo belongs to its owner. Showing it here is not a partnership and not permission to use the mark.</p>
  </div>
</section>
"""
    bottom = f"""
<!-- BOTTOM CTA -->
<section class="bottom-cta">
  <div class="bottom-cta-inner">
    <h2>{esc(p['bottom_h'])}</h2>
    <p>Text me what's going on. $59 flat, and you only pay if I can treat you. A real nurse practitioner, not a chatbot, reads every message.</p>
    <a href="{body_sms}" class="btn-primary npc-sms-cta" style="font-size:16px;padding:16px 32px">Text Us Now: {PHONE}</a>
    <div class="npc-qr-cta" role="group" aria-label="Scan to text NPCWoods">
      <div class="npc-qr-code" data-sms="{body_sms}" aria-hidden="true"></div>
      <div class="npc-qr-meta">
        <span class="npc-qr-label">Scan to Text Us</span>
        <a class="npc-qr-phone" href="tel:+14806394722">{PHONE}</a>
        <span class="npc-qr-sub">$59 flat fee &middot; text to start</span>
      </div>
    </div>
    <div class="bottom-trust-line">
      <span>🔒 HIPAA-Compliant &amp; Secure</span>
      <span>📍 You must be in {p['state']} during the visit</span>
      <span>🚫 No controlled substances</span>
    </div>
  </div>
</section>

<!-- CLINICIAN LINE -->
<div class="clinician-line" style="font-size:12px;line-height:1.6;">
  Clinically reviewed by <strong>Chris Woods, {CRED}</strong>, double board-certified Nurse Practitioner.<br>
  Licensed in 14 states, including Florida by telehealth registration (AZ, CO, CT, GA, ID, IA, MT, NV, NM, NC, OR, UT, WA, and FL TPAN3355). &bull; <a href="https://npcwoods.com/about/" style="color:var(--blue-bright);">About Chris</a> &bull; <a href="https://npcwoods.com/credentials/" style="color:var(--blue-bright);">Credentials</a> &bull; Last reviewed: <time datetime="2026-12-06">December 6, 2026</time>
</div>

</main>
"""
    out = (head + header + hero + answer + places + vs + REVIEWS + how + helps + er + fit + faq + who + states + cross + credits + bottom
           + '\n' + FOOTER + '\n\n' + FAQ_JS + '\n' + REVIEWS_JS + '\n' + QR + '</body>\n</html>\n')
    dest = REPO / 'landing-pages/ski-trip-sick' / p['slug'] / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(out, encoding='utf-8')
    print('wrote', dest, len(out), 'bytes;', 'title', len(title), 'desc', len(p['desc']))

ER_ITEMS = [
    'Chest pain, trouble breathing, or lips or fingertips turning blue',
    'Short of breath while resting, or a cough that brings up pink or frothy spit. At altitude this can mean fluid in the lungs',
    'Confusion, stumbling, trouble walking a straight line, or being very hard to wake up. At altitude this can mean swelling in the brain',
    'A severe headache that keeps getting worse, especially with vomiting',
    'Any hit to the head on the mountain with confusion, vomiting, a bad headache, or passing out, even if you wore a helmet',
    'A possible broken bone, a knee or ankle that won\u2019t hold weight, a shoulder that popped out, or a deep cut',
    'Skin that turns white, gray, waxy, hard, or numb (frostbite), or shivering that stops while you get confused or sleepy (hypothermia)',
    'Swelling of the lips, tongue, or throat, or trouble swallowing',
    'A stiff neck with a fever, or a baby under 3 months old with any fever',
]

COMMON_SYMPTOMS = [
    ('🤧', 'Sinus pressure and congestion', 'Dry mountain air and altitude make it worse'),
    ('😷', 'Sore throat and cough', 'The one that shows up after a long travel day'),
    ('👁️', 'Pink eye', 'Red, goopy eyes, often a kid in the condo'),
    ('🔥', 'UTI symptoms', 'Burning and urgency after a long drive or flight'),
    ('🤢', 'Stomach bug', 'Vomiting or diarrhea that started on the trip'),
    ('☀️', 'Cold sores and windburn', 'Sun and wind at altitude can set them off'),
    ('🛁', 'Hot tub rash and skin issues', 'Itchy bumps after the hot tub, or a new rash'),
]

PARK_CITY = dict(
    slug='park-city-ut', city='Park City', state='Utah', board='Utah Division of Professional Licensing',
    state_url='https://npcwoods.com/utah-telemedicine/',
    h1='Sick in Park City? Help is a text message away.',
    desc='Sick on a Park City ski trip? Text Chris Woods, a nurse practitioner licensed in Utah, from the condo or lodge. $59 flat, only if he can treat you. No video.',
    og_alt='Sick in Park City? Help is a text message away. Chris Woods, nurse practitioner, $59 text visit.',
    sms="Hi Chris, I'm in Park City, Utah on a ski trip and I'd like to start a $59 visit.",
    ghost='ghost-pc-main-street.jpg', ghost_h=1333,
    hero_sub="Stuck in the condo with sinus pressure, a sore throat, or a kid with pink eye? Text me, Chris Woods, a nurse practitioner licensed in Utah. $59 flat, no video, and you only pay if I can treat you.",
    thread=[('user', "Hey, we're up in Park City for the week. My sinuses have been pounding since we drove up and now my face hurts 😩"),
            ('chris', "Ugh, the dry air up here does that to a lot of people. Quick check: any fever over 102, swelling around your eye, or a stiff neck?"),
            ('user', "No, just pressure and stuffiness. I don't want to lose tomorrow on the mountain."),
            ('chris', "Got it. Here's your plan for tonight, and I'll check in tomorrow 🏔️")],
    answer=f"Yes. If you get sick on a ski trip in Park City, you can text Chris Woods, a nurse practitioner licensed in Utah, at <a href=\"{sms(chr(72)+'i Chris, I' + chr(39) + 'm in Park City, Utah on a ski trip and I' + chr(39) + 'd like to start a $59 visit.')}\">{PHONE}</a>. It's a $59 text visit from your condo, hotel, or the lodge. No video and no app, and you only pay if I can treat you. You must be physically in Utah during the visit, and a parent or guardian runs a visit for a kid.",
    stat_where='condo or the lodge',
    vs_where='Condo, hotel, lodge, or the car',
    places_title='Park City spots where a text beats a waiting room',
    places_intro='You came for the snow, not a lobby. Here is how a $59 text visit fits the places you already know.',
    places=[
        dict(key='pc-main-street', img='pc-main-street.jpg', h=933, alt='Main Street in Park City, Utah, with snow on the hills above the storefronts',
             what='Main Street, Park City, with snow on the hills', title='Main Street, after the last run',
             paras=["You came off the hill, walked Main Street for dinner, and by the time you got back to the condo your throat was on fire. Nobody wants to spend tomorrow morning in a waiting room across town.",
                    "Text me from the couch instead. I'll ask a few questions, and if a prescription fits, it goes to a pharmacy near where you're staying."]),
        dict(key='pc-main-night', img='pc-main-night.jpg', h=1043, alt='Looking down Main Street in Park City at night, with the storefronts lit up',
             what='Looking down Main Street, Park City, at night', title='Sick at the lodge after dark',
             paras=["It's 9 at night, the lights are on up and down Main, and someone in your group is in bed with chills. That's when a lot of my visits start: a text from a hotel room or a rental.",
                    "I read every message myself. You'll get a clear plan by text, and you can stay in bed."]),
        dict(key='pc-ski-jumps', img='pc-ski-jumps.jpg', h=933, alt='The Olympic ski jumps outside Park City, Utah, covered in snow',
             what='The Olympic ski jumps outside Park City in winter', title='Past the ski jumps, with a kid in the back seat',
             paras=["You know the big jumps on the drive in from Kimball Junction. This morning your seven-year-old woke up with red, crusty eyes, and you're not sure ski school should see them like that.",
                    "A parent or guardian can text me, describe what you see, and get a plan before lunch. Pink eye in the condo is one of the most common ski-week texts I get."]),
        dict(key='pc-trolley', img='pc-trolley.jpg', h=1050, alt='The free Park City trolley at the Old Town Transit Center in the snow',
             what='The free trolley at the Old Town Transit Center, Park City', title='No rental car? No problem',
             paras=["Plenty of people ride the free buses and the trolley around town and never rent a car. Getting across town to a clinic with a fever and no car is a hassle.",
                    "A text visit doesn't need a ride. You just need your phone and a pharmacy you can get to on the bus."]),
    ],
    help_intro='Park City sits around 7,000 feet, and the air is dry. A lot of people flying in from sea level feel it in their sinuses, their throat, and their sleep the first couple of days. These are the texts I see most on a ski trip.',
    symptoms=COMMON_SYMPTOMS,
    altitude="Park City is about 7,000 feet up, and many lodges and rentals sit even higher. A mild headache and poor sleep the first night or two are common. Shortness of breath at rest, confusion, or a headache that keeps getting worse is not a text. That's 911 or the ER.",
    bottom_h="Sick in Park City? Keep the trip. Text me.",
    more=[('Utah telemedicine', 'https://npcwoods.com/utah-telemedicine/'),
          ('Sick in Breckenridge', 'https://npcwoods.com/ski-trip-sick/breckenridge-co/'),
          ('Sick in Aspen', 'https://npcwoods.com/ski-trip-sick/aspen-co/'),
          ('All ski-trip pages', 'https://npcwoods.com/ski-trip-sick/'),
          ('Salt Lake ski day', 'https://npcwoods.com/salt-lake-ski-text-visit/'),
          ('Sick on vacation', 'https://npcwoods.com/sick-on-vacation-text-visit/'),
          ('Sinus infection', 'https://npcwoods.com/sinus-infection-treatment/'),
          ('Pink eye', 'https://npcwoods.com/pink-eye-treatment/'),
          ('Strep throat', 'https://npcwoods.com/strep-throat-treatment/'),
          ('UTI treatment', 'https://npcwoods.com/uti-treatment/'),
          ('Credentials', 'https://npcwoods.com/credentials/')],
)

BRECK = dict(
    slug='breckenridge-co', city='Breckenridge', state='Colorado', board='Colorado Board of Nursing (DORA)',
    state_url='https://npcwoods.com/colorado-telemedicine/',
    h1='Sick in Breckenridge? Help is a text message away.',
    desc='Sick on a Breckenridge ski trip? Text Chris Woods, a nurse practitioner licensed in Colorado, from the condo or hotel. $59 flat, only if he can treat you.',
    og_alt='Sick in Breckenridge? Text Chris. Chris Woods, nurse practitioner, $59 text visit.',
    sms="Hi Chris, I'm in Breckenridge, Colorado on a ski trip and I'd like to start a $59 visit.",
    ghost='ghost-br-town.jpg', ghost_h=1500,
    hero_sub="Sinus pressure at 9,600 feet, a sore throat after the drive up, or a kid with pink eye in the condo? Text me, Chris Woods, a nurse practitioner licensed in Colorado. $59 flat, no video, and you only pay if I can treat you.",
    thread=[('user', "We drove up from Denver yesterday. My head is stuffed up, my throat is raw, and I barely slept 😩"),
            ('chris', "Breck is 9,600 feet, so that's a rough first night for a lot of people. Any trouble breathing at rest, confusion, or a headache that keeps getting worse?"),
            ('user', "No, nothing like that. Just stuffy, sore, and tired."),
            ('chris', "Okay, good. Here's your plan for today, and text me if anything changes ❄️")],
    answer=f"Yes. If you get sick on a ski trip in Breckenridge, you can text Chris Woods, a nurse practitioner licensed in Colorado, at <a href=\"{sms(chr(72)+'i Chris, I' + chr(39) + 'm in Breckenridge, Colorado on a ski trip and I' + chr(39) + 'd like to start a $59 visit.')}\">{PHONE}</a>. It's a $59 text visit from your condo or hotel. No video and no app, and you only pay if I can treat you. You must be physically in Colorado during the visit, and a parent or guardian runs a visit for a kid.",
    stat_where='condo or hotel',
    vs_where='Condo, hotel, or the car',
    places_title='Breckenridge spots where a text beats a waiting room',
    places_intro='At 9,600 feet, a small cold can feel like a big one. Here is how a $59 text visit fits the places you already know.',
    places=[
        dict(key='br-town', img='br-town.jpg', h=1050, alt='Breckenridge, Colorado, in winter, with snowy ski runs on the mountain above town',
             what='Breckenridge in winter, seen from the Summit County Courthouse', title='Snow on the runs above town',
             paras=["You flew into Denver, drove up I-70 and over into Summit County, and now you're looking at the runs above town from a condo with a pounding head and a raw throat.",
                    "Text me before you give up a lift ticket day. I'll sort out what's a cold, what's the altitude, and what needs to be seen in person."]),
        dict(key='br-main-street', img='br-main-street.jpg', h=933, alt='Looking up North Main Street in Breckenridge, Colorado, with snow on the road',
             what='Looking up North Main Street, Breckenridge, in the snow', title='Main Street in the snow',
             paras=["You walked Main Street for dinner and woke up with sinus pressure so bad your teeth hurt. The dry air up here is hard on noses and throats.",
                    "Send me a text from the hotel. If a prescription fits, it goes to a pharmacy near where you're staying, and you keep the rest of the trip."]),
        dict(key='br-free-ride', img='br-free-ride.jpg', h=856, alt='The free town bus driving on North Main Street in Breckenridge in winter',
             what='The free town bus on North Main Street, Breckenridge', title='Riding the free bus with a fever',
             paras=["The free town buses get you to the lifts and back without a car. They aren't much fun with a fever and a kid who just threw up.",
                    "Skip the trip across town. A parent or guardian can text me from the condo and get a plan without leaving."]),
    ],
    help_intro='Breckenridge sits around 9,600 feet, one of the highest ski towns in the country. Dry air and thin air hit visitors hard the first couple of days. These are the texts I see most on a ski trip.',
    symptoms=COMMON_SYMPTOMS,
    altitude="Breckenridge is about 9,600 feet up, and it's common to feel it the first night or two: a mild headache, poor sleep, and low energy. Shortness of breath at rest, confusion, stumbling, or a headache that keeps getting worse is not a text. That's 911 or the ER.",
    bottom_h="Sick in Breckenridge? Keep the trip. Text me.",
    more=[('Colorado telemedicine', 'https://npcwoods.com/colorado-telemedicine/'),
          ('Sick in Park City', 'https://npcwoods.com/ski-trip-sick/park-city-ut/'),
          ('Sick in Aspen', 'https://npcwoods.com/ski-trip-sick/aspen-co/'),
          ('All ski-trip pages', 'https://npcwoods.com/ski-trip-sick/'),
          ('Sick on vacation', 'https://npcwoods.com/sick-on-vacation-text-visit/'),
          ('Travel telehealth', 'https://npcwoods.com/travel-telehealth-text-visit/'),
          ('Sinus infection', 'https://npcwoods.com/sinus-infection-treatment/'),
          ('Pink eye', 'https://npcwoods.com/pink-eye-treatment/'),
          ('Strep throat', 'https://npcwoods.com/strep-throat-treatment/'),
          ('UTI treatment', 'https://npcwoods.com/uti-treatment/'),
          ('Credentials', 'https://npcwoods.com/credentials/')],
)

def faq_for(p):
    c, s = p['city'], p['state']
    return [
        (f"Can I text a nurse practitioner if I get sick on a ski trip in {c}?",
         f"Yes. Text {PHONE} and say you're in {c}, {s}. It's a $59 text visit with Chris Woods, a nurse practitioner. No video and no app. You only pay if I can treat you. You must be physically in {s} during the visit."),
        (f"Is Chris licensed in {s}?",
         f"Yes. Chris Woods is licensed in {s} as a nurse practitioner. The credentials page lists {s} with the {p['board']} and a verify link. NPI 1285125468. NPCWoods covers 14 states, including Florida by telehealth registration."),
        (f"I don't live in {s}. Can I still text while I'm in {c}?",
         f"Yes. What matters is where you are during the visit, not where you live. If you're physically in {s} when you text, you can use it."),
        ("Can you help with a sinus flare-up at altitude?",
         "Often, yes. Dry mountain air and altitude make sinus pressure and congestion worse for a lot of visitors. I'll ask about fever, how long it's been going on, and any warning signs, then send you a plan by text."),
        ("My kid has pink eye in the condo. Can I text for them?",
         "Yes. A parent or guardian runs the visit for a kid. Tell me their age and what you're seeing, and I'll let you know whether it fits a text visit or needs to be seen in person."),
        (f"Can a prescription go to a pharmacy in {c}?",
         "If a prescription fits, I send it to a pharmacy you choose near where you're staying. A prescription is never promised, and I don't prescribe controlled substances."),
        ("Can you treat altitude sickness by text?",
         "I can talk through mild symptoms, like a headache and poor sleep the first night, and help you decide what to do next. Shortness of breath at rest, confusion, stumbling, or a headache that keeps getting worse needs 911 or the ER right away, and going down in elevation."),
        ("I got hurt skiing. Can I text you?",
         "No. Injuries need in-person care. If you hit your head, hurt a knee or wrist, or think something is broken, see ski patrol, go to an ER, or visit an in-person clinic."),
        ("How much does it cost?",
         "$59 flat. You only pay if I can treat you. No subscription and no video."),
    ]


ASPEN = dict(
    slug='aspen-co', city='Aspen', state='Colorado', board='Colorado Board of Nursing (DORA)',
    state_url='https://npcwoods.com/colorado-telemedicine/',
    h1='Sick in Aspen? Help is a text message away.',
    desc='Sick on an Aspen ski trip? Text Chris Woods, a nurse practitioner licensed in Colorado, from the condo or hotel. $59 flat, only if he can treat you.',
    og_alt='Sick in Aspen? Help is a text message away. Chris Woods, nurse practitioner, $59 text visit.',
    sms="Hi Chris, I'm in Aspen, Colorado on a ski trip and I'd like to start a $59 visit.",
    ghost='ghost-as-galena.jpg', ghost_h=1182,
    hero_sub="Stuck in the condo after the long drive in on Highway 82, with sinus pressure, a sore throat, or a kid with pink eye? Text me, Chris Woods, a nurse practitioner licensed in Colorado. $59 flat, no video, and you only pay if I can treat you.",
    thread=[('user', "We drove in on 82 this afternoon. My sinuses have been pounding since we got here and my throat is raw 😩"),
            ('chris', "That's a long winter drive, and Aspen sits around 8,000 feet, so the first night can be rough. Any trouble breathing at rest, confusion, or a headache that keeps getting worse?"),
            ('user', "No, just stuffy and sore. I don't want to lose tomorrow."),
            ('chris', "Got it. Here's your plan for tonight, and I'll check in tomorrow 🏔️")],
    answer=f"Yes. If you get sick on a ski trip in Aspen, you can text Chris Woods, a nurse practitioner licensed in Colorado, at <a href=\"{sms(chr(72)+'i Chris, I' + chr(39) + 'm in Aspen, Colorado on a ski trip and I' + chr(39) + 'd like to start a $59 visit.')}\">{PHONE}</a>. It's a $59 text visit from your condo or hotel. No video and no app, and you only pay if I can treat you. You must be physically in Colorado during the visit, and a parent or guardian runs a visit for a kid.",
    stat_where='condo or hotel',
    vs_where='Condo, hotel, or the car',
    places_title='Aspen spots where a text beats a waiting room',
    places_intro='You came for the snow, not a lobby. Here is how a $59 text visit fits the places you already know.',
    places=[
        dict(key='as-galena', img='as-galena.jpg', h=827, alt='Downtown Aspen, Colorado, with snow on the mountain above the brick buildings',
             what='South Galena Street in Aspen, with snow on the mountain above town', title='Downtown, with the mountain right there',
             paras=["You can see the mountain from the middle of town. You walked around after the last run, and by evening someone in your group is in the condo with a raw throat or a pounding head.",
                    "Text me from the room instead of giving up tomorrow. I'll ask a few questions, and if a prescription fits, it goes to a pharmacy near where you're staying."]),
        dict(key='as-cooper', img='as-cooper.jpg', h=1750, alt='The brick pedestrian mall on East Cooper Avenue in Aspen, with leftover snow and historic storefronts',
             what='The brick pedestrian mall on East Cooper Avenue, Aspen', title='The brick pedestrian mall',
             paras=["You came off the hill, walked the brick mall for dinner, and the dry air caught up with you on the walk back. Nobody wants to spend the next morning in a waiting room.",
                    "Send me a text from the couch. You'll get a clear plan by text, and you can stay in."]),
        dict(key='as-hwy82', img='as-hwy82.jpg', h=862, alt='Mount Sopris in winter, seen from Colorado Highway 82, the winter road into Aspen',
             what='Mount Sopris in winter, seen from Highway 82', title='The long way in, once the pass is closed',
             paras=["Independence Pass on Highway 82 is closed all winter, so you came in the long way down the valley, past the big snowy peak. That's a long drive even when everyone feels fine.",
                    "If someone is stuffed up, feverish, or a kid wakes up with pink eye after that trip, you shouldn't have to get back in the car for a lobby. Text me from the condo."]),
        dict(key='as-bus', img='as-bus.jpg', h=534, alt='A Roaring Fork Transportation Authority bus headed into Aspen in the snow',
             what='A valley bus headed into Aspen in the snow', title='No rental car? Take the bus',
             paras=["Plenty of people ride the valley buses and never rent a car. Getting across town with a fever, or a kid who just threw up, is a hassle.",
                    "A text visit doesn't need a ride. A parent or guardian can text me from the condo and get a plan without leaving."]),
    ],
    help_intro='Aspen sits around 8,000 feet, and the air is dry. A lot of people who flew into Denver and then drove the valley feel it in their sinuses, their throat, and their sleep the first couple of days. These are the texts I see most on a ski trip.',
    symptoms=COMMON_SYMPTOMS,
    altitude="Aspen is about 8,000 feet up, and many condos and hotels sit even a little higher. A mild headache and poor sleep the first night or two are common. Shortness of breath at rest, confusion, or a headache that keeps getting worse is not a text. That's 911 or the ER.",
    bottom_h="Sick in Aspen? Keep the trip. Text me.",
    more=[('Colorado telemedicine', 'https://npcwoods.com/colorado-telemedicine/'),
          ('Sick in Park City', 'https://npcwoods.com/ski-trip-sick/park-city-ut/'),
          ('Sick in Breckenridge', 'https://npcwoods.com/ski-trip-sick/breckenridge-co/'),
          ('All ski-trip pages', 'https://npcwoods.com/ski-trip-sick/'),
          ('Sick on vacation', 'https://npcwoods.com/sick-on-vacation-text-visit/'),
          ('Travel telehealth', 'https://npcwoods.com/travel-telehealth-text-visit/'),
          ('Sinus infection', 'https://npcwoods.com/sinus-infection-treatment/'),
          ('Pink eye', 'https://npcwoods.com/pink-eye-treatment/'),
          ('Strep throat', 'https://npcwoods.com/strep-throat-treatment/'),
          ('UTI treatment', 'https://npcwoods.com/uti-treatment/'),
          ('Credentials', 'https://npcwoods.com/credentials/')],
)


def build_hub():
    """/ski-trip-sick/ hub: same chassis, links to the three town pages (kitchen 2026-12-06)."""
    url = "https://npcwoods.com/ski-trip-sick/"
    og = "https://npcwoods.com/assets/img/share/ski-trip-sick-1200x630.jpg"
    h1 = "Sick on a ski trip? Help is a text message away."
    title = "Sick on a Ski Trip? Help Is a Text Message Away | NPCWoods"
    desc = "Sick on a ski trip in Utah or Colorado? Text Chris Woods, a nurse practitioner, from the condo or hotel. $59 flat, only if he can treat you."
    sms_body = "Hi Chris, I'm on a ski trip and I'd like to start a $59 visit."
    body_sms = sms(sms_body)
    towns = [
        ("Sick in Park City?", "Utah", "park-city-ut", "Main Street, the condo, and a sore throat. Here is how a $59 text visit fits a Park City ski trip."),
        ("Sick in Breckenridge?", "Colorado", "breckenridge-co", "Sinus pressure at 9,600 feet is no fun. Here is how a $59 text visit fits a Breckenridge ski trip."),
        ("Sick in Aspen?", "Colorado", "aspen-co", "Back at the condo after the long drive in? Here is how a $59 text visit fits an Aspen ski trip."),
    ]
    biz_ld = {"@context": "https://schema.org", "@type": "MedicalBusiness", "@id": "https://npcwoods.com/#medical-business",
              "name": "NPCWoods Telemedicine", "url": url, "telephone": "+14806394722", "priceRange": "$59",
              "description": desc,
              "areaServed": [{"@type": "State", "name": "Utah"}, {"@type": "State", "name": "Colorado"}],
              "employee": {"@type": "Person", "name": "Chris Woods", "jobTitle": "Nurse Practitioner", "identifier": "1285125468",
                           "url": "https://npcwoods.com/about/"}}
    list_ld = {"@context": "https://schema.org", "@type": "CollectionPage", "url": url, "name": h1, "description": desc,
               "lastReviewed": "2026-12-06", "image": og,
               "reviewedBy": {"@type": "Person", "name": f"Chris Woods, {CRED}", "url": "https://npcwoods.com/credentials/"},
               "mainEntity": {"@type": "ItemList", "itemListElement": [
                   {"@type": "ListItem", "position": i + 1, "name": t, "url": f"https://npcwoods.com/ski-trip-sick/{sl}/"}
                   for i, (t, _st, sl, _d) in enumerate(towns)]}}
    crumb_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://npcwoods.com/"},
        {"@type": "ListItem", "position": 2, "name": "Sick on a ski trip", "item": url}]}
    ld = '\n'.join(f'<script type="application/ld+json">\n{json.dumps(x, ensure_ascii=False)}\n</script>' for x in (biz_ld, list_ld, crumb_ld))
    head = f"""<!DOCTYPE html>
<html lang="en">
<head>
<!-- Health page: Meta Pixel, GTM, GA4, and Google Ads stay off (no BAA). The no-op fbq stub below keeps any injected pixel from loading. -->
<script>
window.fbq = function () {{}};
window.fbq.queue = [];
window.fbq.loaded = true;
window.fbq.version = '2.0';
window._fbq = window.fbq;
</script>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/jpeg" href="https://npcwoods.com/wp-content/uploads/2026/03/npcwoods-logo.jpg">
<link rel="apple-touch-icon" href="https://npcwoods.com/wp-content/uploads/2026/03/npcwoods-logo.jpg">
<meta property="og:title" content="{esc(h1)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="NPCWoods Telemedicine">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Sick on a ski trip? Help is a text message away. Chris Woods, nurse practitioner, $59 text visit.">
<meta property="article:modified_time" content="2026-12-06T00:00:00-05:00">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(h1)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{og}">
{ld}
{CHASSIS_CSS}{EXTRA_CSS}</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
"""
    header = HEADER.replace('sms:4806394722?body=Hi%20Chris%2C%20I%27d%20like%20to%20start%20a%20%2459%20visit', body_sms)
    hero = f"""
<!-- HERO -->
<section class="hero">
  <div class="hero-inner">
    <div class="hero-kicker">
      <span class="hero-dot"></span>
      $59 Flat &nbsp;·&nbsp; No Waiting Room &nbsp;·&nbsp; Utah &amp; Colorado
    </div>
    <h1>{esc(h1)}</h1>
    <p class="hero-sub">Stuck in the condo with sinus pressure, a sore throat, or a kid with pink eye? Text me, Chris Woods, a nurse practitioner. $59 flat, no video, and you only pay if I can treat you.</p>
    <div class="hero-actions">
      <a href="{body_sms}" class="btn-primary npc-sms-cta">Text Us Now: {PHONE}</a>
      <div class="npc-qr-cta" role="group" aria-label="Scan to text NPCWoods">
        <div class="npc-qr-code" data-sms="{body_sms}" aria-hidden="true"></div>
        <div class="npc-qr-meta">
          <span class="npc-qr-label">Scan to Text Us</span>
          <a class="npc-qr-phone" href="tel:+14806394722">{PHONE}</a>
          <span class="npc-qr-sub">$59 flat fee &middot; text to start</span>
        </div>
      </div>
      <a href="#towns" class="btn-ghost">Pick your ski town</a>
    </div>
    <div class="hero-trust">
      <span>🔒 HIPAA-Compliant</span>
      <span>⭐ 5.0 · 80+ Five-Star Google Reviews</span>
      <span>📍 For people physically in Utah or Colorado</span>
    </div>
  </div>
</section>
"""
    stats = """
<!-- STATS BAND -->
<div class="stats-band">
  <div class="stats-inner">
    <div class="stat"><div class="stat-n">$59</div><div class="stat-l">Flat, and only if I can treat you</div></div>
    <div class="stat"><div class="stat-n">14</div><div class="stat-l">States, including Florida by telehealth registration</div></div>
    <div class="stat"><div class="stat-n">By text</div><div class="stat-l">From the condo, hotel, or lodge</div></div>
  </div>
  <p class="rx-fee-note" style="max-width:var(--max);margin:20px auto 0;text-align:center;font-size:14px;color:var(--muted)">If you need a prescription, you pay your pharmacy for it. That's separate from the $59.</p>
</div>
"""
    cards = '\n'.join(f"""      <article class="place-card">
        <div class="pc-body">
          <h3>{esc(t)}</h3>
          <p><strong>{st} ski trip</strong></p>
          <p>{d}</p>
          <p><a class="btn-primary" style="display:inline-block;padding:12px 22px;font-size:15px" href="https://npcwoods.com/ski-trip-sick/{sl}/">See the {esc(t.replace('Sick in ', '').rstrip('?'))} page</a></p>
        </div>
      </article>""" for t, st, sl, d in towns)
    pick = f"""
<!-- TOWNS -->
<main id="main">
<section id="towns" class="section section-light dark-to-light">
  <div class="section-inner">
    <span class="section-kicker">Pick your ski town</span>
    <h2 class="section-title">Where are you staying?</h2>
    <p class="section-body">Each page shows how a text visit fits that town, which state I'm licensed in there, and when to skip the text and go in person. What matters is where you are during the visit.</p>
    <div class="place-grid">
{cards}
    </div>
  </div>
</section>
"""
    er_items = '\n'.join(f'        <li>{x}</li>' for x in ER_ITEMS)
    er = f"""
<!-- ER WARNING -->
<section id="er-warning" class="section section-white">
  <div class="section-inner" style="max-width:740px;text-align:center">
    <span class="section-kicker">Safety first</span>
    <h2 class="section-title">When to call 911 or go to the ER instead</h2>
    <p class="section-body" style="max-width:100%">I'm a nurse practitioner, not a salesman. If something serious is going on, I want you seen in person, not texting me.</p>
    <div class="er-box" style="text-align:left">
      <h3>⚠ Call 911 or go to the ER now if any of these apply:</h3>
      <ul>
{er_items}
      </ul>
    </div>
    <p style="font-size:15px;color:var(--body);margin-top:20px;text-align:left"><strong>Injuries need in-person care.</strong> A text visit can't X-ray a wrist, check a knee, or look at a head injury. If you got hurt on the hill, get help from ski patrol, an ER, or an in-person clinic.</p>
  </div>
</section>
"""
    more_links = [('Utah telemedicine', 'https://npcwoods.com/utah-telemedicine/'),
                  ('Colorado telemedicine', 'https://npcwoods.com/colorado-telemedicine/'),
                  ('Sick on vacation', 'https://npcwoods.com/sick-on-vacation-text-visit/'),
                  ('Travel telehealth', 'https://npcwoods.com/travel-telehealth-text-visit/'),
                  ('Credentials', 'https://npcwoods.com/credentials/')]
    more = ''.join(f'<a href="{u}" class="cross-link">{esc(t)}</a>' for t, u in more_links)
    cross = f"""
<!-- MORE -->
<section class="section section-light">
  <div class="section-inner" style="text-align:center">
    <span class="section-kicker">Also helpful</span>
    <h2 class="section-title" style="margin-bottom:8px">More for travelers</h2>
    <div class="cross-wrap">{more}</div>
  </div>
</section>

<!-- CLINICIAN LINE -->
<div class="clinician-line" style="font-size:12px;line-height:1.6;">
  Clinically reviewed by <strong>Chris Woods, {CRED}</strong>, double board-certified Nurse Practitioner.<br>
  Licensed in 14 states, including Florida by telehealth registration (AZ, CO, CT, GA, ID, IA, MT, NV, NM, NC, OR, UT, WA, and FL TPAN3355). &bull; <a href="https://npcwoods.com/about/" style="color:var(--blue-bright);">About Chris</a> &bull; <a href="https://npcwoods.com/credentials/" style="color:var(--blue-bright);">Credentials</a>
</div>

</main>
"""
    bottom = f"""
<!-- BOTTOM CTA -->
<section class="bottom-cta">
  <div class="bottom-cta-inner">
    <h2>Sick on a ski trip? Keep the trip. Text me.</h2>
    <p>Text me what's going on. $59 flat, and you only pay if I can treat you. A real nurse practitioner, not a chatbot, reads every message.</p>
    <a href="{body_sms}" class="btn-primary npc-sms-cta" style="font-size:16px;padding:16px 32px">Text Us Now: {PHONE}</a>
    <div class="npc-qr-cta" role="group" aria-label="Scan to text NPCWoods">
      <div class="npc-qr-code" data-sms="{body_sms}" aria-hidden="true"></div>
      <div class="npc-qr-meta">
        <span class="npc-qr-label">Scan to Text Us</span>
        <a class="npc-qr-phone" href="tel:+14806394722">{PHONE}</a>
        <span class="npc-qr-sub">$59 flat fee &middot; text to start</span>
      </div>
    </div>
    <div class="bottom-trust-line">
      <span>🔒 HIPAA-Compliant &amp; Secure</span>
      <span>📍 You must be in Utah or Colorado during the visit</span>
      <span>🚫 No controlled substances</span>
    </div>
  </div>
</section>
"""
    out = head + header + hero + stats + pick + er + cross + bottom + '\n' + FOOTER + '\n\n' + QR + '</body>\n</html>\n'
    dest = REPO / 'landing-pages/ski-trip-sick/index.html'
    dest.write_text(out, encoding='utf-8')
    print('wrote', dest, len(out), 'bytes;', 'title', len(title), 'desc', len(desc))


for P in (PARK_CITY, BRECK, ASPEN):
    P['faq'] = faq_for(P)
    build(P)
build_hub()

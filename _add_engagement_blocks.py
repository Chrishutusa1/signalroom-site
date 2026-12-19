"""Add "what next" engagement blocks to every episode page, and site-wide
footer/script wiring for engagement tracking.

Per episode page (between <!-- engagement:start --> and <!-- engagement:end -->,
so reruns replace the block instead of stacking it):
  * Keep listening: 3 related episodes from the same topic (TOPICS in
    _generate_topic_cards.py), newest first, falling back to other topics.
  * One Hutchins Data Strategy Consultants offer matched to the topic,
    linked with UTM tags so HDSC analytics can attribute the visit.
  * A Your Screen Test block for listeners who want to host their own show.
  The block goes right after the episode notes/sidebar section, before the
  book aside, transcript and newsletter sections.

Site-wide (every *.html):
  * Footer gets "Sponsor the Show" next to "Be a Guest" when it is missing.
  * /js/engagement.js is loaded before </body> (GA4 click events for
    Screen Test, HDSC and sponsor links).

Dry-run by default; --apply writes. Stdlib only.
"""
import glob
import html
import re
import sys

APPLY = "--apply" in sys.argv
SITE = "https://signalroompodcast.com"
JS_TAG = '<script src="/js/engagement.js?v=20261219" defer></script>'
START, END = "<!-- engagement:start -->", "<!-- engagement:end -->"

HDSC_UTM = "utm_source=signalroompodcast.com&amp;utm_medium=referral&amp;utm_campaign=episode-offer&amp;utm_content={slug}"
OFFERS = {
    "healthcare-ai-strategy": dict(
        url="https://hutchinsdatastrategy.com/services/strategy-implementation",
        heading="Turning an AI strategy into results?",
        body="Hutchins Data Strategy Consultants helps health systems define responsibilities, plan pilots, coordinate change, and review progress against agreed measures.",
        cta="See strategy implementation support"),
    "ai-ethics-governance": dict(
        url="https://hutchinsdatastrategy.com/services/ai-governance",
        heading="Building AI governance your board can rely on?",
        body="Hutchins Data Strategy Consultants works with health system executives and boards on decision rights, model inventories, review cadences, and independent vendor review.",
        cta="See AI governance consulting"),
    "healthcare-data-security": dict(
        url="https://hutchinsdatastrategy.com/services/ai-and-data-readiness",
        heading="Is your data ready for AI?",
        body="Hutchins Data Strategy Consultants helps health systems identify gaps, prioritize investments, and define what an AI initiative needs before implementation.",
        cta="See AI and data readiness consulting"),
    "clinical-ai-patient-care": dict(
        url="https://hutchinsdatastrategy.com/services/operational-clinical-integration",
        heading="Bringing AI into clinical workflows?",
        body="Hutchins Data Strategy Consultants examines workflows, clarifies handoffs, and plans changes with the clinical and operational teams who will use them.",
        cta="See clinical and operational integration consulting"),
}
DEFAULT_TOPIC = "healthcare-ai-strategy"


def load_topics():
    src = open("_generate_topic_cards.py", encoding="utf-8").read()
    body = src[src.index("TOPICS = {"):]
    topics, order = {}, []
    for m in re.finditer(r'^    "([a-z-]+)": \[(.*?)^    \],', body, re.S | re.M):
        key = m.group(1)
        items = re.findall(r'slug="([^"]+)".*?card_title="([^"]+)"', m.group(2), re.S)
        topics[key] = items
        for slug, title in items:
            if slug not in [s for s, _ in order]:
                order.append((slug, title))
    return topics, order


def og_image(slug):
    try:
        t = open(f"episodes/{slug}.html", encoding="utf-8").read()
    except FileNotFoundError:
        return None
    m = re.search(r'<meta property="og:image" content="([^"]+)"', t)
    return m.group(1) if m else None


def card(slug, title):
    img = og_image(slug)
    img_html = (f'<img src="{img}" alt="{title}" loading="lazy" decoding="async" width="1280" height="720" '
                'style="width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:8px;display:block;margin-bottom:.6rem;">') if img else ""
    return (f'<a href="/episodes/{slug}" data-engage="related-episode" '
            'style="display:block;text-decoration:none;color:var(--navy,#1A1A2E);">'
            f'{img_html}<span style="font-weight:700;font-size:.95rem;line-height:1.35;">{title}</span></a>')


def block(slug, topic, related):
    offer = OFFERS[topic]
    cards = "".join(card(s, t) for s, t in related)
    offer_url = f'{offer["url"]}?{HDSC_UTM.format(slug=slug)}'
    return f"""{START}
<section class="section episode-next" aria-labelledby="keep-listening-title" style="padding-top:var(--space-lg);">
  <div class="container" style="max-width:960px;">
    <h2 id="keep-listening-title" style="margin-bottom:1rem;">Keep listening</h2>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1.25rem;margin-bottom:2rem;">{cards}</div>
    <p style="margin:0 0 2rem;"><a href="/episodes" data-engage="all-episodes" style="font-weight:700;">Browse all episodes</a> &middot; <a href="https://www.youtube.com/@SignalRoomPodcast?sub_confirmation=1" target="_blank" rel="noopener" data-engage="youtube-subscribe" style="font-weight:700;">Subscribe on YouTube</a></p>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1.25rem;">
      <div style="background:#F4F1F7;border-radius:12px;padding:1.5rem;">
        <span class="section-label">For health system leaders</span>
        <h3 style="margin:.4rem 0 .6rem;font-size:1.15rem;">{offer["heading"]}</h3>
        <p style="margin:0 0 1rem;color:#4A4458;">{offer["body"]}</p>
        <a href="{offer_url}" class="btn btn-primary" target="_blank" rel="noopener" data-engage="hdsc-offer">{offer["cta"]}</a>
      </div>
      <div style="background:#F4F1F7;border-radius:12px;padding:1.5rem;">
        <span class="section-label">Your Screen Test</span>
        <h3 style="margin:.4rem 0 .6rem;font-size:1.15rem;">Ever thought about hosting your own show?</h3>
        <p style="margin:0 0 1rem;color:#4A4458;">Try the host chair before you commit: two private coaching sessions, live production, and a finished 10 to 15 minute pilot episode for $299.</p>
        <a href="/your-screen-test" class="btn btn-primary" data-engage="screen-test">See how Your Screen Test works</a>
      </div>
    </div>
  </div>
</section>
{END}
"""


def insert_point(t):
    lay = t.find('class="episode-layout"')
    if lay < 0:
        return -1
    cands = [t.find(m, lay) for m in ('<aside aria-label="Book', '<section class="episode-transcript"',
                                      '<section class="section"><div class="container"><div class="newsletter-cta"',
                                      '<section class="newsletter-signup-section"', '<footer')]
    cands = [c for c in cands if c > 0]
    return min(cands) if cands else -1


STOP = set("a an the and or of to in for on with is are be your you we our how why what when who it its at by from not can do does ai healthcare health hospital hospitals ep part".split())
KEYWORD_TOPICS = [
    ("ai-ethics-governance", ("governance", "ethic", "shadow", "leadership", "trust", "legal", "oversight", "responsible")),
    ("healthcare-data-security", ("security", "cyber", "privacy", "data", "interoperab", "leak", "bias", "secure", "verification", "explainab")),
    ("clinical-ai-patient-care", ("clinical", "patient", "nurse", "physician", "care", "medicine", "emergency", "cancer", "trial", "telemedicine", "medical")),
]


def episode_index():
    """slug -> dict(title, date) for every episode page that has an og:image."""
    eps = {}
    for f in glob.glob("episodes/*.html"):
        slug = f.replace("\\", "/").split("/")[-1][:-5]
        if slug == "season-2-trailer":
            continue
        t = open(f, encoding="utf-8").read()
        m = re.search(r'<meta property="og:title" content="([^"]+)"', t)
        d = re.search(r'"datePublished":\s*"([0-9-]+)', t)
        if not m or not og_image(slug):
            continue
        title = html.unescape(m.group(1)).split(" | ")[0].strip()
        eps[slug] = dict(title=html.escape(title, quote=True), date=d.group(1) if d else "")
    return eps


def tokens(s):
    return {w for w in re.findall(r"[a-z]+", html.unescape(s).lower()) if w not in STOP and len(w) > 2}


def main():
    topics, _ = load_topics()
    slug_topic = {}
    for key in topics:
        for s, _ in topics[key]:
            slug_topic.setdefault(s, key)
    eps = episode_index()

    def topic_of(slug, title):
        if slug in slug_topic:
            return slug_topic[slug]
        text = (slug + " " + title).lower()
        for key, words in KEYWORD_TOPICS:
            if any(w in text for w in words):
                return key
        return DEFAULT_TOPIC

    changed = 0
    for f in sorted(glob.glob("episodes/*.html")):
        slug = f.replace("\\", "/").split("/")[-1][:-5]
        t = open(f, encoding="utf-8").read()
        t = re.sub(re.escape(START) + ".*?" + re.escape(END) + "\n?", "", t, flags=re.S)
        own_title = eps.get(slug, {}).get("title", slug.replace("-", " "))
        topic = topic_of(slug, own_title)
        mine = tokens(slug + " " + own_title)
        scored = []
        for s, e in eps.items():
            if s == slug:
                continue
            score = 3 * (topic_of(s, e["title"]) == topic) + 2 * len(mine & tokens(s + " " + e["title"]))
            scored.append((score, e["date"], s))
        scored.sort(reverse=True)
        related = [(s, eps[s]["title"]) for _, _, s in scored[:3]]
        pos = insert_point(t)
        if pos < 0 or len(related) < 3:
            print(f"SKIP {slug}: insert point {pos}, related {len(related)}")
            continue
        new = t[:pos] + block(slug, topic, related) + t[pos:]
        changed += 1
        print(f"{slug}: topic={topic} related={[s for s, _ in related]}")
        if APPLY:
            open(f, "w", encoding="utf-8", newline="").write(new)
    # site-wide footer + script
    site_changed = 0
    for f in glob.glob("**/*.html", recursive=True):
        if f.startswith(("app", "node_modules")):
            continue
        t = open(f, encoding="utf-8").read()
        orig = t
        fm = re.search(r"<footer.*?</footer>", t, re.S)
        if fm and 'href="/sponsor"' not in fm.group(0) and '<li><a href="/be-a-guest">Be a Guest</a></li>' in fm.group(0):
            foot = fm.group(0).replace('<li><a href="/be-a-guest">Be a Guest</a></li>',
                                       '<li><a href="/be-a-guest">Be a Guest</a></li>\n            <li><a href="/sponsor">Sponsor the Show</a></li>', 1)
            t = t[:fm.start()] + foot + t[fm.end():]
        if "/js/engagement.js" not in t and "</body>" in t and "G-RZNHLJSRW3" in t:
            t = t.replace("</body>", JS_TAG + "\n</body>", 1)
        if t != orig:
            site_changed += 1
            if APPLY:
                open(f, "w", encoding="utf-8", newline="").write(t)
    print(f"episode blocks: {changed}; site-wide files changed: {site_changed}; {'APPLIED' if APPLY else 'dry run'}")


if __name__ == "__main__":
    main()

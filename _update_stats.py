"""
_update_stats.py — keep the homepage stat bar + guest counts in sync with the site.

Derives the numbers from the repo itself (no API keys, never stale relative to content):
  - Episode count   = episodes/*.html pages whose publication date has arrived
  - Guest count     = unique people in guests.html (repeat guests count once,
                    "A &amp; B" cards count as two people)

Rewrites the count tokens in index.html, guests.html, about.html, and
be-a-guest.html. Idempotent.
Run from the repo root after adding/removing an episode (the add-podcast-episode flow
should call this). Gitignored local helper, same convention as _pathb_sweep.py.
"""
import glob
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent

# Update these together when platform dashboards are refreshed. The script writes
# the same display values to every public proof block so pages cannot drift.
TOTAL_REACH_DISPLAY = "89.6K+"
IAB_DOWNLOADS_DISPLAY = "5,694"

now = datetime.now(timezone.utc)

episode_pages = []
for episode_path in (ROOT / "episodes").glob("*.html"):
    episode_html = episode_path.read_text(encoding="utf-8")
    number_match = re.search(r'"episodeNumber"\s*:\s*"?(\d+)"?', episode_html)
    if number_match:
        date_match = re.search(r'"datePublished"\s*:\s*"([^"]+)"', episode_html)
        if not date_match:
            raise SystemExit(f"ERROR: missing datePublished in {episode_path.name}")
        published = datetime.fromisoformat(date_match.group(1).replace("Z", "+00:00"))
        if published.tzinfo is None:
            published = published.replace(tzinfo=timezone.utc)
        if published > now:
            continue
        episode_pages.append((int(number_match.group(1)), episode_path.stem))
if not episode_pages:
    raise SystemExit("ERROR: no episodeNumber metadata found in episodes/*.html")
latest_episode_number, latest_episode_slug = max(episode_pages)
ep_count = len(episode_pages)

guests_html = (ROOT / "guests.html").read_text(encoding="utf-8")
names = re.findall(r'class="guest-card-name">([^<]+)</h3>', guests_html)
guest_count = len({person.strip() for n in names for person in n.split("&amp;")})

# --- index.html ---
idx_path = ROOT / "index.html"
idx = idx_path.read_text(encoding="utf-8")
idx, n1 = re.subn(r'(id="episode-count">)\d+\+?(<)', rf'\g<1>{ep_count}\g<2>', idx)
idx, n2 = re.subn(r'(id="guest-count">)\d+\+?(<)', rf'\g<1>{guest_count}\g<2>', idx)
idx, n10 = re.subn(r'(id="reach-count">)[^<]+(<)', rf'\g<1>{TOTAL_REACH_DISPLAY}\g<2>', idx)
idx, n11 = re.subn(r'(id="download-count">)[^<]+(<)', rf'\g<1>{IAB_DOWNLOADS_DISPLAY}\g<2>', idx)
# ("See All N Episodes" was a synced phrase until 07bbd28 reworded the hero CTA
# to the count-less "View All Episodes" - no longer a sync target.)
idx, n4 = re.subn(r'\d+ episodes published to date', f'{ep_count} episodes published to date', idx)
idx, n3 = re.subn(
    r'(<a href=")[^"]+(" class="btn btn-outline" id="current-episode-cta">)Watch Current Episode(</a>)',
    rf'\g<1>/episodes/{latest_episode_slug}\g<2>Watch Current Episode\g<3>',
    idx,
)

# --- guests.html (og:description + hero copy both say "N healthcare AI practitioners") ---
gh, n5 = re.subn(r'\d+ healthcare AI practitioners', f'{guest_count} healthcare AI practitioners', guests_html)

# --- about.html ---
about_path = ROOT / "about.html"
about = about_path.read_text(encoding="utf-8")
about, n6 = re.subn(
    r'(<div class="stat-number">)\d+(</div>\s*<div class="stat-label">Healthcare AI Leaders Interviewed</div>)',
    rf'\g<1>{guest_count}\g<2>',
    about,
)
about, n7 = re.subn(
    r'across \d+ episodes',
    f'across {ep_count} episodes',
    about,
)

# --- be-a-guest.html ---
guest_page_path = ROOT / "be-a-guest.html"
guest_page = guest_page_path.read_text(encoding="utf-8")
guest_page, n8 = re.subn(
    r'\d+ episodes featuring \d+ founders',
    f'{ep_count} episodes featuring {guest_count} founders',
    guest_page,
)
guest_page, n9 = re.subn(
    r'(<div class="stat-number">)\d+(</div>\s*<div class="stat-label">Episodes, Weekly Since Nov 2025</div>)',
    rf'\g<1>{ep_count}\g<2>',
    guest_page,
)
guest_page, n12 = re.subn(
    r'(<div class="stat-number">)[^<]+(</div>\s*<div class="stat-label">Total Views &amp; Plays</div>)',
    rf'\g<1>{TOTAL_REACH_DISPLAY}\g<2>',
    guest_page,
)
guest_page, n13 = re.subn(
    r'(<div class="stat-number">)[^<]+(</div>\s*<div class="stat-label">IAB-Certified Downloads</div>)',
    rf'\g<1>{IAB_DOWNLOADS_DISPLAY}\g<2>',
    guest_page,
)

print(f"episodes={ep_count} guests={guest_count} latest=episode-{latest_episode_number}:{latest_episode_slug}")
print(f"index.html: episode-count={n1} guest-count={n2} current-episode-cta={n3} published-to-date={n4}")
print(f"guests.html: practitioner-count={n5}")
print(f"about.html: guest-count={n6} episode-count={n7}")
print(f"be-a-guest.html: intro-counts={n8} episode-count={n9}")

# A zero substitution count means the anchor markup/phrase this script keys on
# was reworded — the counters would silently drift stale (GAPS #7). Fail hard
# and write nothing rather than leave the pages half-updated.
zeros = [label for label, n in [
    ('index.html id="episode-count"', n1),
    ('index.html id="guest-count"', n2),
    ('index.html id="reach-count"', n10),
    ('index.html id="download-count"', n11),
    ('index.html current episode CTA', n3),
    ('index.html "N episodes published to date"', n4),
    ('guests.html "N healthcare AI practitioners"', n5),
    ('about.html guest count', n6),
    ('about.html episode count', n7),
    ('be-a-guest.html intro counts', n8),
    ('be-a-guest.html episode count', n9),
    ('be-a-guest.html total reach', n12),
    ('be-a-guest.html IAB downloads', n13),
] if n == 0]
if zeros:
    raise SystemExit("ERROR: anchor pattern(s) not found - markup was reworded? "
                     "Nothing written.\n  - " + "\n  - ".join(zeros))

idx_path.write_text(idx, encoding="utf-8")
(ROOT / "guests.html").write_text(gh, encoding="utf-8")
about_path.write_text(about, encoding="utf-8")
guest_page_path.write_text(guest_page, encoding="utf-8")

# Also refresh the homepage "Featured Guests" block (newest 3 guests).
import runpy  # noqa: E402
runpy.run_path(str(ROOT / "_update_featured_guests.py"), run_name="__main__")

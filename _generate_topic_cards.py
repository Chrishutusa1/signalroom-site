"""
_generate_topic_cards.py
Regenerates topic-page episode card sections from authoritative episode HTML data.

Authoritative source for ep_num, guest, yt_id: /episodes/*.html (JSON-LD + iframe embed)
Authoritative source for card_title, card_desc: this file (editorial curation)

Usage:
  python _generate_topic_cards.py           # dry-run: verify + print diff summary
  python _generate_topic_cards.py --apply   # write changes to topic HTML files

To add a new episode to a topic: add a dict entry to TOPICS below and re-run --apply.
To update guest name or YT ID: edit /episodes/{slug}.html and re-run --apply.
"""

from pathlib import Path
import re, sys

# Guest names carry non-cp1252 characters (e.g. "Atlı") — keep prints from
# crashing on a default Windows console.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REPO      = Path(__file__).resolve().parent
EP_DIR    = REPO / "episodes"
TOPIC_DIR = REPO / "topics"

# ── Authoritative episode index ───────────────────────────────────────────────
# Built from episode HTML files at runtime. Fields sourced:
#   ep_num  → JSON-LD "episodeNumber"
#   guest   → JSON-LD actor "@type"=Person "name"
#   yt_id   → first youtube.com/embed/{id} iframe src

def build_ep_index():
    index = {}
    skipped = []
    for f in sorted(EP_DIR.glob("*.html")):
        text = f.read_text(encoding="utf-8")
        ep_m    = re.search(r'"episodeNumber":\s*(\d+)', text)
        guest_m = re.search(r'"@type":\s*"Person"[^}]*?"name":\s*"([^"]+)"', text, re.DOTALL)
        yt_m    = re.search(r'youtube\.com/embed/([A-Za-z0-9_\-]+)', text)
        if not (ep_m and guest_m and yt_m):
            print(f"WARNING: incomplete JSON-LD/embed in {f.name} — skipping")
            skipped.append(f.name)
            continue
        index[f.stem] = {
            "ep":    int(ep_m.group(1)),
            "guest": guest_m.group(1),
            "yt_id": yt_m.group(1),
        }
    return index, skipped


# ── Per-topic card configs ────────────────────────────────────────────────────
# slug         = episode slug → looked up in ep_index for ep_num, guest, yt_id
# card_title   = short editorial title shown on card (not the full episode title)
# card_desc    = one-sentence editorial description on card
# ep_label     = optional footer label, e.g. "Season 2, Episode 1" (Season 2 onward;
#                JSON-LD episodeNumber stays the series-wide sequence)
# guest_display = override the guest display name (use only when episode JSON-LD
#                 and the intended display name genuinely differ; fix the episode
#                 file when possible instead of using this override)

TOPICS = {

    "healthcare-ai-strategy": [
        dict(slug="healthcare-ai-strategy-blaine-mathieu",
             thumbnail_url="https://i.ytimg.com/vi/t7Z99PQJkz4/maxresdefault.jpg",
             card_title="Healthcare AI Strategy: What If the Pilot Works but Nothing Changes?",
             card_desc="Blaine Mathieu of The River Group on outcomes over AI strategy, pilots that leave the work unchanged, retrofit or reimagine, and governance built in.",
             ep_label="Season 2, Episode 14"),
        dict(slug="psychology-of-ai-adoption-gleb-tsipursky",
             thumbnail_url="https://i.ytimg.com/vi/P4kQIOMUdd4/maxresdefault.jpg",
             card_title="AI in Healthcare: Why Do Clinicians Resist It?",
             card_desc="Dr. Gleb Tsipursky on the psychology of AI adoption: anxiety, identity threat and shame, forced use, AI agents and why the doctor gets the final decision.",
             guest_display="Dr. Gleb Tsipursky",
             ep_label="Season 2, Episode 13"),
        dict(slug="cell-gene-therapy-access",
             thumbnail_url="https://i.ytimg.com/vi/cnZXXQ-jPY4/maxresdefault.jpg",
             card_title="Cell and Gene Therapy: Why a Cure Isn&#x27;t Enough",
             card_desc="Andy Moye of Glidepath Health on why cell and gene therapies reach so few patients: scheduling, travel, reimbursement and fragmented data.",
             ep_label="Season 2, Episode 3"),
        dict(slug="clinical-denial-management-ai",
             thumbnail_url="https://i.ytimg.com/vi/MywupNDNH8M/maxresdefault.jpg",
             card_title="Denial Management: Hidden Leaks Your Hospital Can&#x27;t See",
             card_desc="Gretchen Heinen of Authsnap on clinical denial management: why AI misses denials it cannot find, nurse review on every case, and what rural hospitals need.",
             ep_label="Season 2, Episode 2"),
        dict(slug="ai-native-hospital",
             thumbnail_url="https://i.ytimg.com/vi/GV-6j1QykkQ/maxresdefault.jpg",
             card_title="AI in Hospitals: Building the AI-Native Hospital",
             card_desc="David Niewolny of NVIDIA on AI in hospitals: what makes a hospital AI-native, digital twins in healthcare, surgical robotics and keeping humans in the loop.",
             ep_label="Season 2, Episode 1"),
        dict(slug="agentic-ai-healthcare-back-office",
             card_title="Agentic AI in the Healthcare Back Office",
             card_desc="Michael Johns of Lydonia Technologies on agentic AI in revenue cycle and claims, what never goes to an agent, least privileged access, and keeping score."),
        dict(slug="medical-practice-financial-visibility",
             card_title="Your Practice Needs a Clearer View of Its Money",
             card_desc="Tomer and Erez Lankri of Lucid Financials on getting medical practices a current view of their money, AI answers grounded in source records, and keeping a named professional accountable.",
             guest_display="Tomer &amp; Erez Lankri"),
        dict(slug="ai-leadership-polymathy",
             card_title="AI Leadership, Polymathy &amp; Collective Intelligence",
             card_desc="Dr. Angela C. Meyers on polymathy, collective intelligence, and why specialists must become big-picture thinkers who connect the dots.",
             guest_display="Dr. Angela C. Meyers"),
        dict(slug="local-seo-ai-search-clinics",
             card_title="How Patients Find Clinics in AI Search",
             card_desc="Darcy Sullivan on how clinics get found in AI search: trust signals, reviews that name services, and where ChatGPT shapes patient choices.",
             guest_display="Darcy Sullivan"),
        dict(slug="ai-agents-know-when-to-stop",
             card_title="Why AI Agents Need to Know When to Stop",
             card_desc="Kaled Alhanafi, CEO of Basata, on why healthcare AI agents must know when to stop, earning autonomy task by task, and change management."),
        dict(slug="scaling-healthcare-ai-beyond-the-pilot",
             card_title="Scaling Healthcare AI Beyond the Pilot",
             card_desc="Dr. Sarah Matt on pilotitis, why healthcare AI stalls after the pilot, and what it takes to scale with clinical voices in the room."),
        dict(slug="can-we-trust-ai-with-our-health",
             card_title="Can We Actually Trust AI With Our Health?",
             card_desc="How leaders choose the right work to automate and make responsibility, judgment, and trust part of the system."),
        dict(slug="data-readiness-ai-adoption",
             card_title="Data Readiness for AI Adoption",
             card_desc="Why most healthcare organizations aren't AI-ready, and what leaders must fix before scaling AI."),
        dict(slug="healthcare-ai-not-one-size-fits-all",
             card_title="Healthcare AI is Not One-Size-Fits-All",
             card_desc="Why healthcare organizations need customized AI strategies aligned with their unique operational realities."),
        dict(slug="ai-hype-to-real-value",
             card_title="From AI Hype to Real Value",
             card_desc="Moving past headlines and proof-of-concepts to define what matters: actual organizational benefit."),
        dict(slug="rethinking-healthcare-data-strategy",
             card_title="From AI Strategy to Execution",
             card_desc="Trust, leadership, and operational reality determine whether strategic ambitions become organizational reality."),
        dict(slug="enterprise-ai-journey-data-foundations",
             card_title="The Enterprise AI Journey",
             card_desc="Building enterprise AI capabilities from data foundations through generative and agentic AI applications."),
    ],

    "clinical-ai-patient-care": [
        dict(slug="telemedicine-ai-healthcare",
             thumbnail_url="https://i.ytimg.com/vi/_VLg9F5ZJY4/maxresdefault.jpg",
             card_title="Telemedicine and AI in Healthcare: Faster Care at What Cost?",
             card_desc="Dr. Laura Purdy of Exilara on prescription-first workflows, follow-through after tests, care without judgment and AI that supports clinicians.",
             ep_label="Season 2, Episode 8"),
        dict(slug="ai-emergency-medicine",
             thumbnail_url="https://i.ytimg.com/vi/U7FqhfE6XR0/maxresdefault.jpg",
             card_title="AI in Emergency Medicine: Does AI Make a Better Doctor?",
             card_desc="Emergency physician Harvey Castro, MD, on generative AI in healthcare: clearer patient instructions, clinician review, and trust before adopting AI tools.",
             ep_label="Season 2, Episode 5"),
        dict(slug="clinical-ai-hospital-knowledge",
             thumbnail_url="https://signalroompodcast.com/assets/episodes/declan-kelly-episode-20261030.jpg",
             card_title="Clinical AI Needs the Hospital's Own Knowledge",
             card_desc="Dr. Declan Kelly of Eolas Medical on why clinical AI needs a hospital's own governed knowledge, context, and transparency to be safe at the point of care.",
             guest_display="Dr. Declan Kelly"),
        dict(slug="ai-clinical-trial-screening",
             card_title="AI Clinical Trial Screening",
             card_desc="Dr. AJ Blood on holding AI to medicine's evidence bar: RECTIFIER finds eligible patients, human-in-the-loop, with NEJM and JAMA results.",
             guest_display="Dr. AJ Blood"),
        dict(slug="catching-liver-cancer-earlier",
             card_title="Catching Liver Cancer Earlier",
             card_desc="Dr. Bharat Tewarie on why ultrasound surveillance fails and how the blood-based HelioLiver test and CLiMB study catch liver cancer earlier.",
             guest_display="Dr. Bharat Tewarie"),
        dict(slug="outpatient-care-is-broken",
             card_title="Outpatient Care Is Broken",
             card_desc="Where AI receptionists improve access, when they must escalate, and how practices prepare before launch."),
        dict(slug="dont-upload-medical-records-to-chatgpt",
             card_title="Don't Upload Your Medical Record to ChatGPT",
             card_desc="Why your full medical record should never go into a general AI chatbot, who's accountable when AI enters the exam room, and how to be a prepared patient.",
             guest_display="Dr. Terry Adirim"),
        dict(slug="patient-physician-journey-part-1",
             card_title="How AI Redefines the Patient-Physician Journey Part 1",
             card_desc="Exploring how AI reshapes the relationship between physicians, patients, and clinical decision-making."),
        dict(slug="patient-physician-journey-part-2",
             card_title="How AI Redefines the Patient-Physician Journey Part 2",
             card_desc="Continuing the conversation on physician-patient dynamics in an AI-augmented clinical environment."),
        dict(slug="ai-cant-replace-language-access",
             card_title="AI Can't Replace Language Access",
             card_desc="Why effective communication with limited English proficient patients requires humans, not algorithms."),
        dict(slug="healthcare-ai-complete-medical-records",
             card_title="Healthcare AI Fails Without Complete Medical Records",
             card_desc="The data completeness problem and its ripple effects on AI reliability and clinical trust."),
        dict(slug="balancing-human-judgment-clinical-trust",
             card_title="Balancing Human Judgment and Clinical Trust",
             card_desc="How to preserve physician autonomy and clinical judgment while leveraging AI recommendations."),
        dict(slug="ai-in-the-er-clinical-judgment",
             card_title="The Scary Truth About AI in the ER",
             card_desc="Emergency medicine demands rapid decisions with incomplete information. How AI fits into that reality."),
        dict(slug="caregivers-connective-tissue-healthcare",
             card_title="Caregivers as the Connective Tissue of Healthcare",
             card_desc="The human glue that holds clinical teams together and why caregiving cannot be automated away."),
    ],

    "healthcare-data-security": [
        dict(slug="data-governance-for-ai-paula-reece",
             thumbnail_url="https://i.ytimg.com/vi/KdhfGqqqoKk/maxresdefault.jpg",
             card_title="Data Governance for AI: Why Garbage In Becomes Garbage at Scale",
             card_desc="Paula Reece of DataOps by Paula, formerly at Takeda, explains why data governance and master data decide whether AI projects hold up.",
             ep_label="Season 2, Episode 12"),
        dict(slug="health-data-interoperability-patient-records",
             thumbnail_url="https://i.ytimg.com/vi/L2FOqRIDte0/maxresdefault.jpg",
             card_title="Health Data Interoperability: The Patient Is Not the Integration Layer",
             card_desc="Jay Sunchu and Tristen Brady of Connect4Patients on health data interoperability, patient health records, and AI that assists while people approve.",
             ep_label="Season 2, Episode 6"),
        dict(slug="health-data-bias-trustworthy-ai",
             card_title="Health Data Bias and Trustworthy AI",
             card_desc="Lisa Marceau on who clinical data leaves out, why data quality and governance come first, and why AI is infrastructure, not innovation."),
        dict(slug="proving-hospital-ai-is-secure",
             card_title="Proving Hospital AI Is Secure",
             card_desc="Vasanth Mudavatu on proving hospital AI is secure: data poisoning, prompt injection, attestation, governance that survives an audit, and vetting vendors."),
        dict(slug="healthcare-cybersecurity-human-behavior",
             card_title="Healthcare Cybersecurity Is a Human Behavior Problem",
             card_desc="Why punishment-based training fails and how AI makes social engineering more convincing and dangerous."),
        dict(slug="ai-agents-patient-data-leak",
             card_title="When AI Agents Leak Patient Data",
             card_desc="How patient data reached a public AI prompt, why agents drift, and the governance layer needed to score, audit, and control them."),
        dict(slug="data-quality-ai-strategy",
             card_title="Data Quality and AI Strategy",
             card_desc="Why data quality forms the foundation of viable AI strategy and what it takes to improve it at scale."),
        dict(slug="authentic-intelligence-explainability",
             card_title="Authentic Intelligence: Explainability and Bias",
             card_desc="How to build AI systems that clinicians can understand and identify when bias is present."),
        dict(slug="ai-security-risks-cybersecurity",
             card_title="AI Security Risks",
             card_desc="Novel security threats introduced by AI systems and how healthcare organizations should prepare."),
        dict(slug="hidden-infrastructure-of-trust",
             card_title="The Hidden Infrastructure of Trust",
             card_desc="The unglamorous data and security infrastructure that makes trustworthy healthcare AI possible."),
        dict(slug="cybersecurity-ethical-leadership-ai",
             card_title="No Alerts, Still Breached",
             card_desc="Healthcare cybersecurity realities and why traditional monitoring may miss AI-specific threats."),
        dict(slug="ai-verification-drug-discovery-ep17",
             card_title="Why AI Verification is the Real Bottleneck",
             card_desc="How verification and validation slowdown healthcare AI deployment and why those constraints matter."),
    ],

    "ai-ethics-governance": [
        dict(slug="shadow-ai-in-healthcare",
             thumbnail_url="https://i.ytimg.com/vi/RLjGMJWZ1bs/maxresdefault.jpg",
             card_title="Shadow AI in Healthcare: What Drives AI Underground?",
             card_desc="Boris Berenberg of z0.ai on why staff use AI outside approved tools, human approval gates, AI disclosure and ranking use cases by risk.",
             ep_label="Season 2, Episode 7"),
        dict(slug="ai-governance-in-practice",
             thumbnail_url="https://i.ytimg.com/vi/llblE46JRww/maxresdefault.jpg",
             card_title="AI Governance in Practice: Who Is Governing Your AI?",
             card_desc="Dr. Latha Karthigaa on AI inventories, decision rights, employee policies and human review.",
             ep_label="Season 2, Episode 4"),
        dict(slug="shadow-ai-governance-healthcare",
             card_title="Shadow AI and Who Owns the Risk",
             card_desc="Aaron Bach, co-founder and CTO of Liminal, on shadow AI, governing with the controls you already have, why no single platform covers AI, and who owns the risk."),
        dict(slug="ai-governance-human-problem",
             card_title="Why AI Governance Is a Human Problem",
             card_desc="Arnaud Saint-Paul on governing yourself before you scale AI: coherence, model bias, and what governance looks like in high-stakes healthcare."),
        dict(slug="healthcare-cybersecurity-human-behavior",
             card_title="Human Risk in AI Governance",
             card_desc="Why approved tools, verification habits, and psychological safety belong inside healthcare AI governance."),
        dict(slug="ai-agents-patient-data-leak",
             card_title="When AI Agents Leak Patient Data",
             card_desc="How patient data reached a public AI prompt, why agents drift, and the governance layer needed to score, audit, and control them."),
        dict(slug="human-ai-leadership-equation",
             card_title="Healthcare AI Leadership",
             card_desc="What leadership capabilities AI demands and why technical expertise alone cannot drive responsible AI deployment.",
             guest_display="Dr. Larry Kuhn"),   # episode JSON-LD says "Larry Kuhn"; page title says "Dr. Larry Kuhn"
        dict(slug="human-centered-ai-governance",
             card_title="AI Governance in Healthcare: Just Culture & Trauma-Informed Leadership",
             card_desc="Governance frameworks that preserve human agency, transparency, and the ability to refuse AI recommendations."),
        dict(slug="ai-ethics-ethical-leadership",
             card_title="AI Ethics and Ethical Leadership",
             card_desc="The difference between published principles and operational ethics. How leaders make ethical behavior structural."),
        dict(slug="healthcare-leadership-operational-reality",
             card_title="Healthcare Leadership, Operational Reality, and System Signals",
             card_desc="How governance decisions cascade through healthcare systems and shape organizational culture and outcomes."),
    ],

}


# ── Card HTML template ────────────────────────────────────────────────────────
LISTEN_ARROW = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12h14M12 5l7 7-7 7"/></svg>'
PLAY_ICON    = '<svg viewBox="0 0 24 24"><polygon points="5,3 19,12 5,21"/></svg>'

def make_card(slug, ep, guest, yt_id, card_title, card_desc, thumbnail_url=None, ep_label=None):
    thumbnail_url = thumbnail_url or f"https://img.youtube.com/vi/{yt_id}/hqdefault.jpg"
    return (
        f'        <a href="/episodes/{slug}" class="episode-card">\n'
        f'          <div class="episode-card-thumb">\n'
        f'            <img src="{thumbnail_url}" alt="{guest} episode" loading="lazy">\n'
        f'            <div class="episode-card-play">{PLAY_ICON}</div>\n'
        f'          </div>\n'
        f'          <div class="episode-card-body">\n'
        f'            <div class="episode-card-guest">{guest}</div>\n'
        f'            <div class="episode-card-title">{card_title}</div>\n'
        f'            <div class="episode-card-desc">{card_desc}</div>\n'
        f'          </div>\n'
        f'          <div class="episode-card-footer">\n'
        f'            <span class="episode-card-ep">{ep_label or f"Episode {ep}"}</span>\n'
        f'            <span class="episode-card-link">Listen Now {LISTEN_ARROW}</span>\n'
        f'          </div>\n'
        f'        </a>'
    )


# ── Section replacement ───────────────────────────────────────────────────────
# Anchors: <div class="episodes-grid"> … first \n      </div> after it
GRID_OPEN  = '<div class="episodes-grid">'
GRID_CLOSE = '\n      </div>'

SECTION_RE = re.compile(
    re.escape(GRID_OPEN) + r'(.*?)' + re.escape(GRID_CLOSE),
    re.DOTALL
)


def generate_grid_content(ep_index, cards_config):
    """Return the inner HTML content for <div class="episodes-grid">…</div>."""
    parts = []
    for card in cards_config:
        slug = card["slug"]
        if slug not in ep_index:
            raise ValueError(f"Slug not found in episode index: {slug!r}")
        ep_data = ep_index[slug]
        guest = card.get("guest_display") or ep_data["guest"]
        parts.append(make_card(
            slug       = slug,
            ep         = ep_data["ep"],
            guest      = guest,
            yt_id      = ep_data["yt_id"],
            card_title = card["card_title"],
            card_desc  = card["card_desc"],
            thumbnail_url = card.get("thumbnail_url"),
            ep_label   = card.get("ep_label"),
        ))
    # Join cards with a blank line between each
    return "\n\n".join(parts)


def apply_replacement(html, topic_slug, new_content):
    matches = SECTION_RE.findall(html)
    if len(matches) != 1:
        raise ValueError(
            f"{topic_slug}: expected 1 episodes-grid section, found {len(matches)}"
        )
    replacement = GRID_OPEN + "\n" + new_content + GRID_CLOSE
    return SECTION_RE.sub(replacement, html, count=1)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    do_apply = len(sys.argv) > 1 and sys.argv[1] == "--apply"

    ep_index, skipped = build_ep_index()
    print(f"Episode index: {len(ep_index)} episodes loaded\n")

    errors  = []
    results = {}

    # A skipped episode means broken/reordered JSON-LD (GAPS #7). Tolerable to
    # note in a dry-run; a hard failure when actually writing files.
    if skipped and do_apply:
        errors.append(f"incomplete JSON-LD/embed in: {', '.join(skipped)} - "
                      "fix the episode page(s); refusing to --apply")

    for topic_slug, cards_config in TOPICS.items():
        topic_file = TOPIC_DIR / f"{topic_slug}.html"
        if not topic_file.exists():
            errors.append(f"MISSING file: {topic_file}")
            continue

        html = topic_file.read_text(encoding="utf-8")

        try:
            new_content = generate_grid_content(ep_index, cards_config)
            new_html    = apply_replacement(html, topic_slug, new_content)
        except ValueError as e:
            errors.append(str(e))
            continue

        changed = new_html != html
        results[topic_slug] = (topic_file, new_html, changed)

        status = "CHANGED" if changed else "no-op"
        print(f"  {status:8}  {topic_slug}  ({len(cards_config)} cards)")

        if changed and not do_apply:
            # Show what changed (guest names + slugs only)
            old_guests = re.findall(r'class="episode-card-guest">([^<]+)<', html)
            new_guests = re.findall(r'class="episode-card-guest">([^<]+)<', new_html)
            if old_guests != new_guests:
                print(f"             guests: {old_guests}  →  {new_guests}")

    print()
    if errors:
        print("ERRORS:")
        for e in errors:
            print(f"  {e}")
        sys.exit(1)

    if do_apply:
        written = 0
        for slug, (f, html, changed) in results.items():
            if changed:
                f.write_text(html, encoding="utf-8")
                written += 1
        print(f"Applied to {written} file(s).")
    else:
        print("Dry-run OK — re-run with --apply to write.")


if __name__ == "__main__":
    main()

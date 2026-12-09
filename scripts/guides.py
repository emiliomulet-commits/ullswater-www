"""Data-driven guides (/guides/<slug>/): rebuilt every day from the live calls feed.
Every figure is computed from the European Commission data; the editorial text is fixed and factual,
so the pages can be published automatically without review. EXTRA adds evergreen editorial sections to some guides."""
from datetime import date
from html import escape
import re

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _pre(c, *p):
    i = (c.get("id") or "").upper()
    return any(i.startswith(x) for x in p)


GUIDES = [
    ("horizon-europe-cluster-1-health", "Horizon Europe Cluster 1 (Health) calls",
     "Cluster 1 of Horizon Europe funds research and innovation for health: disease prevention, health care systems, digital health, tools and technologies. This guide also covers the Innovative Health Initiative (IHI) and EU4Health calls.",
     lambda c: _pre(c, "HORIZON-HLTH", "HORIZON-JU-IHI") or c.get("programme") == "EU4H"),
    ("horizon-europe-cluster-2-culture-society", "Horizon Europe Cluster 2 (Culture, Creativity and Inclusive Society) calls",
     "Cluster 2 funds research on democracy and governance, cultural heritage and the creative industries, and social and economic transformations.",
     lambda c: _pre(c, "HORIZON-CL2")),
    ("horizon-europe-cluster-3-civil-security", "Horizon Europe Cluster 3 (Civil Security for Society) calls",
     "Cluster 3 funds disaster-resilient societies, border management, the fight against crime and terrorism, infrastructure protection and cybersecurity, with strong dual-use potential.",
     lambda c: _pre(c, "HORIZON-CL3")),
    ("horizon-europe-cluster-4-digital-industry-space", "Horizon Europe Cluster 4 (Digital, Industry and Space) calls",
     "Cluster 4 funds artificial intelligence, data, chips, quantum, advanced materials, manufacturing and space. This guide also covers the EuroHPC, Chips and Smart Networks joint undertakings.",
     lambda c: _pre(c, "HORIZON-CL4", "HORIZON-JU-EUROHPC", "HORIZON-JU-CHIPS", "HORIZON-JU-SNS")),
    ("horizon-europe-cluster-5-climate-energy-mobility", "Horizon Europe Cluster 5 (Climate, Energy and Mobility) calls",
     "Cluster 5 funds climate science, clean energy, batteries, energy-efficient buildings, and clean, smart transport, together with the related partnerships.",
     lambda c: _pre(c, "HORIZON-CL5", "HORIZON-JU-CLEAN", "HORIZON-JU-CCAM", "HORIZON-JU-ER", "HORIZON-JU-SESAR")),
    ("horizon-europe-cluster-6-food-environment", "Horizon Europe Cluster 6 (Food, Bioeconomy, Natural Resources, Agriculture and Environment) calls",
     "Cluster 6 funds biodiversity, sustainable farming and food systems, oceans and water, the circular and bio-based economy, plus the biodiversity (NATURE) calls and LIFE.",
     lambda c: _pre(c, "HORIZON-CL6", "HORIZON-NATURE", "HORIZON-JU-CBE") or c.get("programme") == "LIFE"),
    ("eu-missions", "EU Missions and New European Bauhaus calls",
     "The EU Missions tackle five goals (climate adaptation, cancer, oceans and waters, climate-neutral cities and soil health) with cross-sector projects; the New European Bauhaus links sustainability, inclusion and design.",
     lambda c: _pre(c, "HORIZON-MISS", "HORIZON-NEB")),
    ("european-innovation-council-eic", "European Innovation Council (EIC) calls",
     "The EIC supports breakthrough technologies from early research (Pathfinder) to scale-up (Accelerator, STEP). Accelerator funding combines grants and equity for start-ups and SMEs.",
     lambda c: "EIC" in (c.get("id") or "").upper()),
    ("msca-erc-research-infrastructures", "MSCA, ERC, research infrastructures and Widening calls",
     "Excellent science and widening participation: Marie Skłodowska-Curie Actions, European Research Council grants, research infrastructures, Widening, EIT and European innovation ecosystems.",
     lambda c: _pre(c, "HORIZON-MSCA", "ERC", "HORIZON-ERC", "HORIZON-INFRA", "HORIZON-WIDERA", "HORIZON-EIT", "HORIZON-EIE")),
    ("digital-europe-programme", "Digital Europe Programme calls",
     "Digital Europe funds the deployment of digital capacity: AI, cybersecurity, high-performance computing, data spaces, advanced digital skills and European Digital Innovation Hubs.",
     lambda c: c.get("programme") == "DIGITAL"),
    ("european-defence-fund", "European Defence Fund (EDF) and EDIP calls",
     "The European Defence Fund co-finances collaborative defence research and capability development; EDIP and related instruments reinforce Europe's defence industrial base.",
     lambda c: c.get("programme") == "EDF"),
    ("cascade-funding-open-calls", "Cascade funding (financial support to third parties) open calls",
     "Cascade funding calls are run by EU-funded projects that re-grant part of their budget to SMEs, start-ups and other organisations, usually with lighter applications and faster decisions.",
     lambda c: c.get("kind") == "cascade"),
]


# Short names for the <title> tag: the full guide name plus the years is longer than 65 characters for most guides,
# and build.trim_meta() would then cut it with an ellipsis in the middle of a phrase (Search Console audit, Dec 2026).
SHORT = {
    "horizon-europe-cluster-1-health": "Horizon Europe Cluster 1 Health",
    "horizon-europe-cluster-2-culture-society": "Horizon Europe Cluster 2 Culture and Society",
    "horizon-europe-cluster-3-civil-security": "Horizon Europe Cluster 3 Civil Security",
    "horizon-europe-cluster-4-digital-industry-space": "Horizon Europe Cluster 4 Digital, Industry, Space",
    "horizon-europe-cluster-5-climate-energy-mobility": "Horizon Europe Cluster 5 Climate, Energy, Mobility",
    "horizon-europe-cluster-6-food-environment": "Horizon Europe Cluster 6 Food and Environment",
    "eu-missions": "EU Missions and New European Bauhaus",
    "european-innovation-council-eic": "EIC Accelerator, Pathfinder and Transition",
    "msca-erc-research-infrastructures": "MSCA, ERC, Infrastructures and Widening",
    "digital-europe-programme": "Digital Europe Programme",
    "european-defence-fund": "European Defence Fund (EDF)",
    "cascade-funding-open-calls": "Cascade funding for SMEs and start-ups",
}


def seo_title(slug, title, years):
    """Longest variant that fits in 65 characters, so the title is never cut."""
    short = SHORT.get(slug, title)
    for t in (f"{short} {years}: calls and deadlines | Ullswater Investments", f"{short} {years}: calls and deadlines",
              f"{short} {years}: calls", f"{short} calls {years}", f"{short} {years}"):
        if len(t) <= 65:
            return t
    return f"{short} {years}"


# Evergreen editorial sections for the guides with the most search impressions. No dates or budgets here:
# those come from the live table above, so the text never goes out of date. Added Dec 2026 (SEO plan, step 2).
EXTRA = {
    "horizon-europe-cluster-1-health": {
        "sections": [
            ("What Cluster 1 Health funds",
             "<p>Cluster 1 is the health part of Horizon Europe, the EU research and innovation programme for 2021–2027. "
             "It funds collaborative projects that improve health and health care in Europe, from research to solutions that reach patients. "
             "The 2026–2027 work programme is organised in six destinations:</p>"
             '<div style="overflow-x:auto"><table class="gt"><thead><tr><th>Destination</th><th>What it covers</th></tr></thead><tbody>'
             "<tr><td>1. Staying healthy in a rapidly changing society</td><td>Prevention, healthy ageing, mental health and health promotion</td></tr>"
             "<tr><td>2. Living and working in a health-promoting environment</td><td>Environmental and occupational health, pollution, climate and health</td></tr>"
             "<tr><td>3. Tackling diseases and reducing disease burden</td><td>Infectious and non-communicable diseases, rare diseases and cancer. Usually the largest destination by budget</td></tr>"
             "<tr><td>4. Equal access to innovative, sustainable and high-quality health care</td><td>Health systems, care models, the health workforce and health economics</td></tr>"
             "<tr><td>5. New tools, technologies and digital solutions for a healthy society</td><td>Medical devices, artificial intelligence, health data, diagnostics and regulatory science</td></tr>"
             "<tr><td>6. An innovative, sustainable and competitive EU health industry</td><td>Industrial competitiveness, manufacturing and supply chains</td></tr>"
             "</tbody></table></div>"
             "<p>This guide also lists the calls of the Innovative Health Initiative (IHI), a public-private partnership with industry, "
             "and of the EU4Health programme (topics coded EU4H), which have their own rules.</p>"),
            ("Who can apply",
             "<ul><li><b>A consortium is required.</b> Most topics need at least three independent organisations, each in a different country: "
             "one in an EU Member State and two more in other Member States or Associated Countries. Some topics add conditions, so read the topic text.</li>"
             "<li><b>Who takes part:</b> universities, research centres, hospitals, companies of any size, patient organisations and public authorities. "
             "SMEs often bring the technology and the plan to use the results, which strengthens the proposal.</li>"
             "<li><b>Funding rate:</b> up to 100% of eligible costs in Research and Innovation Actions (RIA) and Coordination and Support Actions (CSA). "
             "In Innovation Actions (IA), companies receive up to 70% and non-profit organisations up to 100%.</li>"
             "<li><b>Lump sums:</b> some topics pay a fixed amount per completed work package instead of reimbursing actual costs. "
             "The budget must still be realistic, but reporting is simpler.</li></ul>"),
            ("How two-stage calls work",
             "<p>Topics marked <i>two-stage</i> are evaluated in two rounds:</p><ol>"
             "<li><b>Stage 1:</b> a short proposal of about 10 pages, evaluated only on Excellence and Impact, without naming the partners.</li>"
             "<li><b>Result:</b> only the best proposals are invited to stage 2, usually two to three times as many as can be funded.</li>"
             "<li><b>Stage 2:</b> the full proposal, with work plan, budget and consortium, evaluated on Excellence, Impact and Implementation. "
             "It must stay consistent with stage 1: you can refine it, but not change the objectives.</li></ol>"),
            ("How proposals are evaluated",
             "<p>Independent experts score each proposal from 0 to 5 on three criteria:</p><ul>"
             "<li><b>Excellence:</b> clear objectives, a sound methodology and ambition beyond the state of the art.</li>"
             "<li><b>Impact:</b> a credible path to the expected outcomes written in the topic, and measures to use and communicate the results.</li>"
             "<li><b>Quality and efficiency of the implementation:</b> the work plan, the resources and the right partner for each task.</li></ul>"
             "<p>The minimum is usually 3 per criterion and 10 out of 15 overall, but only proposals well above it are funded.</p>"),
            ("Common mistakes that cost points",
             "<ul><li>Answering a general health problem instead of the expected outcomes of the topic.</li>"
             "<li>A consortium built from contacts, not from the roles the work plan needs, such as clinical sites, SMEs and patient groups.</li>"
             "<li>A weak impact pathway: no clear users, no regulatory route and no plan for after the project.</li>"
             "<li>Leaving out the sex and gender dimension, ethics or data management, which every health proposal must address.</li>"
             "<li>Starting too late. A competitive Cluster 1 proposal needs three to four months of work.</li></ul>"),
            ("How to prepare a Cluster 1 proposal",
             "<ol><li><b>Choose the topic</b> and check your idea against its expected outcomes and scope.</li>"
             "<li><b>Build the consortium</b> and agree on the coordinator.</li>"
             "<li><b>Write the proposal</b> (for two-stage topics, the short stage-1 version first).</li>"
             "<li><b>Get an independent review</b> against the evaluation criteria.</li>"
             "<li><b>Submit at least 48 hours before the deadline</b> on the EU Funding &amp; Tenders Portal.</li></ol>"),
            ("Support in Spain",
             "<p>Applicants from Spain can get free advice from the National Contact Points for Health at CDTI and the Instituto de Salud Carlos III (ISCIII). "
             "Ullswater Investments, EU funding advisors in Madrid and Brussels, helps companies and research groups choose the topic, "
             'build the consortium and write and review the proposal. <a href="/eu-fund-matching/">See how we help</a>.</p>'),
        ],
        "faq": [
            ("What is Horizon Europe Cluster 1?",
             "It is the health part of Horizon Europe, the EU research and innovation programme for 2021–2027. It funds collaborative projects in prevention, diseases, health care, digital health and the health industry."),
            ("Can a single company apply to Cluster 1?",
             "Usually not. Most Cluster 1 topics require a consortium of at least three independent organisations from three different countries, one of them in an EU Member State."),
            ("Can SMEs take part in Cluster 1?",
             "Yes. SMEs often bring the technology and the plan to use the results, which strengthens the Impact score of the proposal."),
            ("What is a two-stage call?",
             "You first submit a short proposal of about 10 pages. Only the proposals that pass are invited to submit a full proposal in the second stage."),
        ],
    },
    "horizon-europe-cluster-4-digital-industry-space": {
        "sections": [
            ("What Cluster 4 Digital, Industry and Space funds",
             "<p>Cluster 4 is the part of Horizon Europe that funds research and innovation in digital technologies, industry and space, "
             "with the aim of making Europe more competitive and less dependent on others in key technologies. "
             "The 2026–2027 work programme groups its topics in these destinations:</p>"
             '<div style="overflow-x:auto"><table class="gt"><thead><tr><th>Destination</th><th>What it covers</th></tr></thead><tbody>'
             "<tr><td>Leadership in materials and production for Europe</td><td>Advanced materials, manufacturing, the circular economy and raw materials</td></tr>"
             "<tr><td>Data services and trustworthy artificial intelligence</td><td>Data infrastructure and data access, trustworthy AI, its deployment and the computing behind it</td></tr>"
             "<tr><td>Strategic autonomy in digital and emerging enabling technologies</td><td>Quantum, photonics, semiconductors and other emerging technologies</td></tr>"
             "<tr><td>Space-based infrastructure, services, applications and data</td><td>Access to space, Earth observation, satellite communications and space-grade components</td></tr>"
             "<tr><td>Digital and industrial technologies for human-centric innovation</td><td>Virtual worlds, Web 4.0, robotics and other technologies centred on people</td></tr>"
             "</tbody></table></div>"
             "<p>This guide also lists the calls of the EuroHPC, Chips and Smart Networks and Services (SNS) joint undertakings, which have their own rules and funding rates.</p>"),
            ("Who can apply",
             "<ul><li><b>A consortium is required.</b> Most topics need at least three independent organisations, each in a different country: "
             "one in an EU Member State and two more in other Member States or Associated Countries. Some topics add conditions, so read the topic text.</li>"
             "<li><b>Who takes part:</b> companies of any size, research centres, universities, technology providers, end users and public authorities. "
             "Companies, and SMEs in particular, are expected to lead the use of the results: many topics ask for industrial partners and pilots.</li>"
             "<li><b>Funding rate:</b> up to 100% of eligible costs in Research and Innovation Actions (RIA) and Coordination and Support Actions (CSA). "
             "In Innovation Actions (IA), companies receive up to 70% and non-profit organisations up to 100%.</li>"
             "<li><b>Technology readiness:</b> each topic states the Technology Readiness Level (TRL) the project should reach. RIAs usually start lower and IAs "
             "end closer to the market, with pilots and demonstrators.</li></ul>"),
            ("How proposals are evaluated",
             "<p>Independent experts score each proposal from 0 to 5 on three criteria:</p><ul>"
             "<li><b>Excellence:</b> clear objectives, a sound methodology and ambition beyond the state of the art.</li>"
             "<li><b>Impact:</b> a credible path to the expected outcomes written in the topic, and measures to use and communicate the results.</li>"
             "<li><b>Quality and efficiency of the implementation:</b> the work plan, the resources and the right partner for each task.</li></ul>"
             "<p>The minimum is usually 3 per criterion and 10 out of 15 overall, but only proposals well above it are funded.</p>"),
            ("Common mistakes that cost points",
             "<ul><li>Proposing the technology you have instead of answering the expected outcomes of the topic.</li>"
             "<li>No industrial end users or pilot sites, when the topic asks for deployment or demonstration.</li>"
             "<li>Ignoring the TRL the topic expects at the start and at the end of the project.</li>"
             "<li>A vague plan for exploitation, standards and open source, which evaluators look for in digital topics.</li>"
             "<li>Leaving out data management, ethics and, for AI, trustworthiness, which most Cluster 4 proposals must address.</li></ul>"),
            ("How to prepare a Cluster 4 proposal",
             "<ol><li><b>Choose the topic</b> and check your idea against its expected outcomes, scope and TRL.</li>"
             "<li><b>Build the consortium</b> with research, industrial partners and end users.</li>"
             "<li><b>Write the proposal</b> with a clear path from results to market or deployment.</li>"
             "<li><b>Get an independent review</b> against the evaluation criteria.</li>"
             "<li><b>Submit at least 48 hours before the deadline</b> on the EU Funding &amp; Tenders Portal.</li></ol>"),
            ("Support in Spain",
             "<p>Applicants from Spain can get free advice from the Horizon Europe National Contact Points coordinated by CDTI. "
             "Ullswater Investments, EU funding advisors in Madrid and Brussels, helps companies and research groups choose the topic, "
             'build the consortium and write and review the proposal. <a href="/horizon-europe-consultant/">See our Horizon Europe consultancy</a>.</p>'),
        ],
        "faq": [
            ("What is Horizon Europe Cluster 4?",
             "It is the part of Horizon Europe that funds research and innovation in digital technologies, industry and space: AI and data, semiconductors, quantum, advanced materials, manufacturing and space."),
            ("Can a single company apply to Cluster 4?",
             "Usually not. Most topics require a consortium of at least three independent organisations from three different countries, one of them in an EU Member State."),
            ("What is the difference between an RIA and an IA?",
             "A Research and Innovation Action (RIA) develops new knowledge or technology and is funded up to 100%. An Innovation Action (IA) is closer to the market, with pilots and demonstrators, and funds companies up to 70%."),
            ("Are the joint undertakings part of Cluster 4?",
             "They are separate partnerships with their own calls and rules, but their topics are close to Cluster 4, so this guide lists the EuroHPC, Chips and SNS calls too."),
        ],
    },
    "horizon-europe-cluster-5-climate-energy-mobility": {
        "sections": [
            ("What Cluster 5 Climate, Energy and Mobility funds",
             "<p>Cluster 5 is the part of Horizon Europe that funds research and innovation for climate neutrality: climate science, clean energy "
             "and clean, smart transport. The 2026–2027 work programme is organised in six destinations:</p>"
             '<div style="overflow-x:auto"><table class="gt"><thead><tr><th>Destination</th><th>What it covers</th></tr></thead><tbody>'
             "<tr><td>1. Climate sciences and responses for the transformation towards climate neutrality</td><td>Climate change, its impacts and risks, and tools for mitigation and adaptation decisions</td></tr>"
             "<tr><td>2. Cross-sectoral solutions for the climate transition</td><td>Solutions that cut across energy and transport, such as batteries and clean hydrogen uses</td></tr>"
             "<tr><td>3. Sustainable, secure and competitive energy supply</td><td>Renewable energy, smart energy systems, grids and storage</td></tr>"
             "<tr><td>4. Efficient, sustainable and inclusive energy use</td><td>Energy efficiency in buildings and industry</td></tr>"
             "<tr><td>5. Clean and competitive solutions for all transport modes</td><td>Zero-emission road, waterborne and air transport</td></tr>"
             "<tr><td>6. Safe, resilient transport and smart mobility services for passengers and goods</td><td>Multimodal, connected and automated mobility, logistics and transport safety</td></tr>"
             "</tbody></table></div>"
             "<p>This guide also lists the calls of the related partnerships (Clean Hydrogen, Clean Aviation, Europe's Rail, SESAR and connected and automated mobility), which have their own rules.</p>"),
            ("Who can apply",
             "<ul><li><b>A consortium is required.</b> Most topics need at least three independent organisations, each in a different country: "
             "one in an EU Member State and two more in other Member States or Associated Countries. Some topics add conditions, so read the topic text.</li>"
             "<li><b>Who takes part:</b> companies of any size, research centres, universities, technology providers, end users and public authorities. "
             "Energy companies, manufacturers, transport operators, cities and regions often take part as industrial partners, pilot sites or end users.</li>"
             "<li><b>Funding rate:</b> up to 100% of eligible costs in Research and Innovation Actions (RIA) and Coordination and Support Actions (CSA). "
             "In Innovation Actions (IA), companies receive up to 70% and non-profit organisations up to 100%.</li>"
             "<li><b>Technology readiness:</b> each topic states the Technology Readiness Level (TRL) the project should reach. RIAs usually start lower and IAs "
             "end closer to the market, with pilots and demonstrators.</li></ul>"),
            ("How proposals are evaluated",
             "<p>Independent experts score each proposal from 0 to 5 on three criteria:</p><ul>"
             "<li><b>Excellence:</b> clear objectives, a sound methodology and ambition beyond the state of the art.</li>"
             "<li><b>Impact:</b> a credible path to the expected outcomes written in the topic, and measures to use and communicate the results.</li>"
             "<li><b>Quality and efficiency of the implementation:</b> the work plan, the resources and the right partner for each task.</li></ul>"
             "<p>The minimum is usually 3 per criterion and 10 out of 15 overall, but only proposals well above it are funded.</p>"),
            ("Common mistakes that cost points",
             "<ul><li>Describing a technology without showing how it cuts emissions or energy use, with numbers the evaluators can check.</li>"
             "<li>Demonstration topics without real demonstration sites, operators or cities committed in the consortium.</li>"
             "<li>Forgetting the social side: affordability, acceptance and the people affected by the transition.</li>"
             "<li>No plan for replication or market uptake after the project.</li>"
             "<li>Starting too late. A competitive Cluster 5 proposal needs three to four months of work.</li></ul>"),
            ("How to prepare a Cluster 5 proposal",
             "<ol><li><b>Choose the topic</b> and check your idea against its expected outcomes, scope and TRL.</li>"
             "<li><b>Build the consortium</b> with technology partners, demonstration sites and end users.</li>"
             "<li><b>Write the proposal</b> with measurable climate and energy impact.</li>"
             "<li><b>Get an independent review</b> against the evaluation criteria.</li>"
             "<li><b>Submit at least 48 hours before the deadline</b> on the EU Funding &amp; Tenders Portal.</li></ol>"),
            ("Support in Spain",
             "<p>Applicants from Spain can get free advice from the Horizon Europe National Contact Points coordinated by CDTI. "
             "Ullswater Investments, EU funding advisors in Madrid and Brussels, helps companies and research groups choose the topic, "
             'build the consortium and write and review the proposal. <a href="/horizon-europe-consultant/">See our Horizon Europe consultancy</a>.</p>'),
        ],
        "faq": [
            ("What is Horizon Europe Cluster 5?",
             "It is the part of Horizon Europe that funds research and innovation for climate neutrality: climate science, renewable energy, energy efficiency, batteries and clean, smart transport."),
            ("Can a single company apply to Cluster 5?",
             "Usually not. Most topics require a consortium of at least three independent organisations from three different countries, one of them in an EU Member State."),
            ("Can cities and regions take part?",
             "Yes. Public authorities often join as demonstration sites or end users, especially in energy and mobility topics."),
            ("Are the transport and hydrogen partnerships part of Cluster 5?",
             "They are separate partnerships with their own calls and rules, but their topics are close to Cluster 5, so this guide lists their calls too."),
        ],
    },
}


def _fmt(iso):
    d = date.fromisoformat(iso[:10])
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def _money(v):
    if not v:
        return "—"
    return f"€{v / 1e6:.1f} million".replace(".0 million", " million") if v >= 1e6 else f"€{round(v / 1000):,}k"


def _slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def build(calls, calls_base, today=None):
    """Return {path: (title, description, body_html, jsonld)} plus the index entry."""
    today = today or date.today()
    out = {}
    tiles = []
    for slug, title, intro, pred in GUIDES:
        cs = [c for c in calls if pred(c) and (not c.get("deadline") or c["deadline"] >= today.isoformat())]
        op = [c for c in cs if c["status"] == "open"]
        fc = [c for c in cs if c["status"] != "open"]
        upcoming = sorted([c for c in cs if c.get("deadline")], key=lambda c: c["deadline"])
        budget = sum(c.get("budget") or 0 for c in cs)
        nxt = upcoming[0] if upcoming else None
        h1 = f"{title} {today.year}–{today.year + 1}: deadlines and budgets"
        rows = "".join(
            f'<tr><td><a href="{calls_base}/call/{_slug(c["id"])}/">{escape(c["title"])}</a><small>{escape(c["id"])}</small></td>'
            f'<td>{"Open" if c["status"] == "open" else "Forthcoming"}</td><td>{_fmt(c["deadline"])}</td><td>{_money(c.get("budget"))}</td></tr>'
            for c in upcoming[:20])
        faq = [
            (f"How many {title} are open now?",
             f"As of {_fmt(today.isoformat())}, {len(op)} are open for submission and {len(fc)} are forthcoming, according to the European Commission's Funding & Tenders Portal."),
            (f"When is the next deadline?",
             f"The next deadline is {_fmt(nxt['deadline'])}, for “{nxt['title']}” ({nxt['id']})." if nxt else "There is no open or forthcoming deadline in this group right now. New calls are added as the Commission publishes them; check back or subscribe to alerts."),
            ("What is the total indicative budget?",
             f"The indicative budget of the open and forthcoming topics listed here adds up to {_money(budget)}." if budget else "The Commission has not published topic budgets for the calls currently listed."),
            ("Where do I apply?",
             "Proposals are submitted through the EU Funding & Tenders Portal before 17:00 Brussels time on the deadline day. Always read the official call documents before applying."),
            ("Can Ullswater Investments help me apply?",
             "Yes. Ullswater Investments, EU funding advisors based in Madrid, matches projects with the right call, builds consortia and writes and reviews proposals."),
        ]
        extra = EXTRA.get(slug, {})
        faq = faq[:-1] + extra.get("faq", []) + faq[-1:]
        sections = "".join(f'<h2 style="margin-top:48px">{escape(h)}</h2>{html}' for h, html in extra.get("sections", []))
        faq_html = "".join(f"<details class=\"mod\"><summary>{escape(q)}</summary><p style=\"padding:0 22px 16px;margin:0;color:var(--muted)\">{escape(a)}</p></details>" for q, a in faq)
        stats = (f'<ul class="stats"><li><strong>{len(op)}</strong>open now</li><li><strong>{len(fc)}</strong>forthcoming</li>'
                 f'<li><strong>{_fmt(nxt["deadline"]) if nxt else "—"}</strong>next deadline</li><li><strong>{_money(budget)}</strong>indicative budget</li></ul>')
        table = (f'<div style="overflow-x:auto"><table class="gt"><thead><tr><th>Call topic</th><th>Status</th><th>Deadline</th><th>Budget</th></tr></thead><tbody>{rows}</tbody></table></div>'
                 if rows else '<div class="panel"><p style="margin:0">No open or forthcoming calls in this group today. The list updates automatically every day.</p></div>')
        body = f"""<section class="hero sm"><div class="wrap"><div class="crumbs"><a href="/">Home</a> › <a href="/guides/">Guides</a> › {escape(title)}</div>
<p class="kicker">Guide · updated {_fmt(today.isoformat())}</p><h1>{escape(h1)}</h1><p class="lead">{escape(intro)}</p>{stats}
<div class="actions"><a class="btn" href="{calls_base}/">Search all EU calls</a><a class="btn ghost" href="/eu-fund-matching/">Get help to apply</a></div></div></section>
<section class="band"><div class="wrap"><h2>Upcoming deadlines</h2><p class="sub">Open and forthcoming topics, sorted by next deadline. Source: European Commission, EU Funding &amp; Tenders Portal. Data refreshed daily.</p>{table}
{sections}
<h2 style="margin-top:48px">Frequently asked questions</h2>{faq_html}</div></section>"""
        jsonld = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                      {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
                  {"@context": "https://schema.org", "@type": "ItemList", "name": h1, "numberOfItems": len(upcoming),
                   "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": c["title"], "url": c["url"]} for i, c in enumerate(upcoming[:20])]}]
        desc = (f"{len(op)} open and {len(fc)} forthcoming {title}, next deadline "
                f"{_fmt(nxt['deadline']) if nxt else 'to be announced'}. Deadlines and budgets from the EU Funding & Tenders Portal, updated daily.")
        out[f"/guides/{slug}/"] = (seo_title(slug, title, f"{today.year}–{today.year + 1}"), desc, body, jsonld)
        tiles.append((slug, title, len(op), len(fc), nxt))
    cards = "".join(f'<a class="card" href="/guides/{s}/"><h3>{escape(t)}</h3><p>{o} open · {f} forthcoming'
                    f'{" · next deadline " + _fmt(n["deadline"]) if n else ""}</p><span class="go">Read the guide →</span></a>' for s, t, o, f, n in tiles)
    body = f"""<section class="hero sm"><div class="wrap"><div class="crumbs"><a href="/">Home</a> › Guides</div><p class="kicker">Guides · updated {_fmt(today.isoformat())}</p>
<h1>EU funding guides {today.year}–{today.year + 1}</h1><p class="lead">Practical, data-driven guides to the main EU funding programmes: what each one funds, how many calls are open, the next deadlines and budgets. Updated every day from the European Commission.</p></div></section>
<section class="band"><div class="wrap"><div class="grid g3">{cards}</div></div></section>"""
    out["/guides/"] = (f"EU funding guides {today.year}–{today.year + 1}: Horizon Europe, EIC, Digital Europe, EDF | Ullswater Investments",
                       "Data-driven guides to Horizon Europe clusters, EU Missions, EIC, MSCA and ERC, Digital Europe, the European Defence Fund and cascade funding, updated daily.",
                       body, {"@context": "https://schema.org", "@type": "CollectionPage", "name": "EU funding guides", "url": "https://www.ullswaterinvestments.com/guides/"})
    return out

"""Editorial content of www.ullswaterinvestments.com (migrated from Google Sites, revised in English).
Edit the texts here; build.py turns them into pages."""

# Outlook Bookings (emilio.mulet@ullswaterinvestments.com): 1-hour Teams meeting, Mon-Fri 10:00-11:00, so one booking a day.
BOOK = "https://outlook.office.com/bookwithme/user/e458fce3fc324c73bf552650547cf141@ullswaterinvestments.com/meetingtype/nBIRMB9DAUGZ7TZQg15B-A2?anonymous"
EMAIL = "eufunding@ullswaterinvestments.com"
CALLS = "https://calls.ullswaterinvestments.com"
NEWS = "https://news.ullswaterinvestments.com"
EVENTS = "https://events.ullswaterinvestments.com"
TENDERS = "https://tenders.ullswaterinvestments.com"

MISSION = ("Our mission is to empower European innovation and sustainable growth by demystifying and unlocking public finance. "
           "Groundbreaking projects and ambitious companies are the engine of Europe's future, and we help them secure the financial resources they need to thrive.")

TEAM = ("Our team of senior consultants brings together backgrounds in public finance, grant writing, venture capital and European policy. "
        "We understand not just the written rules of each call for proposals, but also the priorities and logic of the institutions behind it.")

# Mejora 6 (auditoría dic. 2026): qué gana una empresa trabajando con Ullswater, en una frase, arriba de la portada.
VALUE_PROP = ("One senior team finds the right call, builds the consortium and writes the proposal with you, "
              "from the first idea to the signed grant agreement.")

PARTNER_QUOTE = ("We work not as transactional consultants but as embedded strategic partners. EU funding demands clear communication and well-defined roles "
                 "among partners, so we join your team to co-develop the funding strategy from the ground up. We manage the whole process: identifying the right call, "
                 "building the consortium, writing the proposal and handling communication after submission. The result is a coherent, powerful application, "
                 "while your team stays focused on what it does best: innovation and execution.")

HOW_FUNDING = ("EU funding is not a single source but an ecosystem with its own logic, priorities and mechanisms: grants managed directly by the European Commission, "
               "funds managed by national and regional authorities, loans from the European Investment Bank and venture capital backed by the European Investment Fund. "
               "Understanding how these pieces fit together is the first step towards a successful funding strategy.")

EXPLORE = [
    ("Horizon Europe", "The EU's main research and innovation programme, from frontier science to market uptake.",
     "https://research-and-innovation.ec.europa.eu/funding/funding-opportunities/funding-programmes-and-open-calls/horizon-europe_en", "🔬"),
    ("European Green Deal", "Funding for climate, environment and sustainability projects.",
     "https://commission.europa.eu/strategy-and-policy/priorities-2019-2024/european-green-deal/finance-and-green-deal_en", "🌱"),
    ("REPowerEU", "Funding for clean energy, energy savings and energy security.",
     "https://commission.europa.eu/topics/energy/repowereu_en", "⚡"),
    ("Defence", "Funding for defence, security and dual-use capabilities: EDF, EDIP and more.",
     "https://commission.europa.eu/topics/defence/future-european-defence_en", "🛡️"),
    ("European Investment Fund", "Europe's leading provider of risk finance for entrepreneurship and innovation, investing through VC funds.",
     "https://www.eif.org/index.htm", "📈"),
    ("InvestEU", "A single EU guarantee that mobilises over €372 billion of public and private investment.",
     "https://investeu.europa.eu/index_en", "🏦"),
]

EIF_TEXT = [
    "The EIF, part of the European Investment Bank Group, is Europe's leading developer of risk financing for entrepreneurship and innovation. "
    "It does not invest directly in companies: it acts as a cornerstone investor in the European venture capital ecosystem, filling market gaps where "
    "high-risk, high-impact innovation struggles to attract purely private capital.",
    "EIF-backed funds bring \"smart money\" and expertise, and invest in the most promising high-tech companies in sectors such as life sciences, cleantech and ICT. "
    "Being investment ready therefore means being prepared to pass the rigorous due diligence of these professional, market-driven investors.",
]

INVESTEU_TEXT = ("The InvestEU programme is the EU's single investment support mechanism. It gives an EU budget guarantee to implementing partners such as the EIB and the EIF, "
                 "so they can take on higher-risk projects. It is organised in four policy windows: sustainable infrastructure; research, innovation and digitisation; "
                 "SMEs; and social investment and skills.")

SERVICES = [
    ("investment-readiness", "Investment Readiness",
     "Prepare your company and your proposal to meet the standards of EU evaluators, the EIB and EIF-backed investors."),
    ("eu-fund-matching", "EU Fund Matching",
     "Find the grant, loan or equity instrument, and the exact call, with the highest probability of success for your project."),
    ("strategic-positioning", "Strategic Positioning",
     "Become a visible, credible partner for the European Commission, the EIB and EU consortia, and turn that position into funded projects."),
    ("tender-readiness", "Tender Readiness",
     "Win public contracts of the EU institutions and of national, regional and local buyers across Europe: bid/no-bid, offer writing and consortia."),
]

TOOLS = [
    ("Open EU calls", "Every open and forthcoming call, updated daily from the EU portal.", CALLS + "/"),
    ("Fund Finder", "Describe your project and get a ranked shortlist of matching calls.", CALLS + "/finder/"),
    ("AI pre-check", "Test your idea against a call: fit, indicative scores and gaps.", CALLS + "/review/"),
    ("Partner board", "Find consortium partners or offer to join one.", CALLS + "/partners/"),
    ("Spain", "National and regional R&D and industry calls from the BDNS.", CALLS + "/spain/"),
    ("Email alerts", "A free weekly email with new calls for your keywords.", CALLS + "/alerts/"),
    ("EU public tenders", "Open tenders of the EU institutions and of every EU country (TED), updated daily.", TENDERS + "/"),
]

# ---------- Tender Readiness ----------
TR_INTRO = ("Public procurement is the other half of European money. EU institutions and agencies, ministries, regions, cities and hospitals buy services, "
            "supplies and works through open tenders, and every year thousands of them get few or no bids from SMEs. We help you choose the right tenders, "
            "write a compliant and competitive offer, and team up when you cannot qualify alone.")
TR_WHY = [
    ("Not a grant: a contract", "A tender pays for a service, a supply or a work at a price you set. There is no co-financing and you keep the margin, but the buyer defines the requirements."),
    ("A huge, under-used market", "Tens of thousands of tenders are open at any time on TED, plus the calls for tenders of the European Commission and the EU agencies. Many receive a single bid."),
    ("Rules you must get right", "Exclusion and selection criteria, the ESPD, award criteria and deadlines are strict: one missing document is enough to be excluded."),
]
TR_STEPS = [
    ("1", "Watch", "We track the tenders that match your CPV codes, countries and size, from the EU portal and TED, and send you the ones worth a look."),
    ("2", "Bid / no-bid", "In 48 hours we read the tender documents and tell you if you qualify, what it takes to win, the risks and the effort."),
    ("3", "Team up", "If you cannot meet the selection criteria alone, we find partners or subcontractors and set up a joint bid."),
    ("4", "Write and submit", "Technical offer built on the award criteria, price structure, administrative file (ESPD, declarations) and submission through eTendering or the national platform."),
]
TR_WHAT = [
    ("Tenders of the EU institutions", "European Commission, EU agencies, Parliament and other bodies: studies, evaluations, IT, communication, events and framework contracts."),
    ("National, regional and local tenders", "Buyers in every EU country publish above-threshold tenders in TED: digital services, consulting, engineering, health, energy and works."),
    ("Framework contracts and DPS", "Long-term framework agreements and dynamic purchasing systems that open a steady flow of specific contracts."),
]

TR_FAQ = [
    ("Can a small company win public tenders?",
     "Yes. Many tenders are split into lots, a large share of contracts in Spain are below one million euros and many get a single bid. The key is to choose tenders whose solvency you meet and to read the award criteria before writing a word."),
    ("What do I need to bid for a public tender in Spain?",
     "Economic and technical solvency (turnover, similar contracts, sometimes a classification), the European Single Procurement Document (DEUC/ESPD), being up to date with tax and social security, an electronic signature and, in most tenders, a technical offer and a price."),
    ("What is a bid / no-bid analysis?",
     "A short review of the tender documents that tells you, before you spend time on the offer, whether you qualify, how the points are awarded, which price you need, the risks and the effort it takes."),
    ("What is the free tender diagnosis?",
     "On every tender we have analysed in full you answer a few questions about your company and get, for free, whether you meet the requirements, the score you can expect, the price you need to win and a roadmap to the deadline."),
    ("Which tenders do you cover?",
     "Every open tender in Spain (State, regional governments, provincial and county councils and town councils), the tenders of the EU institutions and agencies and the national tenders of every European country published in TED."),
    ("Can you help me team up with other companies?",
     "Yes. When you cannot meet the solvency alone we look for partners or subcontractors and set up a joint bid (UTE) or the use of third-party resources."),
]


# ---------- Investment Readiness ----------
IR_INTRO = [
    "Securing European funding, whether a grant, a loan or an equity investment, takes more than a brilliant idea. It is a highly competitive process in which your project "
    "is judged on its intrinsic merit and also on its presentation, strategic alignment and professional credibility.",
    "European institutions such as the Commission's Directorates-General, the European Investment Bank (EIB) and the European Investment Fund (EIF) are stewards of public capital. "
    "They need to see a project that is innovative, viable, well managed and closely aligned with their objectives.",
    "Presenting your project the right way is not about appearances. It is about showing a deep understanding of the funding landscape and presenting your project with the clarity "
    "and professionalism that inspire confidence. A poorly structured proposal, a misaligned business case or a missed formality can sink even a groundbreaking project. "
    "Our advisory services make sure your company is ready to meet these standards from the very first interaction.",
]
IR_NEED = ("A robust, bankable project with a well-developed business plan. The EIB and its financial intermediaries need to be convinced of your project's long-term financial "
           "sustainability and of its fit with strategic priorities such as the green and digital transitions. An EIB-backed loan often has a signalling effect that makes it "
           "easier to attract other private investors.")
IR_PITFALLS = [
    "A vague problem definition or a weak business case.",
    "No real-world validation or market traction.",
    "No clear path to profitability and scale.",
    "Poorly prepared investor documents and a weak pitch.",
]
IR_QUOTE = ("Falling short in any of these areas signals risk to the funding body. Our role is to help you reduce that risk by building a compelling, professional case "
            "tailored to the type of funding you are seeking.")
PILLARS = [
    ("Strategic alignment", "Does your project directly contribute to the stated policy goals of the funding programme?"),
    ("Project viability", "Is your plan realistic, your budget coherent and your business model sound?"),
    ("Professional execution", "Is the application flawless, compliant with every rule and presented with absolute clarity?"),
]
PHASES = [
    ("Phase 1", "Strategic preparation", "Before you write, lay the foundations.", [
        ("Internal analysis", "Assess your strengths, resources and innovation capacity."),
        ("Opportunity watch", "Monitor the official portals and shortlist the calls that best match your strategy."),
        ("Consortium building", "Find reliable, complementary partners when the call requires a consortium. The Enterprise Europe Network (EEN) can help."),
    ]),
    ("Phase 2", "The three pillars of evaluation", "Evaluators look for clarity and coherence: strategic alignment, viability and professional execution.", []),
    ("Phase 3", "Execution and submission", "The quality of the submission is the evaluators' first impression.", [
        ("Clear writing", "Use clear, concise and persuasive language, free of jargon and errors."),
        ("External review", "Ask experts for feedback. National Contact Points (NCPs) offer free guidance; in Spain, see the official Horizon Europe portal."),
        ("Current framework", "Calls for 2026–2027 follow the Horizon Europe Work Programme 2026–2027. Horizon Europe ends in 2027 and its successor, FP10 (2028–2034), "
                              "is still being negotiated, so plan multi-year funding roadmaps with both in mind."),
        ("Timely submission", "Submit through the EU Funding & Tenders Portal well before the deadline. Horizon Europe calls close at 17:00 Brussels time and late proposals are not accepted."),
    ]),
]
IR_LINKS = [
    ("Enterprise Europe Network", "https://een.ec.europa.eu/"),
    ("National Contact Points", "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/support/ncp"),
    ("Horizon Europe in Spain (official portal)", "https://www.horizonteeuropa.es/"),
    ("EU Funding & Tenders Portal", "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home"),
]
VC_DOMAINS = [
    ("👥", "Compelling team", "Show expertise and the capacity to execute."),
    ("📈", "Scalable business model", "Show a clear path to significant market share."),
    ("💡", "Protected IP", "Secure your technology or innovation."),
    ("💶", "Robust financials", "Present clear projections and metrics."),
]

# ---------- EU Fund Matching ----------
FM_INTRO = ("We analyse your project's objectives, sector and scope to navigate the EU funding matrix. We identify the most suitable programme, whether Horizon Europe, "
            "Digital Europe or a national fund, and pinpoint the call that gives you the highest probability of success.")
FM_PILLARS = [
    ("Grants", "Non-repayable funding for projects aligned with EU policy.",
     [("The challenge", "Hundreds of programmes (Horizon Europe, LIFE, Digital Europe…) with specific, competitive calls, managed either directly by the Commission or by national authorities."),
      ("Our expertise", "We identify the programme and the exact call with the highest probability of success for your project.")]),
    ("Loans", "Favourable debt financing backed by the European Investment Bank (EIB).",
     [("The challenge", "The EIB lends to SMEs through local partner banks: you apply to a bank in your country, not to the EIB."),
      ("Our expertise", "We match your needs with local lenders that have active EIB credit lines.")]),
    ("Capital", "Venture capital through funds backed by the European Investment Fund (EIF).",
     [("The challenge", "The EIF invests in VC funds, not directly in start-ups: you need to raise from an EIF-backed fund."),
      ("Our expertise", "We get you investment ready and introduce you to the right EIF-backed investors.")]),
]
FM_DIRECT = [
    ("Horizon Europe", "The EU's key programme for research and innovation, from fundamental science to market uptake.", "Researchers, companies, SMEs",
     "https://research-and-innovation.ec.europa.eu/funding/funding-opportunities/funding-programmes-and-open-calls/horizon-europe_en"),
    ("Digital Europe Programme", "Digital transformation of Europe's economy and society: AI, HPC, cybersecurity, skills.", "SMEs, public sector",
     "https://digital-strategy.ec.europa.eu/en/activities/digital-programme"),
    ("InvestEU", "Mobilises private investment for strategic, sustainable and innovative projects through budget guarantees.", "Companies of all sizes, investors",
     "https://investeu.europa.eu/index_en"),
    ("LIFE Programme", "The EU's instrument for the environment, nature conservation and climate action.", "Companies, NGOs, public sector",
     "https://cinea.ec.europa.eu/programmes/life_en"),
    ("Creative Europe", "Supports the cultural, creative and audiovisual sectors.", "Cultural organisations, audiovisual sector",
     "https://culture.ec.europa.eu/creative-europe"),
    ("Erasmus+", "Mobility and cooperation in education, training, youth and sport.", "Education, youth, sport",
     "https://erasmus-plus.ec.europa.eu/"),
]
FM_SHARED = [
    ("Cohesion funds (ERDF, ESF+)", "Reduce disparities between EU regions by funding infrastructure, jobs and SME competitiveness.", "Public authorities, SMEs, NGOs",
     "https://ec.europa.eu/regional_policy/funding_en"),
    ("Common Agricultural Policy", "Supports farmers, food security and sustainable rural development.", "Farmers, rural associations",
     "https://agriculture.ec.europa.eu/common-agricultural-policy_en"),
    ("NextGenerationEU (RRF)", "The temporary recovery plan focused on the green and digital transitions.", "Public sector, companies, R&D&I",
     "https://next-generation-eu.europa.eu/index_en"),
]
FM_GATEWAYS = [
    ("EU Funding & Tenders Portal", "The European Commission's single gateway for finding and managing EU grants and procurement contracts.",
     "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home"),
    ("EIB-backed loans", "Find the EIB's partner institutions in your country on the EIB website, then apply to that bank, mentioning your interest in an EIB-backed loan.",
     "https://www.eib.org/en/projects/loans/index.htm"),
    ("InvestEU guarantee", "Works like an insurance policy: it absorbs part of the risk of strategic or higher-risk projects so that the EIB and other partners can lend.",
     "https://investeu.europa.eu/index_en"),
]

# ---------- Strategic Positioning ----------
SP_INTRO = "Success in EU funding is not only about innovation. It is about becoming a visible, credible and influential part of the European ecosystem."
SP_BUDGET = ("The EU budget is one of the largest investment pools in the world: around €2 trillion combining the 2021–2027 Multiannual Financial Framework and NextGenerationEU.")
SP_PROCESS = [("🔍", "Ecosystem mapping", "Identify the key institutions and opportunities."),
              ("📍", "Strategic positioning", "Build visibility and credibility."),
              ("📝", "Proposal crafting", "Develop a compelling, aligned narrative."),
              ("🏆", "Funding secured", "Navigate the evaluation and win support.")]
SP_WHY = [("Mastering complexity", "Deep working knowledge of the EU framework, its institutions and evolving policies, to find your precise opportunities."),
          ("Overcoming fierce competition", "High-impact proposals that match the call objectives and speak the evaluators' language."),
          ("Insider knowledge", "Context, established networks and an understanding of the unwritten rules that are hard to see from the outside.")]
SP_VALUE = [("Influence policy", "Take part in stakeholder consultations and help shape future frameworks and funding priorities for your sector."),
            ("Credibility and trust", "An application from a known organisation carries credibility in any funding or partnership negotiation."),
            ("Early intelligence", "Learn about upcoming calls and policy shifts early, and gain time to prepare winning strategies.")]
SP_HOW = [("Strategic ecosystem mapping", "A roadmap of the institutions, policymakers and platforms that matter most to your business."),
          ("Network access", "The right introductions, so your voice reaches the people who matter."),
          ("Your policy narrative", "We translate your commercial objectives into the language of EU policy, positioning you as a partner in the EU's strategic goals."),
          ("Tailored intelligence", "Curated, actionable intelligence so you can anticipate change and seize opportunities.")]

# ---------- About ----------
ABOUT_INTRO = ("Ullswater Investments is a European funding advisory and venture-building firm with offices in Madrid and Brussels. We help SMEs, start-ups, technology centres and consortia secure and "
               "manage EU and Spanish public funding, including Horizon Europe, the EIC, Digital Europe, CDTI, ENISA and Red.es, with particular expertise in data spaces, "
               "health data and sovereign AI.")
ABOUT_SECTIONS = [
    ("What we do", "We identify the EU and Spanish funding instruments that fit each project, match it with the right calls, write and coordinate proposals and consortia, and "
                   "support grant management and reporting after the award. We also prepare companies for investment from venture capital funds backed by the European Investment Fund (EIF)."),
    ("Who we work with", "SMEs, start-ups and scale-ups, technology centres, research consortia and public bodies in Spain and across the EU."),
    ("Specialisms", "Federated data spaces (Gaia-X and IDSA architectures), health data and the European Health Data Space, sovereign AI, and procurement and circular-economy data. "
                    "We have advised three federated data space demonstrators funded under Spain's data space programme: Global Data Care (health), PROCUREDATA (public procurement) "
                    "and EcoDataNet (circular economy and waste)."),
]
FACTS = [
    ("Legal name", "Ullswater Investments S.L."),
    ("Tax ID (CIF)", "B10740942"),
    ("Founded", "27 May 2022 (Registro Mercantil de Madrid)"),
    ("Registered office", "Calle Costa Brava 15, 2º C, 28034 Madrid, Spain"),
    ("Madrid office", "Calle Ramírez de Arellano 17, 28043 Madrid, Spain"),
    ("Brussels office", "Square de Meeûs 37, 1000 Brussels, Belgium (European Quarter)"),
    ("Managing Partner", "Emilio Mulet"),
    ("Programmes", "Horizon Europe, EIC (Pathfinder, Transition, Accelerator), Digital Europe, InvestEU and EIF, LIFE, Innovation Fund, CDTI, ENISA, Red.es"),
    ("Languages", "English, Spanish"),
]

# ---------- Courses ----------
COURSE_TITLE = "Executive Programme in EU Funding Management for Defence and Dual-Use"
COURSE_SUB = "Strategy, financing and delivery of technological sovereignty projects"
COURSE_FOR = "Six modules for companies, research centres and public bodies working in defence, security and dual-use technologies."
MODULES = [
    ("The European defence ecosystem and strategic framework", [
        ("Strategic autonomy and the Strategic Compass", "Europe's independence in defence and the objectives set out in the Strategic Compass."),
        ("Institutional architecture: DG DEFIS, EDA and Member States", "The roles of the Directorate-General for Defence Industry and Space, the European Defence Agency and the Member States."),
        ("The dual-use concept", "Technologies that serve civil and military markets, maximising the impact of investment."),
        ("PESCO and its impact", "Permanent Structured Cooperation: collaborative defence projects between EU countries.")]),
    ("The European Defence Fund (EDF)", [
        ("Research vs. development", "The difference between research actions and the development of operational capabilities."),
        ("Action categories and work programmes", "Types of calls by technology readiness level (TRL) and annual priorities."),
        ("Financial rules and bonuses", "Funding rates, cross-border bonuses and SME participation in consortia."),
        ("Consortia, eligibility and ownership", "Participant requirements by country, leadership and intellectual property."),
        ("SMEs and EUDIS", "Opportunities for small companies through the EU Defence Innovation Scheme.")]),
    ("Synergies and other financial instruments", [
        ("Action Plan on Synergies", "The Commission's strategy to coordinate civil and defence funds."),
        ("Horizon Europe Cluster 3 (Civil Security)", "Dual-use opportunities in the EU research and innovation programme."),
        ("Military mobility and CEF", "Dual-use transport infrastructure under the Connecting Europe Facility."),
        ("Space programmes and Digital Europe", "Galileo, Copernicus, secure connectivity, and cybersecurity and AI projects applied to defence."),
        ("Structural funds (ERDF) in defence", "Using cohesion funds to strengthen the defence industrial base in European regions.")]),
    ("Preparing winning proposals (pre-award)", [
        ("Strategic reading of the call topic", "Implicit priorities, expected KPIs and the evaluation criteria."),
        ("Consortium building and teaming", "Balanced teams with strong technical and geographic complementarity."),
        ("Technical excellence and methodology", "Showing innovation, feasibility and a robust methodology."),
        ("Security and ethics self-assessment", "Export risks, dual use and compliance with European ethical principles."),
        ("Budget and value for money", "A coherent, justified budget that shows cost-effectiveness.")]),
    ("Managing defence projects (post-award)", [
        ("Grant Agreement vs. Consortium Agreement", "The contract with the EU versus the internal agreement between partners."),
        ("EU classified information (EUCI)", "Security protocols for RESTREINT, CONFIDENTIEL and SECRET information."),
        ("Intellectual property in defence", "Background and results, access rights, licences and protection of strategic innovations."),
        ("Technical and financial reporting", "Periodic deliverables, cost audits and milestones."),
        ("Exploitation and export control", "Bringing results to market while complying with EU and national export-control regimes.")]),
    ("Technology trends and the future", [
        ("Disruptive technologies", "AI, quantum computing for cryptography and biotechnology in defence."),
        ("Space and cyber defence", "Observation satellites, secure space communications and protection against cyberattacks."),
        ("Sustainability and energy in defence", "Lower emissions, renewable energy at military bases and greener logistics."),
        ("Resilient supply chains", "Reducing dependencies, diversifying suppliers and strategic European production."),
        ("EDIP and joint procurement", "The European Defence Industry Programme and collaborative procurement between Member States.")]),
]

# ---------- Offices ----------
OFFICES = [
    {"city": "Madrid", "role": "Headquarters", "street": "Calle Ramírez de Arellano 17", "postcode": "28043", "locality": "Madrid", "country": "Spain", "cc": "ES",
     "note": "Our headquarters, working with SMEs, technology centres and public bodies across Spain.",
     "img": "/assets/img/office-madrid.webp", "alt": "Madrid skyline, Cuatro Torres business area",
     "credit": "Photo: Madrid, Cuatro Torres Business Area · Wikimedia Commons (CC0)",
     "map": "https://www.google.com/maps/search/?api=1&query=Calle+Ram%C3%ADrez+de+Arellano+17%2C+28043+Madrid"},
    {"city": "Brussels", "role": "European Quarter office", "street": "Square de Meeûs 37", "postcode": "1000", "locality": "Brussels", "country": "Belgium", "cc": "BE",
     "note": "In the heart of the European Quarter, near Place du Luxembourg, a few minutes' walk from the European Parliament and Bruxelles-Luxembourg station.",
     "img": "/assets/img/office-brussels.webp", "alt": "Square de Meeûs park in Brussels with its gilded winged statue",
     "credit": "Photo: Square de Meeûs, Brussels · Romaine, Wikimedia Commons (CC0)",
     "map": "https://www.google.com/maps/search/?api=1&query=Square+de+Mee%C3%BBs+37%2C+1000+Brussels"},
]

# ---------- European projects (home section + /projects/ + /data/projects.json) ----------
# One entry per project. Facts come from each project's landing page; keep them in step.
# group: lead | partner | advisor   status: proposal | funded | ongoing   live: True once the subdomain is deployed
PROJECTS_INTRO = ("We do not only advise on European funding. We sit inside the consortia: leading projects, coordinating national teams "
                  "and building the technology with industry, hospitals and research centres. These projects are still being prepared "
                  "and their consortia remain open: we can work hand in hand with you to bring new partners into any of them. "
                  "The only exception is DR-MBANK, which is already funded and in execution.")
PROJECTS_OPEN_NOTE = ("Projects marked \u201cOpen to new partners\u201d are in preparation: their consortia can still take on new partners and their "
                      "content reflects the current draft proposal. DR-MBANK is funded and in execution and does not accept new partners.")
PROJECTS_STATS = [("50+", "projects by our team since 2014"), ("14+", "countries in our consortia"), ("7", "new projects open now to NEW PARTNERS")]
PROJECTS_FEATURED = "dataspaces"  # European Data Spaces: our strongest line, in the large featured block
PROJECTS = [
    # Broad own line of Ullswater and Software in a Box (not an ITEA/Eureka call): federated data spaces in several sectors.
    {"slug": "dataspaces", "acronym": "European Data Spaces", "title": "Sovereign, federated data spaces for every sector",
     "programme": "Ullswater · Own line", "challenge": "Data spaces · Gaia-X · Data Act & DGA", "status": "ongoing", "group": "lead", "live": True,
     "role": "Promoter and technology lead",
     "pitch": "Data spaces where companies, hospitals and public bodies share data without giving it away: each participant keeps control and sets its own usage rules, in line with Gaia-X, the Data Act, the DGA and the European Health Data Space.",
     "contribution": "Through Software in a Box, our team designed and built three federated data space demonstrators funded by the Spanish Secretary of State for Digitalisation and AI (SEDIA, 2024–2026): Global Data Care (health), PROCUREDATA (public procurement) and EcoDataNet (circular economy). We now take them to new sectors and partners with our own connectors (Eclipse EDC and Pontus-X compute-to-data).",
     "facts": [("3", "sector demonstrators"), ("2024–26", "funded and delivered"), ("Gaia-X", "IDSA · Pontus-X connectors")]},
    {"slug": "proactedge", "acronym": "ProAct-Edge", "title": "Trusted Industrial Edge Intelligence Platform",
     "programme": "ITEA 4 · Call 2026 · 26018", "challenge": "Smart Industry · Edge AI", "status": "proposal", "group": "lead", "live": True,
     "role": "Proxy project leader",
     "pitch": "Edge AI that warns weeks before a machine fails, explains every alert in plain language and keeps all industrial data inside the plant.",
     "contribution": "Proxy project leader of the whole consortium, with ACD (Türkiye). We lead the elevator-manufacturing pilot in Spain (UC-ES1), edge AI and MES/AGV integration.",
     "facts": [("22", "partners"), ("8", "countries"), ("6", "industrial pilots"), ("2027–30", "planned period")]},
    {"slug": "hoskit", "acronym": "HOSKIT", "title": "Holistic Sovereignty Kit for Digital Systems",
     "programme": "ITEA 4 · Call 2026 · 26013", "challenge": "Safety & Security · Digital sovereignty", "status": "proposal", "group": "lead", "live": True,
     "role": "Spanish national coordinator",
     "pitch": "Use the best cloud, AI and software services without losing the power to leave: see your dependencies, cost an exit and switch when conditions change.",
     "contribution": "Through Software in a Box, our technology company: coordination of the Spanish consortium, the AI layer and the on-premise AI substitution option.",
     "facts": [("25", "partners"), ("7", "countries"), ("4", "sovereignty dimensions"), ("2027–30", "planned period")]},
    {"slug": "samba", "acronym": "SAMBA", "title": "Small language models for supervised industrial agentic AI",
     "programme": "ITEA · Call 2026 · 26039", "challenge": "Smart Industry · Agentic AI", "status": "proposal", "group": "lead", "live": True,
     "role": "Spanish use-case owner · TI1 lead",
     "pitch": "On-premise agents that read plant data, investigate events and propose responses in existing factories and warehouses. People with authority decide.",
     "contribution": "We own the Spanish industrial use case and lead innovation TI1: MCP servers and the edge small-language-model platform.",
     "facts": [("23", "organisations"), ("9", "countries"), ("6+1", "pilots and testbed"), ("2028–30", "planned period")]},
    {"slug": "cognigene", "acronym": "CogniGENE", "title": "Early detection of cognitive and neuropsychiatric change",
     "programme": "ITEA 4 · Call 2026 · 26008", "challenge": "Smart Health", "status": "proposal", "group": "partner", "live": True,
     "role": "Partner · data-space integration (WP5)",
     "pitch": "One shared timeline from home to hospital that follows each person against their own baseline, so clinicians spot sustained change earlier.",
     "contribution": "Data-space connectors, usage policies, consent and audit, and on-premise sovereign AI (Global Data Care, COGNITIV).",
     "facts": [("22", "partners"), ("8", "countries"), ("6", "pilots and studies"), ("2028–30", "planned period")]},
    {"slug": "ehdsjungle", "acronym": "EHDS-JUNGLE", "title": "Clinical intelligence for the European Health Data Space",
     "programme": "ITEA · Call 2026 · 26041", "challenge": "Smart Health · EHDS", "status": "proposal", "group": "advisor", "live": True,
     "role": "Funding advisor · project portal",
     "pitch": "Interprets multilingual health records and reconciles conflicting care pathways for patients with several chronic conditions, under auditable policies.",
     "contribution": "Funding strategy and project portal, with Accuro Technology as Spanish national coordinator.",
     "facts": [("3", "use cases: Finland, Spain, Türkiye"), ("5", "core innovations"), ("2028–30", "planned period")]},
    {"slug": "drmbank", "acronym": "DR-MBANK", "title": "Disaster Resilient Mobile Bank Branch",
     "programme": "Eureka · Türkiye–Spain", "challenge": "FinTech · Resilience", "status": "funded", "group": "advisor", "live": True,
     "role": "Funding advisor · project portal",
     "pitch": "A modular, offline-first mobile bank branch with a multilingual voice and vision AI agent, for disaster-affected and underserved areas.",
     "contribution": "Funding strategy for the Eureka (Türkiye–Spain) international line and the Spanish national line, and project portal.",
     "facts": [("2", "countries: Türkiye, Spain"), ("2", "funding lines"), ("5", "core innovations")]},
    # Own product of Software in a Box (not an ITEA/Eureka project): its site lives on softwareinabox.eu, so "url" overrides the subdomain.
    {"slug": "argos", "acronym": "ARGOS", "title": "Verified Compliance Agent for EU data rules",
     "programme": "Software in a Box · Own product", "challenge": "LegalTech · GDPR, EHDS & AI Act", "status": "proposal", "group": "lead", "live": True, "in_footer": False,  # Emilio 30/11/2026: not in the footer of any site
     "url": "https://argos.softwareinabox.eu/",
     "role": "Product owner, through Software in a Box",
     "pitch": "A sovereign AI agent that actively tests a company's information systems against the GDPR, the European Health Data Space and the AI Act, and proves compliance with technical evidence instead of declarations.",
     "contribution": "Software in a Box, Ullswater's technology company, develops ARGOS. Ullswater builds its partner network: law firms, DPOs and companies that want to pilot it can join as partners at no cost and apply together for European and Spanish public funding.",
     "facts": [("3", "EU rules verified: GDPR, EHDS, AI Act"), ("On-premise", "no data leaves the client"), ("Health", "first pilot sector")]},
]
# Explainer video of each project, shown on /projects/ (click-to-play, youtube-nocookie) with VideoObject data.
# YouTube (@ullswaterinvestments) is the single source: "yt" is the video id. "mp4" is only a stopgap for a video
# not yet on the channel. Thumbnails live in content/img/projects/<slug>.jpg (960×540).
PROJECT_VIDEOS = {
    "proactedge": {"yt": "OiHE_3M01pY", "len": "7:22", "date": "2026-11-03",
                   "name": "ProAct-Edge (ITEA 26018) | Edge AI that anticipates, explains and acts"},
    "hoskit": {"yt": "baW2cyswRMg", "len": "5:55", "date": "2026-11-04",
               "name": "HOSKIT · Digital sovereignty you can prove | ITEA 26013"},
    "samba": {"yt": "c7sI_UY4tyc", "len": "7:44", "date": "2026-11-04",
              "name": "SAMBA (ITEA 26039) | Supervised agentic AI for the factories that already exist"},
    "cognigene": {"yt": "3i2mEFRHFvo", "len": "7:48", "date": "2026-11-03",
                  "name": "CogniGENE (ITEA 26008) | Spot the change before it is too late"},
    "ehdsjungle": {"yt": "_qTx0H-F3Z4", "len": "6:29", "date": "2026-11-04",
                   "name": "EHDS-JUNGLE (ITEA 26041) | Clinical intelligence on the European Health Data Space"},
    "drmbank": {"yt": "", "mp4": "https://drmbank.pages.dev/media/DR-MBANK_Video_EN_v1.0.mp4", "len": "5:39", "date": "2026-11-03",
                "name": "DR-MBANK | The bank branch that never goes dark"},
    # Animated presentations of the ARGOS site (click-to-play iframe, "src"); no YouTube video yet.
    "argos": {"src": "https://argos.softwareinabox.eu/presentaciones/d01/en/?modo=video&auto=1", "len": "0:32", "date": "2026-11-20",
              "es": "https://argos.softwareinabox.eu/presentaciones/d01/?modo=video&auto=1", "len_es": "0:34",
              "name": "ARGOS | What problem does it solve? Declared compliance vs. effective compliance"},
    "dataspaces": {"src": "https://argos.softwareinabox.eu/presentaciones/d24/en/?modo=video&auto=1", "len": "0:28", "date": "2026-11-20",
                   "es": "https://dataspaces.ullswaterinvestments.com/media/espacios-datos-v01-es.mp4", "len_es": "1:25",
                   "name": "European Data Spaces | Federated data spaces and verifiable credentials"},
}
# Spanish animated presentations (ARGOS style, HTML + audio) of the projects, shown instead of the English video on /es/.
# Served from /presentaciones/<slug>/ (files in content/presentaciones/<slug>/); only used when that folder exists.
PROJECT_VIDEOS_ES = {"proactedge": "3:49", "hoskit": "3:58", "samba": "3:42", "cognigene": "3:27", "ehdsjungle": "3:34", "drmbank": "3:25"}
PROJECT_GROUPS = [("all", "All projects"), ("lead", "Leading & coordinating"), ("partner", "Partner"), ("advisor", "Funding advisor")]
PROJECT_WAYS = [
    ("Leading and coordinating", "Project leadership, national coordination and ownership of use cases and innovations."),
    ("Building the technology", "Federated data spaces, usage policies, edge AI and on-premise sovereign AI from Software in a Box."),
    ("Securing the funding", "Funding strategy for the international and national lines, and a public portal for every project."),
]


# ---------------------------------------------------------------------------
# Home hero: AI entry point (Nov 2026). The 20 most important topics of the site, grouped like the top menu.
# Each chip is a real link (crawlers and visitors without JavaScript follow it); with JavaScript it opens the
# Funding Assistant with the question already asked. "top": the 14 shown in the hero (three rows), before "See all 22 topics".
# Fields: (group, label EN, label ES, question EN, question ES, url, url ES or None, top)
# Review monthly against the assistant's question log (D1 ullswater-ai, table questions).
TOPIC_GROUPS = [("eu", "EU funding &amp; tenders", "Financiación y licitaciones UE"), ("es", "Grants in Spain", "Ayudas en España"),
                ("data", "Projects, data &amp; AI", "Proyectos, datos e IA"), ("us", "Working with Ullswater", "Trabajar con Ullswater")]
TOPICS = [
    ("eu", "Open EU calls", "Convocatorias UE abiertas", "Which EU calls are open right now and which ones fit an innovative SME?", "¿Qué convocatorias europeas están abiertas ahora y cuáles encajan con una pyme innovadora?", CALLS + "/", None, True),
    ("eu", "Calls closing soon", "Convocatorias que cierran pronto", "Which EU calls close in the next 30 days?", "¿Qué convocatorias europeas cierran en los próximos 30 días?", CALLS + "/closing-soon/", None, True),
    ("eu", "Horizon Europe", "Horizonte Europa", "How does Horizon Europe work and which clusters have open calls now?", "¿Cómo funciona Horizonte Europa y qué clústeres tienen convocatorias abiertas ahora?", "/guides/horizon-europe-cluster-4-digital-industry-space/", None, True),
    ("eu", "EIC for startups", "EIC para startups", "Which EIC funding (Accelerator, Pathfinder, Transition) fits a deep-tech startup?", "¿Qué financiación del EIC (Accelerator, Pathfinder, Transition) encaja con una startup deep-tech?", "/guides/european-innovation-council-eic/", None, True),
    ("eu", "AI &amp; digital calls", "Convocatorias de IA y digital", "Which open EU calls fund artificial intelligence and digital projects?", "¿Qué convocatorias europeas abiertas financian proyectos de inteligencia artificial y digitales?", CALLS + "/theme/generative-ai/", None, True),
    ("eu", "Open public tenders", "Licitaciones públicas abiertas", "Which public tenders are open in Europe right now for a company like mine?", "¿Qué licitaciones públicas hay abiertas ahora en Europa para una empresa como la mía?", TENDERS + "/", TENDERS + "/es/", True),
    ("eu", "Public tenders in Spain", "Licitaciones en España", "Which public tenders in Spain close in the next 30 days?", "¿Qué licitaciones públicas en España cierran en los próximos 30 días?", TENDERS + "/country/es/", TENDERS + "/es/pais/es/", True),
    ("es", "Grants in Spain", "Ayudas en España", "Which State and regional grants for companies are open in Spain today?", "¿Qué ayudas estatales y autonómicas para empresas están abiertas hoy en España?", "/es/ayudas/", None, True),
    ("es", "Grants in my region", "Ayudas en mi comunidad", "Which grants for SMEs are open in my region of Spain?", "¿Qué ayudas para pymes hay abiertas en mi comunidad autónoma?", "/es/ayudas/", None, False),
    ("es", "R&amp;D calls in Spain", "I+D en España", "Which national R&D and innovation calls are open in Spain?", "¿Qué convocatorias nacionales de I+D+i están abiertas en España?", CALLS + "/spain/", None, False),
    ("es", "Find my funding", "Encontrar mi financiación", "I have a project idea: help me find the right EU or Spanish funding for it.", "Tengo una idea de proyecto: ayúdame a encontrar la financiación europea o española adecuada.", CALLS + "/finder/", None, True),
    ("es", "AI pre-check of my idea", "Revisión de mi idea con IA", "How does the free AI pre-check of a project idea work?", "¿Cómo funciona la revisión gratuita con IA de una idea de proyecto?", CALLS + "/review/", None, False),
    ("data", "Our European projects", "Nuestros proyectos europeos", "Which European projects does Ullswater run and which ones are open to new partners?", "¿Qué proyectos europeos tiene Ullswater y cuáles admiten nuevos socios?", "/projects/", None, True),
    ("data", "Join a consortium", "Unirse a un consorcio", "How can my organisation find partners or join a European consortium?", "¿Cómo puede mi organización encontrar socios o unirse a un consorcio europeo?", CALLS + "/partners/", None, False),
    ("data", "European data spaces", "Espacios de datos europeos", "What is a European data space and how can my company take part in one?", "¿Qué es un espacio de datos europeo y cómo puede participar mi empresa?", "https://dataspaces.ullswaterinvestments.com/", None, True),
    ("data", "AI Act &amp; EU data rules", "Reglamento de IA y normas de datos", "What do the AI Act, the GDPR and the EHDS mean for my company?", "¿Qué suponen el Reglamento de IA, el RGPD y el EHDS para mi empresa?", "https://dataspaces.ullswaterinvestments.com/", None, True),
    ("data", "EU funding guides", "Guías de financiación UE", "Which EU funding guide should I read first for my sector?", "¿Qué guía de financiación europea debería leer primero para mi sector?", "/guides/", None, False),
    ("us", "Which service fits me?", "¿Qué servicio me encaja?", "Which Ullswater service fits a company that wants EU funding for the first time?", "¿Qué servicio de Ullswater encaja con una empresa que busca fondos europeos por primera vez?", "/eu-fund-matching/", None, True),
    ("us", "Investment readiness &amp; EIF capital", "Preparación para inversión y capital FEI", "How can my company get ready for EIF-backed venture capital and InvestEU?", "¿Cómo puede mi empresa prepararse para el capital riesgo respaldado por el FEI e InvestEU?", "/investment-readiness/", None, False),
    ("us", "EU funding news", "Noticias de financiación", "What are the latest EU funding news?", "¿Cuáles son las últimas noticias de financiación europea y española?", NEWS + "/", NEWS + "/es/", True),
    ("us", "Events &amp; info days", "Eventos y jornadas", "Which info days, brokerage events and webinars are coming up?", "¿Qué jornadas informativas, eventos de brokerage y webinars hay próximamente?", EVENTS + "/", None, False),
    ("us", "Executive courses", "Cursos para directivos", "What does the executive course on EU funding cover?", "¿Qué incluye el curso para directivos sobre financiación europea?", "/courses/", None, False),
]
assert len(TOPICS) == 22 and sum(t[7] for t in TOPICS) == 14


# ---------------------------------------------------------------------------
# Compliance benchmark (Nov 2026): announcement box under the home hero + a highlighted chip (different colour) in the
# hero, which asks the Funding Assistant to explain the benchmark in detail. BENCHMARK_KB is the curated text the
# assistant reads (added to the knowledge base by kb_build.py), so its answer is complete and links to the benchmark site.
BENCHMARK_URL = "https://benchmark.ullswaterinvestments.com/"
BENCHMARK_EMAIL = "benchmark@ullswaterinvestments.com"
BENCHMARK_CHIP = ("Compliance benchmark 2027", "Benchmark de compliance 2027",
                  "What is the regulatory compliance benchmark that Ullswater Investments is preparing, who can take part, "
                  "how and by when, and where is its website?",
                  "¿Qué es el benchmark de cumplimiento normativo que prepara Ullswater Investments, quién puede participar, "
                  "cómo y en qué plazos, y dónde está su web?")
BENCHMARK_KB = f"""Regulatory Compliance Solutions Benchmark · Spain 2027 (Benchmark de Soluciones de Cumplimiento Normativo · España 2027)
Website: {BENCHMARK_URL} (access by invitation: sign in with a work email and receive an access link, no passwords). Contact: {BENCHMARK_EMAIL}.
What it is: Ullswater Investments is building the map of regulatory compliance solutions in Spain, a comparative catalogue of law firms, consultancies, auditors and technology companies that help organisations comply with the GDPR, the AI Act, NIS2, the ENS (Esquema Nacional de Seguridad) and the EU data rules (Data Act, Data Governance Act, European Health Data Space). It is an annual benchmark: the first edition is Spain 2027, followed by 2028, 2029 and so on.
It is not a ranking: no scores, no badges and no seals. Every participant describes its own solution with the same common profile (ficha), and includes what it wants to show about its service. Participants are not scored or ordered.
Free and voluntary: there is no fee to appear, and no prices or turnover are requested.
Scope: 19 regulations grouped in 6 categories: data protection, artificial intelligence, cybersecurity, data spaces, corporate compliance and sector-specific compliance.
Who can take part: law firms, consultancies, auditors and technology companies offering compliance services or solutions with activity in Spain, and also associations, universities, professional associations (colegios profesionales) and public bodies that provide compliance services or solutions, on the same terms. One profile per organisation, written in Spanish.
How to take part: by invitation or by asking at {BENCHMARK_EMAIL}; enter the benchmark website with your work email and fill in the profile. No profile is published without the express validation of its owner, who can withdraw it up to 7 days before publication. Answers to the market-vision block are only used as aggregated, anonymous figures in the market report (no figure is published with fewer than 5 answers).
Calendar: profiles until 31 January 2027; publication in February 2027, with a public market report sent to 50 media outlets in Spain and Europe (the media list is on the benchmark website). Late profiles are assessed case by case.
What participants get: visibility in front of companies, public bodies and the press looking for compliance solutions; their solution presented in the same format as the rest of the market; and the public market report on the state of compliance technology in Spain.
Organiser: Ullswater Investments S.L. (Madrid and Brussels), European funding advisors, organises the benchmark and also takes part with its own solutions (data spaces and the ARGOS compliance agent of Software in a Box), on the same terms as everyone else and identified as the organiser.
En español: Ullswater Investments prepara el Benchmark de Soluciones de Cumplimiento Normativo · España 2027, un catálogo comparativo, gratuito y voluntario (sin ranking, sin sellos, sin precios) de despachos, consultoras, auditores, empresas tecnológicas, asociaciones, universidades, colegios profesionales y entidades públicas que ayudan a cumplir el RGPD, el Reglamento de IA, NIS2, el ENS y la normativa europea de datos: 19 normas en 6 categorías. Una ficha por organización, en español. Fichas hasta el 31 de enero de 2027; publicación en febrero de 2027 y envío del informe a 50 medios. Acceso por invitación en {BENCHMARK_URL} con el email de trabajo; contacto {BENCHMARK_EMAIL}."""


# ---- Service pages by programme (SEO audit Dec 2026, S-09). Text with no dates, budgets or success rates: those change
# or need evidence. Emilio 9 Dec 2026: NDA yes, mixed fees, whole team named. Client cases stay out until he confirms which can be published.
TEAM_MEMBERS = ["Emilio Mulet", "Diego Alejandro Castellanos", "Aaron Escobar", "Alejandro Pascolo", "Hakel Obelmejias",
                "Jose Ramirez", "Jose Reinoza", "Jose Tenorio", "Gianluca Tomasello"]
PROGRAMME_PAGES = {
    "horizon-europe-consultant": {
        "name": "Horizon Europe consultant",
        "title": "Horizon Europe consultant for companies and research centres",
        "seo_title": "Horizon Europe consultant: proposals and consortia | Ullswater",
        "desc": "Horizon Europe consultancy from Madrid and Brussels: we find the right topic, build the consortium and write the proposal with you, up to grant preparation.",
        "lead": ("We help companies, research centres and universities win Horizon Europe funding: we find the topic that fits your project, "
                 "build or join the right consortium and write and review the proposal with you until submission and grant preparation."),
        "does": [("Topic selection", "We read the work programme with you and shortlist the topics where your project and your consortium can score highest."),
                 ("Consortium building", "We look for complementary partners, or for the consortium you can join, and agree roles, work packages and budget split."),
                 ("Proposal writing", "We write the Excellence, Impact and Implementation sections with your technical team, so the proposal says what evaluators look for."),
                 ("Review before submission", "We review the full draft against the evaluation criteria before it is submitted."),
                 ("Submission and grant preparation", "We prepare the Funding & Tenders Portal submission and, if the project is selected, the grant agreement preparation.")],
        "doesnt": ["We do not do your research or your technical work: the science and the innovation are yours.",
                   "We do not guarantee funding: the European Commission decides, after independent evaluation."],
        "who": [("Companies and SMEs", "Industrial partners, technology providers and end users in collaborative projects (RIA and IA)."),
                ("Research centres and universities", "Coordinators and partners who need support with the impact, exploitation and management parts."),
                ("Public bodies and clusters", "Coordination and support actions (CSA), pilots and deployment with public authorities.")],
        "steps": [("Idea", "A first call to understand the project, its maturity and the team."),
                  ("Matching", "Shortlist of topics and an honest view of the fit."),
                  ("Consortium", "Partners, roles, work packages and budget."),
                  ("Writing", "The proposal, written with your team."),
                  ("Review", "Review of the draft against the evaluation criteria."),
                  ("Submission", "Final checks and submission on the Portal."),
                  ("Grant preparation", "If selected, support until the grant is signed.")],
        "faq": [("Is my project idea kept confidential?", "Yes. We sign a confidentiality agreement before we look at your project in detail, and we only share it with possible partners with your consent."),
                ("Do you work for companies or for research centres?", "For both. Many of our projects combine companies, research centres and universities, and we can support the coordinator or a single partner."),
                ("What happens if the proposal is not funded?", "Each proposal receives an Evaluation Summary Report. We read it with you and decide whether to resubmit, to another call or another programme."),
                ("How do you charge?", "With a mixed model: part of the fee covers the preparation work and part depends on the project being funded. We agree it in writing before we start."),
                ("Which part of Horizon Europe do you cover?", "The six clusters of Pillar II, the EU Missions and the related partnerships. For the European Innovation Council see our EIC Accelerator page.")],
        "guides": ["horizon-europe-cluster-1-health", "horizon-europe-cluster-2-culture-society", "horizon-europe-cluster-3-civil-security",
                   "horizon-europe-cluster-4-digital-industry-space", "horizon-europe-cluster-5-climate-energy-mobility", "horizon-europe-cluster-6-food-environment",
                   "eu-missions", "msca-erc-research-infrastructures"],
    },
    "eic-accelerator-consultant": {
        "name": "EIC Accelerator consultant",
        "title": "EIC Accelerator consultant for start-ups and SMEs",
        "seo_title": "EIC Accelerator consultant for start-ups and SMEs | Ullswater",
        "desc": "EIC Accelerator support from Madrid and Brussels: eligibility check, short application, full proposal and pitch, for start-ups and SMEs with breakthrough innovation.",
        "lead": ("We help start-ups and SMEs with breakthrough innovation apply to the European Innovation Council Accelerator, "
                 "which combines a grant with an equity investment, from the first eligibility check to the interview with the jury."),
        "does": [("Eligibility and fit", "We check whether your company, your technology and your stage fit the Accelerator, or whether another EIC or national instrument fits better."),
                 ("Short application", "The short application with its video and pitch deck, written to pass the first evaluation step."),
                 ("Full application", "The full proposal: innovation, market, team, business plan, milestones and the grant and equity request."),
                 ("Interview preparation", "Pitch rehearsals and the questions the jury usually asks."),
                 ("Investor readiness", "Business plan and financial model that a fund, the EIB or the EIC Fund can trust (see Investment Readiness).")],
        "doesnt": ["We do not build your technology or your company: the innovation and the team are yours.",
                   "We do not guarantee funding: the EIC decides, after evaluation and interview."],
        "who": [("Start-ups and SMEs", "Single companies with a high-risk, high-impact innovation and a plan to scale up in Europe."),
                ("Deep-tech spin-offs", "Companies coming from research (for example from EIC Pathfinder or Transition results)."),
                ("Founders preparing a round", "Teams that want to combine EU funding with private investment.")],
        "steps": [("Fit check", "A first call and an honest view of whether the Accelerator is right for you."),
                  ("Short application", "Video, pitch deck and short proposal."),
                  ("Full application", "Business plan, milestones and funding request."),
                  ("Interview", "Pitch preparation and rehearsals."),
                  ("Grant and investment", "If selected, support with the grant agreement and the equity due diligence.")],
        "faq": [("Is my company's information kept confidential?", "Yes. We sign a confidentiality agreement before we review your business plan or your technology."),
                ("Can you tell me quickly if we are eligible?", "Yes. A first call is usually enough to tell you whether the Accelerator fits, or which other EIC or national instrument does."),
                ("What happens if we are not selected?", "The EIC sends the evaluators' feedback. We review it with you and decide whether to resubmit or to go for another instrument."),
                ("How do you charge?", "With a mixed model: part of the fee covers the preparation work and part depends on the project being funded. We agree it in writing before we start."),
                ("Do you also help with the equity part?", "Yes, through our Investment Readiness service: business plan, financial model and preparation for investor due diligence.")],
        "guides": ["european-innovation-council-eic"],
    },
}

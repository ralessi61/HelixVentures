"""Shared business tools and reproducible mock startup knowledge base.

Provides a  mock dataset for 3 realistic early-stage startups so the due diligence pipeline runs end-to-end without external API dependencies.
Supports switch to true Tavily search via ``USE_REAL_TAVILY=true``.
"""

import json
import os
from typing import Any

from helix_ventures.logging_config import get_logger

log = get_logger("tools")

MOCK_STARTUP_KB: dict[str, dict[str, Any]] = {
    "neurospark": {
        "name": "NeuroSpark",
        "url": "https://neurospark.example.com",
        "profile": {
            "founded_year": 2023,
            "headquarters": "Zurich, Switzerland / Beverly Hills, CA",
            "sector": "AI Clinical Neuro-Diagnostics & Non-Invasive BCI SaaS",
            "stage": "Late Seed / Series A Candidate",
            "employee_count": 16,
            "product_summary": (
                "Cloud-connected non-invasive EEG analytics platform powered by a foundation model that assists hospital neurologists in early epilepsy seizure detection and neurodegenerative screening."
            ),
            "declared_tech_stack": [
                "PyTorch",
                "ONNX Runtime",
                "Python / FastAPI",
                "AWS HIPAA-compliant Kubernetes",
                "PostgreSQL + TimescaleDB",
            ],
            "competitors": ["Brainbell", "Beacon Biosignals", "Brainomix"],
            "sources": [
                "https://neurospark.example.com/product",
                "https://neurospark.example.com/clinical-whitepaper",
            ],
        },
        "market": {
            "tam_usd": "$6.4B (global AI neuro-diagnostics & EEG analytics, 19.5% CAGR)",
            "sam_usd": "$1.8B (US and EU hospital neurology networks)",
            "som_usd": "$95M (5-year addressable share across tier-1/tier-2 clinics)",
            "tailwinds": [
                "Acute shortage of board-certified neurologists across US and EU hospitals.",
                "Growing hospital reimbursement codes for continuous EEG monitoring.",
                "Rapid clinical adoption of AI triage tools reducing diagnostic turnaround by 60%.",
            ],
            "competitors": [
                {
                    "name": "Brainbell",
                    "positioning": "Point-of-care rapid EEG hardware + cloud triage (publicly listed leader).",
                },
                {
                    "name": "Beacon Biosignals",
                    "positioning": "EEG biomarker platform focused primarily on pharma clinical trials.",
                },
                {
                    "name": "Brainomix",
                    "positioning": "AI stroke imaging software expanding into broader neurology workflows.",
                },
            ],
            "go_to_market": (
                "Direct enterprise hospital sales with 6-month clinical validation pilots "
                "converting to annual per-bed SaaS licenses; average procurement cycle 9-14 months."
            ),
            "key_risks": [
                "Long hospital procurement cycles (9-14 months) slow enterprise revenue ramp.",
                "Pending FDA Class II 510(k) clearance required for full US clinical deployment.",
            ],
            "sources": [
                "https://marketresearch.example.com/neuro-ai-2026",
                "https://neurospark.example.com/press/hospital-pilots",
            ],
        },
        "tech": {
            "architecture": (
                "Edge-cloud hybrid: lightweight ONNX pre-processing gateway at hospital sites "
                "streaming encrypted EEG epochs to GPU inference clusters running a 420M-parameter "
                "transformer encoder trained on 140,000 anonymized clinical recordings."
            ),
            "ip_and_moat": (
                "Two provisional patents on artifact-resilient EEG tokenization and exclusive "
                "data-sharing agreements with 4 European university hospitals."
            ),
            "security_and_compliance": (
                "ISO 27001 certified, GDPR & HIPAA compliant pipeline, end-to-end TLS 1.3; "
                "CE Mark Class IIa obtained, FDA 510(k) submission under review."
            ),
            "scalability_notes": (
                "High GPU inference cost per continuous 24h patient stream currently compresses "
                "cloud margins; model quantization roadmap targeted for Q3."
            ),
            "key_risks": [
                "gpu_inference_cost: Heavy GPU inference spend degrades unit margins at scale.",
                "fda_clearance_delay: Potential 6-9 month delay in FDA 510(k) approval.",
            ],
            "sources": [
                "https://neurospark.example.com/architecture",
                "https://medtechreview.example.com/neurospark-audit",
            ],
        },
        "team": {
            "founders": [
                {
                    "name": "Dr. Elena Conti",
                    "role": "CEO & Co-Founder",
                    "background": (
                        "PhD in Computational Neuroscience (ETH Zurich); 6 years as Digital "
                        "Health Product Lead at Roche Diagnostics."
                    ),
                },
                {
                    "name": "Dr. Bruce Banner",
                    "role": "CTO & Co-Founder",
                    "background": (
                        "Former Staff ML Engineer at Google DeepMind; 12 publications in NeurIPS "
                        "and Nature Biomedical Engineering on biosignal transformers."
                    ),
                },
            ],
            "key_leadership": [
                "Freia Lindholm (VP Clinical Ops — previously led two successful FDA 510(k) clearances)."
            ],
            "founder_market_fit": (
                "Strong scientific and regulatory credibility combining ETH clinical neuroscience "
                "with frontier ML engineering."
            ),
            "hiring_gaps": [
                "No VP of Enterprise Healthcare Sales in the US yet.",
                "Needs dedicated MLOps engineer for GPU cost optimization.",
            ],
            "key_risks": [
                "missing_enterprise_sales_lead: Commercial scaling in US hospitals depends on hiring senior sales leadership."
            ],
            "sources": [
                "https://neurospark.example.com/team",
                "https://foundersdb.example.com/neurospark",
            ],
        },
        "financials": {
            "funding_history": [
                {
                    "round": "Seed",
                    "date": "2024-05",
                    "amount_usd": 3_200_000,
                    "lead_investor": "AlpineBio Ventures",
                }
            ],
            "arr_usd": 1_150_000,
            "yoy_growth_pct": 165,
            "active_customers": "14 hospital contracts and paid clinical pilots",
            "monthly_burn_usd": 185_000,
            "cash_on_hand_usd": 2_600_000,
            "runway_months": 14.0,
            "gross_margin_pct": 71.0,
            "cac_usd": 48_000,
            "ltv_usd": 260_000,
            "ltv_cac_ratio": 5.4,
            "net_revenue_retention_pct": 118,
            "key_risks": [
                "gpu_inference_cost: Cloud GPU costs keep gross margin at 71% vs 80% SaaS benchmark.",
                "runway_pressure: 14-month runway requires Series A close within 9 months.",
            ],
            "sources": [
                "https://vcdata.example.com/neurospark-seed",
                "https://neurospark.example.com/investor-update-q4",
            ],
        },
    },
    "gridpulse ai": {
        "name": "GridPulse AI",
        "url": "https://gridpulse.example.com",
        "profile": {
            "founded_year": 2024,
            "headquarters": "Munich, Germany",
            "sector": "Industrial Energy Forecasting & Microgrid Optimization SaaS",
            "stage": "Early Seed",
            "employee_count": 9,
            "product_summary": (
                "Real-time load forecasting and battery dispatch optimization SaaS for "
                "European industrial parks, commercial solar operators, and mid-tier utilities."
            ),
            "declared_tech_stack": [
                "Python / FastAPI",
                "LightGBM & Temporal Fusion Transformer",
                "TimescaleDB",
                "Kubernetes on AWS eu-central-1",
                "Modbus / OCPP edge adapters",
            ],
            "competitors": ["AutoGrid (Uplight)", "Stem", "GridBeyond"],
            "sources": [
                "https://gridpulse.example.com/platform",
                "https://cleantechnews.example.com/gridpulse-launch",
            ],
        },
        "market": {
            "tam_usd": "$9.8B (global smart-grid & DER optimization software, 16.2% CAGR)",
            "sam_usd": "$2.3B (DACH and EU commercial & industrial microgrids)",
            "som_usd": "$120M (5-year target across mid-size industrial parks in Germany, Austria, Italy)",
            "tailwinds": [
                "EU Fit-for-55 mandates and volatile intraday electricity prices drive battery ROI.",
                "Rapid industrial solar + BESS installations creating demand for automated dispatch.",
            ],
            "competitors": [
                {
                    "name": "AutoGrid (Uplight)",
                    "positioning": "Enterprise utility VPP leader, heavy implementation footprint.",
                },
                {
                    "name": "Stem",
                    "positioning": "Hardware-bundled Athena AI storage platform strong in North America.",
                },
                {
                    "name": "GridBeyond",
                    "positioning": "UK/EU demand-response aggregator targeting heavy industrial sites.",
                },
            ],
            "go_to_market": (
                "Channel partnerships with battery integrators plus direct industrial park sales; "
                "3-month paid POCs converting to annual SaaS + 10% energy-savings revenue share."
            ),
            "key_risks": [
                "Crowded European energy-management space with well-capitalized incumbents."
            ],
            "sources": [
                "https://energyanalytics.example.com/eu-microgrid-2026",
                "https://gridpulse.example.com/case-studies",
            ],
        },
        "tech": {
            "architecture": (
                "Cloud forecasting API backed by TimescaleDB ingesting 15-minute telemetry from "
                "industrial Modbus/OCPP gateways, running gradient-boosted and TFT models for "
                "24h price/load optimization."
            ),
            "ip_and_moat": (
                "No patents filed; differentiation relies mainly on fast Modbus/OCPP integration "
                "templates rather than proprietary algorithms."
            ),
            "security_and_compliance": (
                "Basic AWS VPC isolation and encrypted MQTT telemetry; ISO 27001 and NIS2 "
                "compliance still in progress."
            ),
            "scalability_notes": (
                "Lean CPU-based inference scales cheaply, but single-region AWS lock-in and lack "
                "of certified OT cybersecurity controls limit Tier-1 utility adoption."
            ),
            "key_risks": [
                "thin_tech_moat: Standard open-source forecasting models are easily replicated.",
                "ot_security_gap: Missing NIS2 / ISO 27001 certification for critical energy infrastructure.",
            ],
            "sources": [
                "https://gridpulse.example.com/docs/architecture",
                "https://energytech.example.com/gridpulse-review",
            ],
        },
        "team": {
            "founders": [
                {
                    "name": "Lukas Weber",
                    "role": "CEO & Co-Founder",
                    "background": (
                        "8 years in Business Development at Siemens Energy managing DACH "
                        "industrial grid accounts."
                    ),
                },
                {
                    "name": "Daniela Foltescu",
                    "role": "CTO & Co-Founder",
                    "background": (
                        "Researcher at Niels Bohr Institutet (Autobidder telemetry "
                        "and dispatch pipelines)."
                    ),
                },
            ],
            "key_leadership": ["7 full-stack and data engineers in Munich."],
            "founder_market_fit": (
                "Strong domain networks in DACH energy markets and hands-on battery software experience."
            ),
            "hiring_gaps": [
                "No dedicated OT Cybersecurity / NIS2 compliance lead.",
                "Needs dedicated customer success engineer for multi-site rollouts.",
            ],
            "key_risks": [
                "ot_security_gap: Small 9-person team lacks dedicated industrial cybersecurity expertise."
            ],
            "sources": [
                "https://gridpulse.example.com/about",
                "https://foundersdb.example.com/gridpulse",
            ],
        },
        "financials": {
            "funding_history": [
                {
                    "round": "Pre-Seed",
                    "date": "2024-03",
                    "amount_usd": 1_800_000,
                    "lead_investor": "ClimateTech Angels DACH",
                }
            ],
            "arr_usd": 620_000,
            "yoy_growth_pct": 210,
            "active_customers": "6 industrial customers (top 2 accounts represent 58% of ARR)",
            "monthly_burn_usd": 95_000,
            "cash_on_hand_usd": 1_350_000,
            "runway_months": 14.2,
            "gross_margin_pct": 78.0,
            "cac_usd": 22_000,
            "ltv_usd": 135_000,
            "ltv_cac_ratio": 6.1,
            "net_revenue_retention_pct": 112,
            "key_risks": [
                "customer_concentration: Top 2 customers generate 58% of total ARR.",
                "early_revenue_base: Revenue-share portion fluctuates with seasonal electricity spreads.",
            ],
            "sources": [
                "https://vcdata.example.com/gridpulse-preseed",
                "https://gridpulse.example.com/metrics-2026",
            ],
        },
    },
    "aegiscloud": {
        "name": "AegisCloud",
        "url": "https://aegiscloud.example.com",
        "profile": {
            "founded_year": 2022,
            "headquarters": "Palo Alto, CA",
            "sector": "Runtime Cloud Security & AI-Agent Governance",
            "stage": "Late Seed / Bridge Risk",
            "employee_count": 24,
            "product_summary": (
                "Low-overhead eBPF runtime policy enforcement and zero-trust governance layer "
                "monitoring enterprise cloud workloads, APIs, and autonomous AI-agent tool calls."
            ),
            "declared_tech_stack": [
                "Rust (eBPF kernel sensor)",
                "Go (control plane)",
                "TypeScript / React (policy console)",
                "ClickHouse + Kafka",
                "OpenTelemetry / MCP protocol inspector",
            ],
            "competitors": ["Wiz", "CrowdStrike", "Lakera", "Palo Alto Networks"],
            "sources": [
                "https://aegiscloud.example.com/product",
                "https://cybersecweekly.example.com/aegiscloud-ebpf",
            ],
        },
        "market": {
            "tam_usd": "$14.2B (cloud runtime security & AI governance, 24.0% CAGR)",
            "sam_usd": "$3.1B (mid-market and enterprise FinServ/SaaS in UK, EU, US)",
            "som_usd": "$180M (5-year addressable share in regulated enterprise AI security)",
            "tailwinds": [
                "Rapid enterprise rollout of autonomous AI agents creates urgent tool-call governance demand.",
                "EU AI Act and DORA compliance push CISOs toward runtime auditability.",
            ],
            "competitors": [
                {
                    "name": "Wiz",
                    "positioning": "Dominant CNAPP platform rapidly expanding into AI-SPM.",
                },
                {
                    "name": "CrowdStrike",
                    "positioning": "Enterprise endpoint & cloud runtime giant with massive distribution.",
                },
                {
                    "name": "Lakera",
                    "positioning": "Specialized LLM guardrail vendor focused on prompt/runtime defense.",
                },
            ],
            "go_to_market": (
                "Enterprise CISO direct sales + AWS Marketplace private offers; strong enterprise "
                "ACVs ($85K average) but expensive field sales team."
            ),
            "key_risks": [
                "intense_incumbent_competition: Wiz and CrowdStrike bundle adjacent runtime modules at lower marginal price."
            ],
            "sources": [
                "https://gartner-like.example.com/cloud-ai-security-2026",
                "https://aegiscloud.example.com/customers",
            ],
        },
        "tech": {
            "architecture": (
                "Rust-based Linux eBPF sensor adding <1.5% CPU overhead paired with a Go policy "
                "engine and an MCP/HTTP proxy inspecting agent tool invocations in real time."
            ),
            "ip_and_moat": (
                "One granted UK/US patent on deterministic eBPF policy-graph evaluation; deep "
                "kernel-level engineering creates a genuine technical barrier."
            ),
            "security_and_compliance": (
                "SOC 2 Type II and ISO 27001 certified; supports air-gapped VPC deployment for banks."
            ),
            "scalability_notes": (
                "Proven at >50,000 events/sec per cluster; onboarding multi-cloud legacy Kubernetes "
                "clusters still requires 3-4 weeks of solutions-engineering support."
            ),
            "key_risks": [
                "deployment_complexity: High solutions-engineering overhead per new enterprise logo.",
                "intense_incumbent_competition: Platform consolidation pressure from Wiz/CrowdStrike.",
            ],
            "sources": [
                "https://aegiscloud.example.com/whitepaper-ebpf",
                "https://secbenchmark.example.com/aegiscloud-2026",
            ],
        },
        "team": {
            "founders": [
                {
                    "name": "Anthony Stark",
                    "role": "CEO & Co-Founder",
                    "background": (
                        "Second-time founder; previously co-founded a DevSecOps startup acquired "
                        "for $42M in 2021."
                    ),
                },
                {
                    "name": "Hannah Berg",
                    "role": "CTO & Co-Founder",
                    "background": (
                        "Former Principal Security Engineer at Cloudflare working on eBPF packet "
                        "filtering and zero-trust proxies."
                    ),
                },
            ],
            "key_leadership": [
                "Experienced 24-person team including VP Engineering and 4 enterprise account executives."
            ],
            "founder_market_fit": (
                "Exceptional execution pedigree with prior cybersecurity exit and deep kernel expertise."
            ),
            "hiring_gaps": [
                "No immediate leadership gaps, though current headcount (24) is heavy relative to ARR."
            ],
            "key_risks": [
                "headcount_overhang: 24 FTEs create high fixed payroll burn ahead of Series A."
            ],
            "sources": [
                "https://aegiscloud.example.com/company",
                "https://foundersdb.example.com/aegiscloud",
            ],
        },
        "financials": {
            "funding_history": [
                {
                    "round": "Seed",
                    "date": "2023-09",
                    "amount_usd": 6_500_000,
                    "lead_investor": "NorthBridge VC",
                }
            ],
            "arr_usd": 2_400_000,
            "yoy_growth_pct": 90,
            "active_customers": "28 enterprise logos (average ACV $85K)",
            "monthly_burn_usd": 410_000,
            "cash_on_hand_usd": 3_100_000,
            "runway_months": 7.5,
            "gross_margin_pct": 82.0,
            "cac_usd": 78_000,
            "ltv_usd": 310_000,
            "ltv_cac_ratio": 4.0,
            "net_revenue_retention_pct": 124,
            "key_risks": [
                "short_runway_risk: Only 7.5 months of cash runway at $410K monthly burn.",
                "cac_payback_stretch: 18-month CAC payback limits capital efficiency.",
            ],
            "sources": [
                "https://vcdata.example.com/aegiscloud-seed",
                "https://aegiscloud.example.com/board-summary-2026",
            ],
        },
    },
}


def tavily_search_api_call(query: str, max_results: int = 4) -> list[dict[str, str]]:
    """Call Tavily's endpoint and return result titles, URLs, and content."""
    from urllib.request import Request, urlopen

    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        raise RuntimeError("TAVILY_API_KEY is required when USE_REAL_TAVILY=true")

    request = Request(
        "https://api.tavily.com/search",
        data=json.dumps(
            {"api_key": api_key, "query": query, "max_results": max_results}
        ).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=30) as response:
        payload = json.load(response)

    return [
        {
            "title": str(result.get("title", "")),
            "url": str(result.get("url", "")),
            "content": str(result.get("content", "")),
        }
        for result in payload.get("results", [])[:max_results]
    ]


# glossary: moat = defensible competitive advantage;
# arr = Annual Recurring Revenue (earns from contracts), burn = monthly cash spend, runway = cash/burn (months for finish cash),
# cac = Customer Acquisition Cost (average marketing cost for new cust), ltv = Customer Lifetime Value (total from cust).
# market: tam measures total market size, sam measures serviceable market size, som measures obtainable market share; gtm = go-to-market strategy
_SECTION_KEYWORDS: dict[str, tuple[str, ...]] = {
    "market": (
        "market",
        "tam",
        "sam",
        "som",
        "competitor",
        "industry",
        "gtm",
        "sales",
    ),
    "tech": (
        "tech",
        "stack",
        "architecture",
        "patent",
        "moat",
        "security",
        "gpu",
        "intellectual property",
    ),
    "team": (
        "team",
        "founder",
        "ceo",
        "cto",
        "leadership",
        "hiring",
        "background",
    ),
    "financials": (
        "financial",
        "arr",
        "revenue",
        "burn",
        "runway",
        "funding",
        "seed",
        "cac",
        "ltv",
        "margin",
    ),
    "profile": (
        "profile",
        "overview",
        "company",
        "product",
        "sector",
        "founded",
    ),
}


def _find_matching_mock_startup(query_lower: str) -> dict[str, Any] | None:
    """Find the first mock startup referenced by name, key, or first token in the query.

    example complete key("gridpulse ai") or first word ("gridpulse")
    """
    for startup_key, startup_data in MOCK_STARTUP_KB.items():
        first_word = startup_key.split()[0]
        if (
            startup_key in query_lower
            or startup_data["name"].lower() in query_lower
            or first_word in query_lower
        ):
            return startup_data
    return None


def _mock_web_search(query: str, max_results: int = 4) -> list[dict[str, str]]:
    """Return mock search results from the reproducible knowledge base.

    Matches the target startup in ``MOCK_STARTUP_KB``, ranks its sections by
    keyword overlap with ``query``, and returns Tavily-compatible dicts with
    ``title``, ``url``, and ``content``.
    """
    query_lower = query.lower()
    startup_data = _find_matching_mock_startup(query_lower)
    if startup_data is None:
        return [
            {
                "title": "No mock startup match",
                "url": "",
                "content": f"No mock data found in MOCK_STARTUP_KB for query: '{query}'.",
            }
        ]

    # Score each section by how many of its keywords appear in the query.
    scored_sections: list[tuple[int, str]] = []
    for section, keywords in _SECTION_KEYWORDS.items():
        if section not in startup_data:
            continue
        score = sum(1 for kw in keywords if kw in query_lower)
        scored_sections.append((score, section))

    scored_sections.sort(key=lambda pair: pair[0], reverse=True)

    results: list[dict[str, str]] = []
    for _, section in scored_sections[:max_results]:
        section_data = startup_data[section]
        sources = section_data.get("sources", [])
        url = sources[0] if sources else startup_data["url"]
        results.append(
            {
                "title": f"{startup_data['name']} — {section}",
                "url": url,
                "content": json.dumps(section_data, ensure_ascii=False),
            }
        )
    return results  # sam etavily format


def web_search_core(query: str, max_results: int = 4) -> list[dict[str, str]]:
    """Search startup info via live Tavily API or reproducible mock KB."""
    use_real_tavily = os.getenv("USE_REAL_TAVILY", "false").lower() == "true"
    if use_real_tavily:
        try:
            return tavily_search_api_call(query, max_results=max_results)
        except Exception as ex:  # noqa: BLE001
            log.warning("web_search_core.tavily_fallback", query=query, err=str(ex))
    return _mock_web_search(query, max_results=max_results)

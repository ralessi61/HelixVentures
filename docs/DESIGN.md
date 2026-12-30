# Architecture — Helix Ventures Due Diligence MAS

## 1. Objective & Why a Multi-Agent System

**Helix Ventures** evaluates dozens of early-stage startups every month. Manual initial due diligence across **market**, **technology/product**, **founding team**, and **financials** currently takes 2–3 analyst days per startup.

This system automates initial due diligence, using a **collaborative Multi-Agent System (MAS)** rather than a single agent for four reasons:

1. **Domain Specialization**: Four distinct analytical lenses (market sizing, technical architecture audit, founder assessment, unit economics) benefit from focused prompts and strict output schemas instead of one overloaded prompt.
2. **Parallelism**: The four research tracks are independent and I/O-bound (LLM calls + web/MCP lookups). Running them concurrently reduces end-to-end latency from the sum of all four tracks to the duration of the slowest branch plus synthesis.
3. **Least-Privilege Tool Scoping**: Each agent receives only the tools strictly required for its domain, reducing tool-selection errors, prompt noise, and token count.
4. **Fault Isolation & Graceful Degradation**: If one specialized agent fails (e.g., financial data source outage), the remaining branches still complete and the Memo Writer produces an honest partial memo explicitly declaring missing sections.


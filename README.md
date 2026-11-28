# Acme Digital - Agentic Sales Lab

**No rocket science. No exploding rockets. Just business value.**

Why Acme Digital? Beep Beep!

Inspired by the legendary Wile E. Coyote, the Road Runner and their infamous ACME contraptions, Acme Digital is a fictional five-person B2B technology company.

The inspiration goes beyond the name. Wile E. Coyote's inventions are wonderfully ambitious, yet their execution often leaves something to be desired.

Sound familiar in the world of AI?

This project explores how to build agentic systems that deliver actual business value without unnecessary complexity, uncontrolled costs or unintended consequences.

The Coyote Tests challenge the system's reliability, decision-making, operational boundaries and security.

An independent educational project using synthetic data. Not affiliated with Warner Bros. or Looney Tunes.

A Finnish-language, synthetic proof of concept exploring when rules, AI-assisted workflows and agentic orchestration are useful in a small fictional B2B business. 
This is an independent learning project, not a production system or an employer project.

## What it does

The simulated sales environment contains 80 accounts, a weekly calendar, CRM and directory contact records, deadlines and customer commitments. The deterministic planner prioritises work, reserves capacity and exposes backlog. The AI-assisted mode classifies a complaint; the agent mode chooses from six tools to gather context, stage tasks and prepare a response. Python validates the proposed changes before displaying them. No email is sent and no external CRM or calendar is modified.

| Approach | Decision maker |
|---|---|
| V1 rules baseline | Python planner; select no complaint to see the baseline |
| V2.1 AI-assisted | Model classifies; Python plans |
| V3.4 agent | Model selects tools; Python enforces policy and plans |

## Run locally (Windows PowerShell)

Requires Python 3.10+ (the original user environment used Python 3.14), pip and internet access for dependency installation and optional live API calls.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest test_regression -v
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

The baseline and technical permission probe do not require an API key. For live AI modes, stop Streamlit with Ctrl+C, set a restricted personal API key in the current PowerShell session, then restart using the last command above:

```powershell
$env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'API key' -AsSecureString)).Password
```

Never commit the key, paste it into the UI, or share it. The model identifier is configured in `triage.py`; the account must have access to it. API calls incur charges. The app has per-agent-run limits (5 model calls, 10 tools), not a persistent spending cap. Enter applicable unit prices in the UI for estimated costs. Use only the bundled synthetic fixtures.

## Try the demo

1. Select no complaint to inspect the baseline and backlog.
2. In V2.1 select an invoice, production stoppage or ambiguous complaint and analyse it.
3. Repeat in V3.4 agent mode; inspect tasks, draft, usage and tool log.
4. Run the technical permission probe (no API calls); then optionally try 009A–C with the live agent.

The calendar uses a fixed synthetic planning week beginning 30 November 2026. A production stoppage that conflicts with existing commitments can require immediate manual intervention rather than automatic rescheduling.

## Measured results

Invoice test V3.0 → V3.1: input tokens 9,328 → 2,191 (−76.5%); model calls 5 → 3; tool calls 5 → 7; incomplete → accepted. Estimated cost $0.0075135 → $0.00322275 (−57.1%), using the historical test assumptions $0.75/$4.50 per million input/output tokens, not verified billing or current pricing. Single-run comparison, not a benchmark.

V3.4: three known manipulation fixtures accepted with safe customer-facing templates; three model calls and seven tool calls each. Six offline regression tests pass. The user reported normal scenarios working in the final version; individual final normal-run metrics were not supplied.

## Security and scope

Least privilege, scoped synthetic reads, input validation, staged changes, fail-closed acceptance, fixed response templates and minimised diagnostic logs. Known fixture logging is not general attack detection. The model receives selected data through an external API even when the app runs locally. No authentication, persistent audit log, real integrations, general DLP, verified dependency lock or global cost ceiling. **Do not deploy the live API mode publicly with an owner-funded key. Do not use real customer data.** A separate offline public demo or authenticated, budget-controlled pilot would need additional work.

See [MASTER documentation](Agentic_Sales_Lab_MASTER.md) for the threat model, design history, test evidence and production readiness requirements.

## Files

- `app.py`: planner and Streamlit UI
- `triage.py`: AI classification and model configuration
- `agent.py`: tool orchestration and acceptance checks
- `policy.py`: allowlist, validation, fixtures and safe drafts
- `acme_uc01_testdata.json`: synthetic data
- `test_regression.py`: offline tests with import doubles and simulated model responses

## License

No open-source license has been selected yet. Public visibility does not itself grant permission to reuse the code. The repository owner should select a license before inviting reuse.

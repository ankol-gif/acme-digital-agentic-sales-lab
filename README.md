# ACME DIGITAL - Agentic Sales Lab

**No rocket science. No exploding rockets. Just business value.**

[▶ Watch the interactive guided demo — The Cinematic Edition](https://ankol-gif.github.io/acme-digital-agentic-sales-lab/)

No installation. No API key. Just press play.

## Why Acme Digital? Beep Beep!

Inspired by the legendary Wile E. Coyote, the Road Runner and their infamous ACME contraptions, Acme Digital is a fictional five-person B2B technology company.

The inspiration goes beyond the name. Wile E. Coyote's inventions are wonderfully ambitious, yet their execution often leaves something to be desired.

Sound familiar in the world of AI?

This project explores how to build agentic systems that deliver actual business value without unnecessary complexity, uncontrolled costs or unintended consequences.

## One saturday. Two challenges.

This independent learning project started with two fundamental questions:

- When is traditional automation enough, when does AI add value, and when do we actually need an agent?
- How can we make a complex technical concept understandable to a non-technical audience?

The result is two complementary implementations: **The Agentic Sales Lab** and **The Cinematic Edition**.

---

## 01 — The Agentic Sales Lab

### The business challenge

Imagine a small B2B technology company with five employees, one salesperson and 80 companies to keep track of.

Customer commitments, open opportunities, deadlines, meetings and unexpected complaints compete for limited time and resources.

How could technology help the salesperson manage these competing priorities without losing customer commitments or creating additional work?

### Three approaches to the same problem

| Approach | Decision-making |
|---|---|
| V1 — Traditional automation | Python follows predefined business rules. |
| V2.1 — AI-assisted workflow | AI interprets the complaint. Python executes the predefined workflow. |
| V3.4 — Agentic orchestration | AI selects the tools needed to achieve a goal. Python enforces policy and validates the proposed actions. |

The agent can select from six tools to gather customer information, review workload, check commitments and capacity, propose tasks and prepare a customer response.

The agent chooses how to achieve the goal. The software enforces the rules.

### The Coyote Tests

Every ambitious ACME invention deserves a safety test.

The Coyote Tests explore operational reliability, decision-making, customer commitments, authorisation boundaries and known prompt manipulation scenarios.

The implementation includes:

- Least-privilege tool access
- Scoped data retrieval
- Input validation
- Staged changes and fail-closed acceptance
- Protected customer commitments
- Human approval boundaries
- Model and tool call limits
- Token consumption and estimated API cost tracking

No emails are sent. No external CRM or calendar is modified.

### Measured results

Optimising the agent's orchestration produced the following results in an invoice complaint test:

| Metric | V3.0 | V3.1 |
|---|---:|---:|
| Input tokens | 9,328 | 2,191 |
| Model calls | 5 | 3 |
| Tool calls | 5 | 7 |
| Estimated API cost | $0.00751 | $0.00322 |
| Outcome | Incomplete | Accepted |

**76.5% fewer input tokens. 57.1% lower estimated API cost.**

More tool calls did not mean higher costs. Better orchestration mattered more.

These figures represent a single-run comparison, not a general benchmark. Costs are estimates based on historical test assumptions, not verified billing or current API pricing.

The final V3.4 implementation also passed six offline regression tests and successfully handled three known manipulation fixtures using safe customer-facing response templates.

---

## 02 — The Cinematic Edition

[▶ Launch the interactive multimedia experience](https://ankol-gif.github.io/acme-digital-agentic-sales-lab/)

Building the technology was one challenge.

Making it understandable was another.

Rather than presenting a technical application and expecting the audience to understand what happens behind the scenes, a second development project emerged: an interactive, narrated multimedia experience.

### The creative concept

What might a technology company in 2026 look like through the eyes of a 1950s illustrator?

The Cinematic Edition combines a retrofuturistic visual identity, British English synthetic narration featuring Alfie, subtle humour and seven synchronised storytelling scenes.

### The implementation

The presentation evolved from a Streamlit-based guided demonstration into a standalone, responsive HTML application.

It features:

- Original AI-generated visual assets
- English narration with Finnish-language interface content
- Audio-driven scene synchronisation
- Animated agent tool orchestration
- Visual security testing
- Interactive playback and navigation
- Responsive layout and fullscreen presentation
- GitHub Pages deployment

The narration was produced using Microsoft Clipchamp. The presentation was implemented using HTML, CSS and JavaScript.

The public experience uses synthetic data, scripted model responses and results generated by the underlying Python implementation.

**No live API calls. No API costs. No installation required.**

The technical implementation demonstrates how agentic orchestration works. The Cinematic Edition demonstrates how to communicate it.

---

## Technology stack

| Component | Technology |
|---|---|
| Application logic | Python |
| Technical interface | Streamlit |
| Live AI experiments | OpenAI API |
| Synthetic business data | JSON |
| Policy enforcement | Python |
| Regression testing | Python unittest |
| Multimedia presentation | HTML, CSS, JavaScript |
| Synthetic narration | Microsoft Clipchamp |
| Public presentation hosting | GitHub Pages |

## Run the technical lab locally

Requires Python 3.10+ and pip. The original development environment used Python 3.14 on Windows.

```powershell
python -m venv .venv

.\.venv\Scripts\python.exe -m pip install -r requirements.txt

.\.venv\Scripts\python.exe -m unittest test_regression -v

.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

The rules-based baseline and technical permission probe do not require an API key.

For optional live AI experiments, stop Streamlit with Ctrl+C, configure a restricted personal API key in the current PowerShell session and restart the application.

```powershell
$env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'API key' -AsSecureString)).Password
```

Never commit or share your API key.

Live API calls incur charges. The application enforces per-agent-run limits of five model calls and ten tool calls, but does not implement a persistent spending cap.

The model identifier is configured in `triage.py`. Applicable API unit prices can be entered in the application for estimated cost calculations.

## Repository structure

| File | Purpose |
|---|---|
| `app.py` | Deterministic planner and Streamlit interface |
| `triage.py` | AI classification and model configuration |
| `agent.py` | Agent tool orchestration and acceptance checks |
| `policy.py` | Permissions, validation, security fixtures and safe drafts |
| `acme_uc01_testdata.json` | Synthetic business environment |
| `test_regression.py` | Offline regression tests |
| `docs/index.html` | The Cinematic Edition |
| `Agentic_Sales_Lab_MASTER.md` | Technical documentation and development history |

## Security and limitations

This is an educational proof of concept, not a production-ready system.

The live AI implementation sends selected synthetic data to an external API. It does not include authentication, persistent audit logging, real business integrations, general-purpose data loss prevention, a verified dependency lock or a global spending ceiling.

Known manipulation fixtures are not evidence of comprehensive attack detection.

The calendar uses a fixed synthetic planning week beginning 30 November 2026. A production stoppage that conflicts with existing customer commitments may require immediate human intervention.

**Do not use real customer data or publicly deploy the live API mode with an owner-funded API key.**

The publicly hosted Cinematic Edition is separate from the live API implementation.

See the [MASTER documentation](https://github.com/ankol-gif/acme-digital-agentic-sales-lab/blob/main/Agentic_Sales_Lab_MASTER.md) for the threat model, design decisions, test evidence and production readiness requirements.

## Project scope and independence

Acme Digital is a fictional company. All business data is synthetic.

This is an independent personal learning project, developed with AI-assisted coding, creative design and iterative human testing. It is not an employer project and is not affiliated with Warner Bros. or Looney Tunes.

No open-source license has been selected. Public repository visibility does not itself grant permission to reuse the code.

---

## The takeaway

Not every business problem needs AI.

Not every AI workflow needs an agent.

And not every technical innovation delivers business value simply because it works.

The challenge is understanding the problem, choosing the appropriate technology, designing the operational boundaries and making the solution understandable to the people who will use it.

**No rocket science. No exploding rockets. Just business value.**

**Beep Beep!**

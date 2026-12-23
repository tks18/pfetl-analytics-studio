<p align="center">
  <img src="https://raw.githubusercontent.com/tks18/pfetl-analytics-studio/refs/heads/master/src/pfetl_analytics_studio/ui/assets/logo.png" width="145" alt="PFETL Analytics Studio logo">
</p>

<h1 align="center">PFETL Analytics Studio</h1>

<p align="center">
  <strong>Your financial data already did the math. Studio makes it talk.</strong>
</p>

<p align="center">
  A local-first, read-only financial decision cockpit for
  <a href="https://github.com/tks18/personal-finance-etl">Personal Finance ETL</a>.
  Net worth, cash flow, investments, tax, FIRE, evidence, operations, reports and drill-downs,
  all on your machine.
</p>

<p align="center">
  <a href="https://pypi.org/project/pfetl-analytics-studio/"><img src="https://img.shields.io/pypi/v/pfetl-analytics-studio?label=PyPI" alt="PyPI"></a>
  <img src="https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <a href="https://www.gnu.org/licenses/gpl-3.0"><img src="https://img.shields.io/badge/License-GPL--3.0-blue.svg" alt="GPL-3.0-or-later"></a>
  <img src="https://img.shields.io/badge/UI-NiceGUI-5898D4" alt="NiceGUI">
  <img src="https://img.shields.io/badge/Charts-Plotly-3F4F75?logo=plotly&logoColor=white" alt="Plotly">
  <img src="https://img.shields.io/badge/Warehouse-DuckDB-FFF000?logo=duckdb&logoColor=000" alt="DuckDB">
  <img src="https://img.shields.io/badge/Data-Local--First-success" alt="Local First">
</p>

---

## So... what is this? 👀

PFETL Analytics Studio is the visual and analytical companion to **PFETL Core**.

> **Upstream requirement:** Studio validates **published-run provenance** and requires a warehouse freshly published by **PFETL Core 13.0.3 or later**. Warehouses from earlier Core releases must be refreshed before financial views and reports will open (Operations diagnostics remain accessible).

PFETL Core does the serious backend work: ingestion, normalization, reconciliation, portfolio accounting, FIFO lots, XIRR, tax classification, wealth analytics, FIRE simulation, lineage and operational control.

Studio takes those outputs and turns them into something you can actually _read as a financial story_.

Not just:

> Here are 47 metrics. Good luck. 🫡

But:

> Where do I stand?  
> What happened this period?  
> Where did the money go?  
> What actually moved my wealth?  
> Is the portfolio doing its job?  
> What tax exposure is building?  
> How far am I from FI?  
> Can I trust the underlying run and evidence?

That is the product.

---

## The philosophy

Studio is deliberately opinionated about a few things.

### 🏠 Local first

Your financial data stays on your machine.

Studio reads the local PFETL warehouse, Control Plane, configuration and evidence. It does not need a cloud analytics backend to show you your own numbers.

### 🔒 Read only by design

Studio is an analytical consumer, not a second finance engine.

It does **not** rewrite PFETL Core data or independently recalculate Core's financial truth.

### 🧠 Narrative before dashboard clutter

The UI is organized around questions and financial flow, not around how tables happen to be shaped in the warehouse.

KPIs, charts and drill-downs are sequenced to tell a story.

### 🔎 Drill when you need proof

Headline → explanation → detail → transaction/evidence.

Pretty charts are nice. Being able to prove where the number came from is nicer.

### 📦 Generic BI? Not really.

Studio is intentionally purpose-built around PFETL.

It knows about financial years, portfolios, tax lots, FI coverage, run provenance, saved analyses, report templates and PFETL's own analytical surfaces.

That tight coupling is the feature.

---

# The PFETL split

```mermaid
flowchart LR
    subgraph CORE["PFETL Core — Financial Truth"]
        INGEST["Statements & Sources"]
        ENGINE["Reconciliation / Tax / Quant / FIRE"]
        WH[("DuckDB Warehouse")]
        CP[("Control Plane SQLite")]
        CFG["Settings + FinancialRules"]
        EVID["Forensic / Evidence Outputs"]

        INGEST --> ENGINE
        ENGINE --> WH
        ENGINE --> CP
        ENGINE --> EVID
    end

    subgraph STUDIO["Analytics Studio — Read-Only Interpretation"]
        UI["Narrative Workspaces"]
        EXP["Explorer + Read-Only SQL"]
        OPS["Operations + Forensics"]
        REP["Report Engine"]
    end

    subgraph OUT["Your Outputs"]
        PDF["PDF / PPTX"]
        DATA["XLSX / CSV"]
        IMG["PNG / SVG"]
    end

    WH --> UI
    CP --> UI
    CFG --> UI
    EVID --> OPS
    UI --> EXP
    UI --> REP
    REP --> PDF
    REP --> DATA
    REP --> IMG
```

Studio can read:

| PFETL surface                | What Studio uses it for                                              |
| ---------------------------- | -------------------------------------------------------------------- |
| `Personal_Finance_DB.duckdb` | Gold/Silver analytical datasets                                      |
| Control Plane SQLite         | Runs, sync health, artifacts, providers, failures, retained payloads |
| `Settings.toml`              | Active profile and runtime paths                                     |
| `FinancialRules.toml`        | Budget, tax and FIRE rule context                                    |
| Forensic JSONL               | Run-stage timing, diagnostics and worker activity                    |

Studio-owned state such as saved views, custom report definitions, recent profiles and report history lives in a **separate local SQLite database**.

Core remains untouched.

---

# Nine workspaces, one financial story

## 🧭 Overview

The landing cockpit.

The page starts with the three things you probably care about first:

**Where you stand**

- Market Net Worth
- Investment Portfolio
- FI Progress

**What happened**

- Income
- Spending
- Net Cash Flow

**What you converted**

- Savings Rate
- Net Investment Flow
- Indicative Tax Exposure

Then it opens up into performance, resilience, liquidity, currency exposure, wealth attribution, money flow, asset composition and data health.

Instead of one endless KPI strip, the page moves from **position → activity → conversion → explanation**.

---

## 🏡 Household

Your household economy, not merely a transaction list.

Four tabs cover:

### Income

Trend → composition → resilience → destination.

See active/passive income, category concentration, account mix, deductions, passive-income coverage and transaction evidence.

### Spending

Trend → structure → concentration → funding.

Understand core vs lifestyle spending, real vs nominal movement, category concentration, account mix, timing patterns and exactly which transactions created the result.

A Pareto view helps answer the brutally useful question:

> Which few categories explain most of my spending?

### Budget & Cash Flow

Plan → actual → cash movement → runway.

Targets and actuals are shown as direct comparisons, followed by budget variance, cash-flow bridges, transfer flows and emergency-fund context.

### Transactions

A searchable Silver-level ledger with detailed field inspection and streaming CSV export.

Because sometimes the correct analytical technique is simply:

> Show me the row. 😂

---

## 💰 Wealth

Your personal balance sheet with a memory.

Studio tracks:

- Market vs Book Net Worth
- Assets and liabilities
- Liquid vs illiquid wealth
- Savings-driven vs market-driven growth
- Asset-group composition
- Drawdowns
- Currency exposure
- Foreign P&L
- Book-to-market valuation gaps
- Asset-level history

The narrative is:

> **Wealth Position → Financial Flexibility → Exposure**

Dumbbell comparisons make book-vs-market and contributed-savings-vs-current-value differences visible without making you subtract two bars in your head.

---

## 📈 Investments

Where the analytics machine gets appropriately unhinged. 🤏

Five tabs cover the portfolio from strategic allocation all the way down to lot-level tax evidence.

### Allocation

- portfolio value and P&L
- asset/instrument allocation
- target drift
- concentration
- holdings
- geography / sector / currency views

### Performance & Benchmarks

- XIRR
- after-tax XIRR
- benchmark XIRR
- active return
- drawdown
- asset-vs-FX P&L
- segment performance
- alpha trends
- risk/return quadrants

Multi-period portfolio-vs-benchmark charts visually expose the alpha gap rather than making you inspect two unrelated lines.

### Tax Lots

Open-lot analytics including:

- holding period
- STCG / LTCG state
- days to LTCG
- tax if sold
- after-tax gains
- harvesting recommendations
- lot-level drill-down

The LTCG maturity view reads more like a timeline than a generic bar chart, because the real question is **when**, not simply **how much**.

### Realized & Reconciliation

Realized transactions, realized P&L and reconciliation evidence.

### Market Evidence

The data behind the investment interpretation: benchmark and market evidence with provenance.

---

## 🧾 Tax

A financial-year tax cockpit rather than a static liability number.

The workspace covers:

- indicative tax position;
- gross-to-net-payable waterfall;
- income-head composition;
- source and sub-head breakdown;
- effective tax rates;
- multi-FY trends;
- ledger-vs-quant reconciliation;
- completeness;
- tax events;
- harvesting exposure;
- holding-period maturity.

Tax is deliberately shown as a chain:

> **Position → Composition → Reconciliation → Action**

Because a tax number without reconciliation context is just a number wearing formal clothes.

---

## 🔥 FIRE

“How far am I from financial independence?” is simple.

Everything required to answer it responsibly is not.

Studio includes:

- Current FI coverage
- Lean FI
- Coast FI
- Full FI target
- FI gap
- savings velocity
- emergency runway
- projected time to FI
- Monte Carlo P10/P50/P90 ranges
- probability of success
- scenario projection
- what-if sensitivity sandbox
- active FinancialRules assumptions
- simulation provenance

Current corpus is positioned against Lean / Coast / Target milestones so you can see **which milestone you are actually between**.

Uncertainty stays visible through Monte Carlo ranges instead of being flattened into one fake-precise date.

---

## ⚙️ Operations

Because analytics are only trustworthy if the pipeline underneath them is healthy.

Four operational tabs expose:

### Runs & Sync Health

Run status, commit state, duration trends, historical median runtime and sync outcomes.

### Sources & Artifacts

Source registry, artifact history, row counts, warehouse contracts and retained source payloads.

### Providers & Failures

Provider request telemetry and domain/stage failure analysis.

### Forensics & Evidence

Structured forensic events, operation trees, Settings/FinancialRules snapshot differences and JSONL diagnostics.

Studio can inspect operational evidence without needing write access to Core.

---

## 🧪 Explorer

For when the prebuilt workspaces are not enough and you want to poke the warehouse yourself.

Explorer provides:

- **Data Atlas** for Gold, Silver and Control Plane surfaces;
- surface previews;
- guided analytics;
- semantic metrics/dimensions;
- starter analytical recipes;
- saved analyses;
- read-only SQL.

Expert SQL accepts read-only `SELECT` / `WITH ... SELECT` workflows.

No accidental `DROP TABLE` arc here. 😌

---

## 📄 Reports

The “make this analysis portable” workspace.

Studio ships with **15 built-in report templates**:

- Monthly Financial Review
- Financial Year Review
- Income Resilience Review
- Spending & Lifestyle Review
- Cash Flow & Budget Review
- Wealth & Net Worth Review
- Portfolio Allocation Review
- Investment Performance & Benchmark Review
- Investment Tax & Harvesting Review
- Tax Position Review
- Financial Independence Review
- Currency & FX Exposure Review
- PFETL Operations & Data Health
- Source Evidence & Change Review
- Run Forensic Review

You can also build custom reports, reorder blocks, use historical PFETL runs and export the result to:

**PDF · PPTX · XLSX · CSV · PNG · SVG**

Reports retain provenance so the output remains connected to the analytical snapshot that created it.

---

# Information that explains itself

The UI uses a mix of visual forms based on the question being answered:

- KPIs for state;
- lines for trends;
- waterfalls for attribution;
- Sankeys for flow;
- dumbbells for target/value gaps;
- Pareto views for concentration;
- treemaps and sunbursts for hierarchy;
- heatmaps for timing patterns;
- scatter/quadrants for multivariate decisions;
- milestone tracks for FIRE progress;
- uncertainty bands for simulation ranges.

Major workspaces also use **deterministic summary banners** built from already-computed metrics.

No LLM dependency. No mystery reasoning layer.

Just a concise “here is what happened” before the deeper charts begin.

---

# Profiles & time context

Studio works with PFETL profile pairs:

- `Settings.toml`
- `FinancialRules.toml`

Once loaded, the shell manages:

- current/historical PFETL run context;
- analytical period;
- financial year;
- comparison period;
- compatible domain filters;
- saved tab state;
- warehouse compatibility/drift information.

Period resolution is backed by PFETL's calendar surfaces rather than re-implementing financial-year rules independently in the UI.

---

# Local-first safety model

A personal-finance analytics tool gets to be opinionated about safety.

### Core warehouse is read only

Studio does not mutate PFETL DuckDB or Control Plane data.

### Pipeline lock awareness

If PFETL Core is actively writing the warehouse, Studio respects `pipeline.lock` and pauses warehouse analytical pages rather than competing for the file.

### Loopback server

The built-in server is designed for loopback use. Non-loopback hosts are rejected by the normal runtime path.

### Separate Studio state

Saved views, report layouts and Studio metadata are stored separately from Core.

### Provenance everywhere it matters

Runs, sources, report outputs, evidence and forensic data retain enough context to answer the second most important question in analytics:

> Where did this number come from?

---

# Install

Requires **Python 3.13+**.

## PyPI

```bash
pip install pfetl-analytics-studio
```

## Development checkout

```bash
git clone https://github.com/tks18/pfetl-analytics-studio.git
cd pfetl-analytics-studio
uv sync
```

---

# Launch

## Default desktop / tray mode

```bash
pfetl-studio
```

The tray launcher manages the local server lifecycle, chooses an available loopback port and opens the browser.

## Direct CLI server

```bash
pfetl-studio --cli
```

## Open a PFETL profile directly

```bash
pfetl-studio --cli \
  --settings path/to/Settings.toml \
  --rules path/to/FinancialRules.toml
```

Useful options:

| Flag             | Purpose                                                        |
| ---------------- | -------------------------------------------------------------- |
| `--cli`          | Run the NiceGUI server directly instead of using the tray host |
| `--host`         | Loopback host, default `127.0.0.1`                             |
| `--port`         | Preferred server port                                          |
| `--auto-port`    | Fall back to a free loopback port                              |
| `--settings`     | PFETL Settings TOML                                            |
| `--rules`        | PFETL FinancialRules TOML                                      |
| `--no-browser`   | Start without opening a browser                                |
| `--runtime-file` | Write runtime URL/PID/port metadata                            |

Additional entry points:

```text
pfetl-studio-server
pfetl-studio-tray
```

Health endpoint:

```text
/healthz
```

---

# Project layout

```text
src/pfetl_analytics_studio/
├── analytics/        # Domain services, models and analytical queries
├── data/             # Read-only DuckDB / Control Plane / log access
├── semantic/         # Datasets, metrics, periods and typed filters
├── pages/            # NiceGUI workspace composition
├── reports/          # Report models, templates, execution and exporters
├── ui/               # Theme, components, tables and Plotly chart builders
├── app.py            # App shell, navigation and profile UI
├── context.py        # Active profile/run/period/filter session context
├── profile.py        # PFETL profile loading and validation
├── state.py          # Studio-owned SQLite persistence
├── cli.py            # Command-line entrypoints
├── server.py         # Loopback server lifecycle
└── tray.py           # Desktop tray controller
```

---

# Stack

| Area                | Tech                                    |
| ------------------- | --------------------------------------- |
| UI                  | NiceGUI                                 |
| Visualization       | Plotly                                  |
| Warehouse           | DuckDB                                  |
| Data frames         | Polars                                  |
| Models              | Pydantic                                |
| Local persistence   | SQLite                                  |
| PDF                 | ReportLab                               |
| PPTX                | python-pptx                             |
| XLSX                | XlsxWriter                              |
| Static chart export | Kaleido                                 |
| Desktop packaging   | PyInstaller / pystray                   |
| Quality             | Ruff / Mypy / Pyright / Pylint / Pytest |

---

# Development & quality

```bash
uv run pytest
uv run poe audit:fast
uv run poe audit:full
uv run pylint src tests
```

The repository also includes dedicated audits for:

```bash
uv run poe audit:docs
uv run poe audit:arch
uv run poe audit:typing
```

The goal is not “pass lint because lint said so”.

The goal is to keep a financial analytics application boringly reliable.

---

# Project status: maintenance mode 🔒

Analytics Studio is intentionally **feature-frozen after the final visual-expression closeout release**.

That does not mean abandoned.

It means the product has reached the point where more features are no longer automatically better.

Changes are welcome when they address:

- bugs;
- PFETL Core compatibility;
- security/dependency/runtime maintenance;
- repeated friction discovered through real usage.

Speculative KPI additions, framework rewrites, another page reshuffle or “one more dashboard redesign” go into `docs/FUTURE_IDEAS.md` first.

The next roadmap is usage.

Monthly close. Portfolio review. Tax review. FIRE tracking. Household analysis.

Let the product earn its next feature.

---

# Core Execution Integration

Studio stays strictly **read-only** toward PFETL DuckDB, Control Plane SQLite, and profile TOMLs. When you want to refresh data or edit configuration directly from the Studio header:

- **Core Setup (tune icon):** Discover, validate (`--version`, `run --help`, `gui --help`), confirm, and remember a local PFETL Core installation (up to 10 MRU entries in Studio's own `studio.sqlite`). Supports:
  - **Automatic** (checks `PFETL_CORE_EXE`, bundled/portable `core/`, current non-frozen Python environment, global `pfetl` CLI on `PATH`, and sibling dev checkout)
  - **Global CLI** (`pfetl` on `PATH`)
  - **Explicit executable file** (unified `PFETL.exe`, console `pfetl`, or Python interpreter; shell wrappers are rejected)
  - **Installed Python environment**
  - **Bundled / portable Core**
  - **Sibling development checkout**
- **Run Pipeline:** Executes `pfetl run --config <abs-settings> --rules <abs-rules> --cron` unattended (hidden console on Windows via `CREATE_NO_WINDOW`). While active, a server-owned gate pauses ordinary Studio views, callbacks, and database reads, streams sanitized live CLI logs, verifies the newly committed publication and local-naive execution window, invalidates the active profile cache, and reloads the workspace automatically.
- **Open Core:** Launches `pfetl gui --config <abs-settings> --rules <abs-rules>` in standalone mode with independent lifetime (not available inside a Core-managed session, where the parent Core desktop window is already open).
- **Reload Published Data (refresh icon):** Preserves the existing data-only reload without invoking Core.

### Compatibility & Lifecycle Safety

- **Supported Core range:** `>=13.0.3, <14.0.0` (excluding pre-releases). Exact-profile desktop launch requires `gui --config --rules` capability. Read-only browsing of older compatible data remains unaffected by an unavailable executable.
- **Single-user execution:** Studio coordinates one delegated run at a time across all browser tabs. Concurrent external Core runs are not supported; active `pipeline.lock` blocks refresh cleanly.
- **Managed lifecycle interlock:** Tray-hosted (`tray-v1`) and Core-hosted (`core-v1`) servers share `<runtime_file>.refresh.lock` with Studio's coordinator so stop/restart/exit refuse cleanly while a refresh is in progress. Unmarked legacy managed hosts disable **Run Pipeline** safely.
- **Recovery:** If verification detects an uncommitted publication, lock held, producer mismatch, or missing snapshots, Studio fails closed and directs you to **Operations** diagnostics and PFETL Core recovery.

---

# Why this exists

PFETL started as a personal-finance consolidation problem and grew into a fairly serious local financial data system.

At some point, looking at the warehouse directly was technically possible and emotionally unacceptable. 😂

Analytics Studio exists to bridge that gap.

It is not trying to become Bloomberg Terminal, Power BI, a bank, or an AI financial adviser.

It is a purpose-built window into PFETL:

> **Core computes the truth. Studio helps you understand it.**

---

# Related project

### PFETL Core

Repository: [tks18/personal-finance-etl](https://github.com/tks18/personal-finance-etl)

PFETL Core owns ingestion, transformation, finance/tax/quant logic, wealth/FIRE computation, reconciliation, warehouse creation, lineage and operational control.

Studio remains a read-only consumer of those outputs.

---

# Author & license

Built by **Shan**.

Licensed under the **GNU General Public License v3.0 or later**.

See [LICENSE](LICENSE).

---

<p align="center">
  <strong>Local data. Serious analytics. Zero spreadsheet archaeology.</strong> 📊
</p>

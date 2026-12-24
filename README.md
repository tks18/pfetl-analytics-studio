<p align="center">
  <img src="https://raw.githubusercontent.com/tks18/pfetl-analytics-studio/refs/heads/master/src/pfetl_analytics_studio/ui/assets/logo.png" width="145" alt="PFETL Analytics Studio logo">
</p>

<h1 align="center">PFETL Analytics Studio</h1>

<p align="center">
  <strong>From financial data to financial clarity.</strong>
</p>

<p align="center">
  A local-first, read-only financial decision cockpit for
  <a href="https://github.com/tks18/personal-finance-etl">Personal Finance ETL</a>.
  Net worth, cash flow, investments, tax, FIRE, evidence, operations, reports and drill-downs,
  all on your machine. Refresh the pipeline, inspect the evidence, explore the story — from one cockpit.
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

<p align="center">
  <strong>Status: Stable · Feature-frozen · Long-term maintenance 🔒</strong>
</p>

---

## So... what is this? 👀

PFETL Analytics Studio is the visual and analytical companion to **PFETL Core**.

> **Upstream requirement:** Studio validates **published-run provenance** and requires a warehouse freshly published by **PFETL Core 13.0.3 or later**. Warehouses from earlier Core releases must be refreshed before financial views and reports will open (Operations diagnostics remain accessible). For the complete desktop integration, use the current Core 13.1.x and Studio 2.1.x releases together.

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

And now, when the numbers need updating, you can run the actual Core pipeline from Studio, follow the live output, and let the workspace reload after publication verification. No need to open the desktop operator for every routine refresh.

That is the product: **one daily cockpit, two purpose-built applications, no duplicate financial engine.**

---

## Get started

### Windows — the native application experience

**Recommended:** download the Windows x64 installer from [GitHub Releases](https://github.com/tks18/pfetl-analytics-studio/releases/latest).

| Distribution                                                | Best for                                                                                        |
| ----------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `PFETL-Analytics-Studio-<version>-windows-x64-setup.exe`    | Everyday use — per-user installation, Start Menu entry, optional desktop shortcut and user PATH |
| `PFETL-Analytics-Studio-<version>-windows-x64-portable.zip` | Portable or isolated use — extract the entire folder                                            |
| [PyPI](https://pypi.org/project/pfetl-analytics-studio/)    | Python environments, automation and scripted server workflows                                   |

The installer does not require administrator privileges. The **Add to user PATH** task is selected by default and can be opted out. The Windows distributions include their Python runtime.

1. Download the installer or portable ZIP and compare its SHA-256 digest against the accompanying checksum file. For example, in PowerShell (replace the version placeholder with the downloaded version):

   ```powershell
   Get-FileHash -Algorithm SHA256 ".\PFETL-Analytics-Studio-<version>-windows-x64-setup.exe"
   ```

2. Install into the default local application directory or another suitable local directory.
3. Open **PFETL Analytics Studio** from the Start Menu. The windowed launcher starts the tray host and opens the local browser experience without a console window.
4. For terminal access, open a **new** PowerShell or CMD session after installation:

```powershell
where.exe pfetl-studio
pfetl-studio --version
pfetl-studio --help
```

If multiple installations exist, `Get-Command pfetl-studio -All` in PowerShell shows the candidates visible to your shell.

The default layout is:

```text
%LOCALAPPDATA%\Programs\PFETL\Studio\
└── bin\
    ├── PFETL Analytics Studio.exe  # windowed desktop / tray launcher
    ├── pfetl-studio.exe            # console CLI / direct server
    └── _internal\                  # shared runtime and resources
```

**Two launchers. One Studio. One shared runtime.**

Studio uses PyInstaller OneDir, so the bundled runtime is installed or extracted once rather than unpacked to a temporary directory on each invocation. Version and help commands also avoid eager UI and analytics imports. Startup overhead is lower; actual analytics and pipeline refreshes still take the time their work requires. No always-running command daemon is needed.

For portable use, extract the entire ZIP and run either executable from its extracted directory. Keep both launchers alongside `_internal/`. Portable packages do not automatically register PATH or create an installed application entry; invoke the executable directly or configure your own PATH.

**Upgrades:** finish active pipeline refreshes, exit the Studio tray (closing the browser alone does not stop its server), and close Core before replacing or uninstalling either application. Use the new installer or extract a complete new portable directory. Keep financial statements, TOMLs, databases and exports in your financial workspace, not in the application's `bin` folder. A local SSD for application binaries and a separate synced folder for financial data are perfectly compatible choices. Studio's own preferences and report state are stored separately from its installed runtime.

### Python / PyPI

Requires **Python 3.13+**.

```bash
pip install pfetl-analytics-studio
pfetl-studio --version
pfetl-studio
```

Studio and Core remain separate installations. Install a compatible [PFETL Core](https://github.com/tks18/personal-finance-etl) when you want to run the pipeline locally.

### Development checkout

```bash
git clone https://github.com/tks18/pfetl-analytics-studio.git
cd pfetl-analytics-studio
uv sync
uv run pfetl-studio
```

---

## The everyday workflow

This is where the two applications start paying rent. ⚡

1. **Set up once.** Create your `Settings.toml` and `FinancialRules.toml` in Core, run the initial pipeline and connect that profile pair in Studio.
2. **Choose Core.** Validate and confirm your preferred executable in **Core Setup**. Studio remembers your selection.
3. **Add new evidence.** Drop new statements or source files into the configured financial workspace.
4. **Refresh from Studio.** Select **Run Pipeline**, follow the live Core progress and let Studio verify the newly published data before reloading.
5. **Understand the result.** Review net worth, household cash flow, portfolio performance, taxes, FIRE progress and operational evidence.
6. **Change rules only when needed.** Open Core for configuration changes; return to Studio for analysis.

You can still run Core independently and use **Reload Published Data** in Studio afterwards.

**One daily cockpit. Two independently installed applications. One financial source of truth.**

---

## Launch options

### Default desktop / tray mode

```bash
pfetl-studio
```

The tray launcher manages the local server lifecycle, chooses an available loopback port and opens the browser.

### Direct CLI server

```bash
pfetl-studio --cli
```

### Open a PFETL profile directly

```bash
pfetl-studio --cli \
  --settings path/to/Settings.toml \
  --rules path/to/FinancialRules.toml
```

The same options are available through the installed console executable, the PyPI entry point or the development environment. For a direct server without opening the browser, add `--no-browser`.

Useful options:

| Flag              | Purpose                                                        |
| ----------------- | -------------------------------------------------------------- |
| `--version`, `-v` | Show the installed Studio version                              |
| `--help`          | List supported command-line options                            |
| `--cli`           | Run the NiceGUI server directly instead of using the tray host |
| `--host`          | Loopback host, default `127.0.0.1`                             |
| `--port`          | Preferred server port                                          |
| `--auto-port`     | Fall back to a free loopback port                              |
| `--settings`      | PFETL Settings TOML                                            |
| `--rules`         | PFETL FinancialRules TOML                                      |
| `--no-browser`    | Start without opening a browser                                |
| `--runtime-file`  | Write runtime URL/PID/port metadata                            |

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

## Pipeline control & Core integration

**From numbers to action — the daily cockpit. ⚡**

You shouldn't have to open two applications just to update a chart. The **Pipeline Control & Diagnostics** console brings the everyday operational workflow into Studio while keeping Core independent.

### Refresh or reload?

Select **Run Pipeline** to execute Core against the active profile pair. Studio pauses regular warehouse operations, streams phase progress and reloads analytics only after publication verification. Select **Reload Published Data** if Core has already run elsewhere; that action reads a publication without executing Core.

Need to modify your financial rules? Select **Open Core** and edit them in the desktop operator. Need to simply read a publication you generated elsewhere? Use **Reload Published Data** instead.

| Header control            | What it does                                                            |
| ------------------------- | ----------------------------------------------------------------------- |
| **Core Setup**            | Discover, validate, confirm and remember a Core installation            |
| **Run Pipeline**          | Open the pipeline diagnostics console and delegate a refresh            |
| **Open Core**             | Launch the native Core desktop with the active profile pair             |
| **Switch to Core**        | In a Core-hosted Windows session, attempt to focus the existing desktop |
| **Reload Published Data** | Reload the existing warehouse without starting a pipeline               |

### Pipeline Control & Diagnostics

Not just a spinner and a prayer. 😅

- Profile and storage readiness, with shortcuts to relevant local folders.
- Core **Doctor**, **Status** and **System Info**, with parsed diagnostic tables and a Doctor summary.
- Bounded live CLI logs, classified by severity, with phase-aware progress and elapsed time.
- Explicit completion outcomes: a failed or unverified refresh is never presented as a successful new publication. Where recovery is required, use the Operations diagnostics and Core recovery workflow.
- Post-run checks for new run identity, Control Plane commit state, producer version, execution window, configuration provenance, catalog compatibility and hydrated workspace identity.

The console invokes the actual installed Core CLI. Studio does not implement a parallel pipeline, calculation engine or configuration editor.

### Choose the Core installation that works for you

**Core Setup** supports:

| Mode                         | Resolution                                                                                                                                                         |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Automatic                    | Environment override `PFETL_CORE_EXE`, nearby portable bundle, active Python environment, PATH, installed registry, standard install location and sibling checkout |
| Global CLI                   | Installed `pfetl` on PATH                                                                                                                                          |
| Explicit executable          | `PFETL.exe`, `PFETL Desktop.exe` (normalized to its console peer in a OneDir bundle), installed CLI or Python interpreter                                          |
| Installed Python environment | Current or selected Python environment                                                                                                                             |
| Bundled / portable           | Known nearby Core distributable (keep the complete bundle)                                                                                                         |
| Sibling development checkout | Known sibling Core checkout and executable or environment                                                                                                          |

On Windows, Core Setup can discover the per-user Core installation through `HKCU\Software\PFETL\Core` and `%LOCALAPPDATA%\Programs\PFETL\Core\bin`, even when Core was not added to PATH. Discovery lists candidates; selection and capability validation determine what Studio actually uses. Global CLI mode remains PATH-only, and explicit selections do not silently fall back to other installations.

Studio remembers up to 10 executable selections in its own local state database. It validates executable identity, semantic version and required CLI capabilities. Python module execution preserves the selected virtual-environment invocation path, and the running package version is rechecked before refresh. Shell wrappers are rejected.

When Studio is launched by a recent Core desktop, it receives the parent executable, launch mode and PID. The launching Core installation is validated and pinned for that hosted session without replacing your standalone preferences.

### Compatibility & lifecycle safety

For the complete integration experience, use the current Core 13.1.x and Studio 2.1.x release lines together. Executable eligibility is `>=13.0.3, <14.0.0` (excluding prereleases), subject to the required CLI capabilities. Read-only publication compatibility is checked separately; an unavailable executable does not prevent browsing an otherwise compatible publication.

- Delegated refresh uses `pfetl run --config <abs-settings> --rules <abs-rules> --cron` with no interactive stdin. On Windows, Studio requests hidden-console execution for diagnostic and pipeline subprocesses, capturing output in the Studio diagnostics console rather than flashing a separate command window.
- Exact-profile desktop launch (visible GUI, separate from silent CLI execution) uses `pfetl gui --config <abs-settings> --rules <abs-rules>`. A standalone GUI has an independent lifecycle; Core-hosted sessions instead use the existing parent desktop.
- The server-owned operation gate coordinates one delegated run at a time across browser tabs, drains active reader/diagnostic leases and rejects a stale profile at admission. Finish a refresh before switching profiles, editing the profile pair or executing another Core run.
- Core's `pipeline.lock` protects the writer; the separate `<runtime_file>.refresh.lock` interlock coordinates managed tray/Core stop, restart and exit. Unmarked legacy managed hosts disable delegated execution.
- Recovery-required or incompatible publications are not reported as successful refreshes. Use **Operations** diagnostics and Core's existing recovery paths rather than treating a failed refresh as a new financial result.

**The difference between "Core exited" and "my analytics are ready" is verification.**

---

## The philosophy

Studio is deliberately opinionated about a few things.

### 🏠 Local first

Your financial data stays on your machine.

Studio reads the local PFETL warehouse, Control Plane, configuration and evidence. It does not need a cloud analytics backend to show you your own numbers.

### 🔒 Read only by design

Studio is an analytical consumer, not a second finance engine.

It does **not** rewrite PFETL Core data or independently recalculate Core's financial truth. A pipeline refresh delegates execution to an approved Core installation; Core remains the writer and configuration authority.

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

## The PFETL split

```mermaid
flowchart LR
    subgraph CORE["PFETL Core — Financial Truth"]
        INGEST["Statements & Sources"]
        ENGINE["Reconciliation / Tax / Quant / FIRE"]
        WH[("DuckDB Warehouse")]
        CP[("Control Plane SQLite")]
        DESK["Core Desktop Operator"]
        CFG["Settings + FinancialRules"]
        EVID["Forensic / Evidence Outputs"]

        INGEST --> ENGINE
        ENGINE --> WH
        ENGINE --> CP
        ENGINE --> EVID
        DESK --> CFG
    end

    subgraph STUDIO["Analytics Studio — Read-Only Interpretation"]
        UI["Narrative Workspaces"]
        EXP["Explorer + Read-Only SQL"]
        OPS["Operations + Forensics"]
        RUN["Pipeline Control & Diagnostics"]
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

    UI -.->|Run Pipeline| RUN
    RUN -.->|Delegate execution| ENGINE
    RUN -.->|Open or switch to Core| DESK
    DESK -.->|Launch Studio| UI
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

Core remains the financial source of truth. Studio owns the experience, Core owns the financial processing.

---

## Nine workspaces, one financial story

### 🧭 Overview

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

### 🏡 Household

Your household economy, not merely a transaction list.

Four tabs cover:

#### Income

Trend → composition → resilience → destination.

See active/passive income, category concentration, account mix, deductions, passive-income coverage and transaction evidence.

#### Spending

Trend → structure → concentration → funding.

Understand core vs lifestyle spending, real vs nominal movement, category concentration, account mix, timing patterns and exactly which transactions created the result.

A Pareto view helps answer the brutally useful question:

> Which few categories explain most of my spending?

#### Budget & Cash Flow

Plan → actual → cash movement → runway.

Targets and actuals are shown as direct comparisons, followed by budget variance, cash-flow bridges, transfer flows and emergency-fund context.

#### Transactions

A searchable Silver-level ledger with detailed field inspection and streaming CSV export.

Because sometimes the correct analytical technique is simply:

> Show me the row. 😂

---

### 💰 Wealth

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

### 📈 Investments

Where the analytics machine gets appropriately unhinged. 🤏

Five tabs cover the portfolio from strategic allocation all the way down to lot-level tax evidence.

#### Allocation

- portfolio value and P&L
- asset/instrument allocation
- target drift
- concentration
- holdings
- geography / sector / currency views

#### Performance & Benchmarks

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

#### Tax Lots

Open-lot analytics including:

- holding period
- STCG / LTCG state
- days to LTCG
- tax if sold
- after-tax gains
- harvesting recommendations
- lot-level drill-down

The LTCG maturity view reads more like a timeline than a generic bar chart, because the real question is **when**, not simply **how much**.

#### Realized & Reconciliation

Realized transactions, realized P&L and reconciliation evidence.

#### Market Evidence

The data behind the investment interpretation: benchmark and market evidence with provenance.

---

### 🧾 Tax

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

### 🔥 FIRE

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

### ⚙️ Operations

Because analytics are only trustworthy if the pipeline underneath them is healthy.

Four operational tabs expose:

#### Runs & Sync Health

Run status, commit state, duration trends, historical median runtime and sync outcomes.

#### Sources & Artifacts

Source registry, artifact history, row counts, warehouse contracts and retained source payloads.

#### Providers & Failures

Provider request telemetry and domain/stage failure analysis.

#### Forensics & Evidence

Structured forensic events, operation trees, Settings/FinancialRules snapshot differences and JSONL diagnostics.

Studio can inspect operational evidence without needing write access to Core.

---

### 🧪 Explorer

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

### 📄 Reports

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

## Information that explains itself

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

## Profiles & time context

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

## Local-first safety model

A personal-finance analytics tool gets to be opinionated about safety.

### Core warehouse is read only

Studio opens PFETL DuckDB and Control Plane data read-only. Delegated pipeline execution is performed by Core, which owns publication and recovery. Profile TOMLs are edited in the Core desktop, not Studio.

### Pipeline lock awareness

If PFETL Core is actively writing the warehouse, Studio respects `pipeline.lock` and pauses warehouse analytical pages rather than competing for the file. Studio-initiated refreshes add a server-owned admission gate and managed lifecycle interlock, with publication and catalog verification before success is reported.

### Loopback server

The built-in server is designed for loopback use. Non-loopback hosts are rejected by the normal runtime path.

### Separate Studio state

Saved views, report layouts, executable preferences and Studio metadata are stored separately from Core.

### Provenance everywhere it matters

Runs, sources, report outputs, evidence and forensic data retain enough context to answer the second most important question in analytics:

> Where did this number come from?

---

## Project layout

```text
src/pfetl_analytics_studio/
├── analytics/        # Domain services, models and analytical queries
├── core_integration/ # Executable discovery, capability probes and refresh coordination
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

## Stack

| Area                | Tech                                      |
| ------------------- | ----------------------------------------- |
| UI                  | NiceGUI                                   |
| Visualization       | Plotly                                    |
| Warehouse           | DuckDB                                    |
| Data frames         | Polars                                    |
| Models              | Pydantic                                  |
| Local persistence   | SQLite                                    |
| PDF                 | ReportLab                                 |
| PPTX                | python-pptx                               |
| XLSX                | XlsxWriter                                |
| Static chart export | Kaleido                                   |
| Desktop packaging   | PyInstaller OneDir / Inno Setup / pystray |
| Quality             | Ruff / Mypy / Pyright / Pylint / Pytest   |

---

## Development & quality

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

On Windows, with the development dependencies and Inno Setup installed:

```powershell
yarn build:windows
```

The packaging workflow builds and verifies the shared OneDir bundle, compiles the per-user installer, and produces the portable ZIP with SHA-256 checksums. Test both the installer and portable distribution when changing packaging or process orchestration.

The goal is not “pass lint because lint said so”.

The goal is to keep a financial analytics application boringly reliable.

---

## Project status: LTS maintenance 🔒

Analytics Studio is intentionally **feature-frozen after the visual-expression and bidirectional Core integration closeouts**. The **2.1.x release line** is the long-term maintenance baseline, including the shared-runtime Windows packaging and bidirectional Core integration. LTS here describes the project’s maintenance intent, not a commercial support SLA.

That does not mean abandoned.

It means the product has reached the point where more features are no longer automatically better.

Changes are welcome when they address:

- bugs;
- PFETL Core compatibility;
- security/dependency/runtime maintenance;
- repeated, consequential friction discovered through real usage.

Speculative KPI additions, framework rewrites, another page reshuffle or “one more dashboard redesign” go into `docs/FUTURE_IDEAS.md` first.

The next roadmap is usage.

Monthly close. Portfolio review. Tax review. FIRE tracking. Household analysis. One routine pipeline refresh when new evidence arrives.

The dashboards are not a demo. They are meant to become part of your actual financial life.

**Less building. More using. Let the product earn its next feature.**

---

## Why this exists

PFETL started as a personal-finance consolidation problem and grew into a fairly serious local financial data system.

At some point, looking at the warehouse directly was technically possible and emotionally unacceptable. 😂

Analytics Studio exists to bridge that gap.

It is not trying to become Bloomberg Terminal, Power BI, a bank, or an AI financial adviser.

It is a purpose-built window into PFETL:

> **Core computes the truth. Studio helps you understand it.**

---

## Related project

### PFETL Core

Repository: [tks18/personal-finance-etl](https://github.com/tks18/personal-finance-etl)

PFETL Core owns ingestion, transformation, finance/tax/quant logic, wealth/FIRE computation, reconciliation, warehouse creation, lineage and operational control.

Studio remains a read-only consumer of those outputs and can delegate refreshes and diagnostics back to Core. Each project retains its own installation, lifecycle and responsibility.

---

## Author & license

Built by **Shan**.

Licensed under the **GNU General Public License v3.0 or later**.

See [LICENSE](LICENSE).

---

<p align="center">
  <strong>Local data. Serious analytics. Zero spreadsheet archaeology.</strong> 📊
</p>

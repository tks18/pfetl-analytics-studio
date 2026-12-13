# Changelog

All notable changes to this project will be documented in this file. See [standard-version](https://github.com/conventional-changelog/standard-version) for commit guidelines.

### [1.2.4](https://github.com/tks18/pfetl-analytics-studio/compare/1.2.3...1.2.4) (2026-12-13)


### Bug Fixes 🛠

* **investments,charts:** use real BM XIRR in alpha gauge ([f9da0b5](https://github.com/tks18/pfetl-analytics-studio/commit/f9da0b51312d666a3c211c2b699684456e585a42))

### [1.2.3](https://github.com/tks18/pfetl-analytics-studio/compare/1.2.2...1.2.3) (2026-12-13)


### Bug Fixes 🛠

* **investments,charts:** resolve XIRR and benchmark in alpha gauge ([d0ea4e5](https://github.com/tks18/pfetl-analytics-studio/commit/d0ea4e550e16b8dacc23b1303568b853e753b1d0))

### [1.2.2](https://github.com/tks18/pfetl-analytics-studio/compare/1.2.1...1.2.2) (2026-12-13)


### Features 🔥

* **explorer,ops,reports:** add Lineage Sunburst, Cache Gauge, and CTA ([05c57dd](https://github.com/tks18/pfetl-analytics-studio/commit/05c57dda80bb8fcc58988507265d14ba68cfd407))
* **household,tax:** add lifestyle Sunburst, Budget Sankey, and hovers ([83b8c12](https://github.com/tks18/pfetl-analytics-studio/commit/83b8c129b6c58a63862daaf7cef9ef6e5cad168f))
* **investments,evidence:** add Sunburst, Harvest Quadrant, and hovers ([65bf3e5](https://github.com/tks18/pfetl-analytics-studio/commit/65bf3e552e550563ded471259a4e9a14005f59a4))
* **overview,wealth,fire:** reorder narrative and add Sunburst/Gauges ([ddfcc2f](https://github.com/tks18/pfetl-analytics-studio/commit/ddfcc2fc8e5a6c2d33971bdb5f1ec68b486caef2))
* **ui,charts:** add diagram primitives, 3-col KPIs, and rich hovers ([33bdefc](https://github.com/tks18/pfetl-analytics-studio/commit/33bdefcc293ce53723f798eee1a5561d211a8459))


### Bug Fixes 🛠

* **analytics,pages:** fix cache keys, pagination, and drill filters ([f091222](https://github.com/tks18/pfetl-analytics-studio/commit/f0912221a96927c1b54203a14a5eb01de15ddb25))


### Tests 🧪

* **ui,analytics:** cover new diagram primitives and format test suite ([24513ce](https://github.com/tks18/pfetl-analytics-studio/commit/24513ce58b856f5ea9b876d739aeb5263e675080))

### [1.2.1](https://github.com/tks18/pfetl-analytics-studio/compare/1.2.0...1.2.1) (2026-12-13)


### Docs 📃

* add patch fixes ([92ec7ba](https://github.com/tks18/pfetl-analytics-studio/commit/92ec7bae4730f1fedcc39e1903d8bd889588b285))


### Code Refactoring 🖌

* **reports,pages:** move imports to top, drop TYPE_CHECKING ([67144b6](https://github.com/tks18/pfetl-analytics-studio/commit/67144b6974bb538bd23956edc09ee2d12d58f176))


### Bug Fixes 🛠

* **analytics,overview:** enforce filtered totals and bucket labels ([379ff3d](https://github.com/tks18/pfetl-analytics-studio/commit/379ff3d28352a083674d91235493f89a2e465124))
* **investments,tax:** scope selected XIRR, nullable tax, and context ([97b6bc1](https://github.com/tks18/pfetl-analytics-studio/commit/97b6bc183bf74484b5c203ad6a98a23cfabdd1f6))
* **server,tray:** use Win32 OpenProcess for PID liveness checks ([31555e5](https://github.com/tks18/pfetl-analytics-studio/commit/31555e5d3de6a86813ff286752c89b09cfbaec9b))


### Performance Improvements 🏎

* **tests,qa:** stream pytest output and reuse session DB templates ([ac567c1](https://github.com/tks18/pfetl-analytics-studio/commit/ac567c14cc88bfd434eb8de84babed268cebcee9))

## [1.2.0](https://github.com/tks18/pfetl-analytics-studio/compare/1.1.8...1.2.0) (2026-12-10)


### Bug Fixes 🛠

* **filters,reports:** enforce scope, guard empty comparison, fix SQL ([e0f3359](https://github.com/tks18/pfetl-analytics-studio/commit/e0f33593b289325ad105ff6e02e3511f200d9a03))


### Features 🔥

* **fire,reports:** wire comparison deltas and FY/domain filters ([4843a01](https://github.com/tks18/pfetl-analytics-studio/commit/4843a01c3edfcaf2f2a91f30283f1f4b63b8fc6e))
* **household:** wire budget/cashflow comparison and period labels ([f70f418](https://github.com/tks18/pfetl-analytics-studio/commit/f70f418da22cb083062f8c158f05d0d4811b621d))
* **investments,tax:** propagate comparison and filters across tabs ([475f139](https://github.com/tks18/pfetl-analytics-studio/commit/475f1397e76994208e643450af88cf6bb0e362d0))
* **overview,wealth:** wire comparison overlays and domain filters ([1055ae2](https://github.com/tks18/pfetl-analytics-studio/commit/1055ae25fe9919b752feace25230512e9552578a))

### [1.1.8](https://github.com/tks18/pfetl-analytics-studio/compare/1.1.7...1.1.8) (2026-12-10)


### Features 🔥

* **fire,explorer:** add FI monthly table and Gold recipes ([aa4bb52](https://github.com/tks18/pfetl-analytics-studio/commit/aa4bb52c86664ccd1fc0b7a6945eb2f01f061f26))
* **household:** reorder KPIs, upgrade donuts and budget bars ([e2cde8c](https://github.com/tks18/pfetl-analytics-studio/commit/e2cde8c1e70c601bf8154d28e0909ad7e9f096d7))
* **investments:** wire ISIN_XIRR, Gold metadata, Tax-If-Sold ([17a99d5](https://github.com/tks18/pfetl-analytics-studio/commit/17a99d554574169a2d51b3e659e6fcb35dccb7ef))
* **reports:** remove KPI limits, fix metadata, add Gold cols ([a9c0767](https://github.com/tks18/pfetl-analytics-studio/commit/a9c07676ec42e5efbb14b2d798b1ca667a9b680d))
* **tax:** lead with net payable and split LTCG/STCG lot tax ([b829957](https://github.com/tks18/pfetl-analytics-studio/commit/b829957f999d04d64107b89ea87997546d54ecf8))

### [1.1.7](https://github.com/tks18/pfetl-analytics-studio/compare/1.1.6...1.1.7) (2026-12-10)


### Bug Fixes 🛠

* **analytics:** handle MTD overlap in wealth and household ([128bbb8](https://github.com/tks18/pfetl-analytics-studio/commit/128bbb87a25d0ccac4cc1d011a6ed4be59c5afae))


### Features 🔥

* **overview:** reorder KPIs, add FX card, upgrade mix donut ([77d12d3](https://github.com/tks18/pfetl-analytics-studio/commit/77d12d3f0ddd8bbcbb6df82e5b76f934025f49e2))
* **semantic:** register upgraded PFETL Core Gold columns ([b8fa7f0](https://github.com/tks18/pfetl-analytics-studio/commit/b8fa7f042056a021281e91b6510de959f92cfae8))
* **wealth:** wire native Gold cols, FX breakdown, and quadrant ([2e2aee8](https://github.com/tks18/pfetl-analytics-studio/commit/2e2aee8731d90e82f298e599ac29956a9722abcd))

### [1.1.6](https://github.com/tks18/pfetl-analytics-studio/compare/1.1.5...1.1.6) (2026-12-09)


### Code Refactoring 🖌

* **studio:** restore 1.1.3 baseline and remove .plan ([70140d7](https://github.com/tks18/pfetl-analytics-studio/commit/70140d7589151ff93912d0fd9067d13415bf1a51))

### [1.1.5](https://github.com/tks18/pfetl-analytics-studio/compare/1.1.4...1.1.5) (2026-12-09)


### Features 🔥

* **decisions:** add frozen decision, comparison, and policy contracts ([345091c](https://github.com/tks18/pfetl-analytics-studio/commit/345091c1de52ea0532f075a2bf1ed3fc24ebafad))
* **decisions:** add period windows, scope resolver, and service ([0debe40](https://github.com/tks18/pfetl-analytics-studio/commit/0debe40aa4568282303f517e8e5230953a9cae3f))
* **scripts:** add comparators fixture and --show-decisions CLI ([8d36bd8](https://github.com/tks18/pfetl-analytics-studio/commit/8d36bd8294a5c3966442066ec2a037186b12aa30))


### Tests 🧪

* **phase-002:** add decision contract and comparators fixture tests ([c5a4c73](https://github.com/tks18/pfetl-analytics-studio/commit/c5a4c73a9654f4e49096a5f68ee2523be575e326))

### [1.1.4](https://github.com/tks18/pfetl-analytics-studio/compare/1.1.3...1.1.4) (2026-12-09)


### Docs 📃

* add comprehensive project plan ([68c9502](https://github.com/tks18/pfetl-analytics-studio/commit/68c9502063f67644748a060f8f01f7fffb933b72))
* create new vision for the app ([9d8e6cb](https://github.com/tks18/pfetl-analytics-studio/commit/9d8e6cb29ab8e1524d930d084b9da26d3cdfc7cb))


### Features 🔥

* **context:** add WarehouseScope, access precedence & freshness ([d45d48f](https://github.com/tks18/pfetl-analytics-studio/commit/d45d48f5ed08bfc8db57526ef31c35c60f52d9d3))
* **data:** add RunHeader, RunHeads, and UTC provenance ordering ([f853374](https://github.com/tks18/pfetl-analytics-studio/commit/f85337417411b15617e3956e8e8a12b26209235d))
* **scripts:** add isolated manual decision fixture builder ([f53a1a2](https://github.com/tks18/pfetl-analytics-studio/commit/f53a1a2b102231f3b697b808315e74bfe1da2cad))
* **ui:** separate Current warehouse and Inspect run in shell & routes ([3574cd9](https://github.com/tks18/pfetl-analytics-studio/commit/3574cd960126287569e92c6d7ab12c04dadc0ca1))


### Tests 🧪

* **phase-001:** add warehouse identity, freshness, and fixture tests ([6b2a9dd](https://github.com/tks18/pfetl-analytics-studio/commit/6b2a9dd4bc5341eaaa87db5400760029990d4489))

### [1.1.3](https://github.com/tks18/pfetl-analytics-studio/compare/1.1.2...1.1.3) (2026-11-30)


### Docs 📃

* update readme ([a585104](https://github.com/tks18/pfetl-analytics-studio/commit/a5851049409951b5ab725555cea08978ec5a5867))

### [1.1.2](https://github.com/tks18/pfetl-analytics-studio/compare/1.1.1...1.1.2) (2026-11-29)


### Features 🔥

* **overview,wealth:** update tax KPI and fix wealth x-axis ([05b2d23](https://github.com/tks18/pfetl-analytics-studio/commit/05b2d232ca78f2eb902bf31b9447acba1cec37ab))
* **tax:** upgrade 4-tab tax cockpit with YoY and new charts ([c446c9e](https://github.com/tks18/pfetl-analytics-studio/commit/c446c9e5feb12f354b558f3651b315eb663aa30b))

### [1.1.1](https://github.com/tks18/pfetl-analytics-studio/compare/1.1.0...1.1.1) (2026-11-28)


### Docs 📃

* update readme to reflect recent changes ([fe040cf](https://github.com/tks18/pfetl-analytics-studio/commit/fe040cf48ed1a41d59a5ce90c87b60f9a3137edb))

## [1.1.0](https://github.com/tks18/pfetl-analytics-studio/compare/1.0.5...1.1.0) (2026-11-28)


### Others 🔧

* **assets:** compress social preview image ([862f341](https://github.com/tks18/pfetl-analytics-studio/commit/862f341b56e26d677a303872378aee3406091c6c))


### Bug Fixes 🛠

* remove version from tests ([272a854](https://github.com/tks18/pfetl-analytics-studio/commit/272a8541ee6b67430915ba0c1541ae48ba7c73b7))


### Docs 📃

* remove plan docs ([506caed](https://github.com/tks18/pfetl-analytics-studio/commit/506caed304e0316a5cb9adde1369db684225040e))

### [1.0.5](https://github.com/tks18/pfetl-analytics-studio/compare/1.0.4...1.0.5) (2026-11-28)


### Docs 📃

* add final patch plan ([f707325](https://github.com/tks18/pfetl-analytics-studio/commit/f707325506770128ddbac4e90299abac8b0d9694))
* add social preview image ([f23d2bb](https://github.com/tks18/pfetl-analytics-studio/commit/f23d2bbe274650701f416894517246f483c41f0e))
* remove plan docs as everything's over ([7a194bb](https://github.com/tks18/pfetl-analytics-studio/commit/7a194bb0fa6ca5a838728d7e49b9c04a63054321))
* update readme to showcase latest changes ([647bd72](https://github.com/tks18/pfetl-analytics-studio/commit/647bd72870982fb32b3299310eb8b8f6697f9421))


### Bug Fixes 🛠

* **pages/operations:** fix the async loop, also use streaming downloads ([ef7cf80](https://github.com/tks18/pfetl-analytics-studio/commit/ef7cf802c9b465477ac0e98b344b147497227948))

### [1.0.4](https://github.com/tks18/pfetl-analytics-studio/compare/1.0.3...1.0.4) (2026-11-28)


### Docs 📃

* add final hardening doc ([553e136](https://github.com/tks18/pfetl-analytics-studio/commit/553e1363b19cb1ee40288ab101d643821d8c7e40))


### Others 🔧

* add logos from pfetl core ([526ab4c](https://github.com/tks18/pfetl-analytics-studio/commit/526ab4c884de3b6e6eabfb5c09ff0c520826f50b))
* **build:** relocate assets and add PyInstaller spec and version info ([b223d7e](https://github.com/tks18/pfetl-analytics-studio/commit/b223d7ee7da1ccb483a6f7f1a4b29e8a88c8a273))


### Performance Improvements 🏎

* **data:** stream DuckDB and control plane queries ([2cf4401](https://github.com/tks18/pfetl-analytics-studio/commit/2cf4401dd84be40641aece7f34d262d1cc607063))


### Features 🔥

* **desktop:** add system tray runtime and brand logo header link ([818525b](https://github.com/tks18/pfetl-analytics-studio/commit/818525b3a318f10b740c909dc468873cbfa99b17))


### Tests 🧪

* **desktop:** add tray, streaming, and server lifecycle tests ([d86fd91](https://github.com/tks18/pfetl-analytics-studio/commit/d86fd91169a14df10c4aa036c7a9a3c8afa4f059))

### [1.0.3](https://github.com/tks18/pfetl-analytics-studio/compare/1.0.2...1.0.3) (2026-11-28)


### Bug Fixes 🛠

* **reports:** format and thin chart labels across PPTX, PDF, PNG, SVG ([25e2449](https://github.com/tks18/pfetl-analytics-studio/commit/25e2449bc56bec4d2b0d7d673e24b4dad2edb854))


### Features 🔥

* **server:** add config, port resolution, /healthz, and preflight ([e9f3f81](https://github.com/tks18/pfetl-analytics-studio/commit/e9f3f8110ab5c6f503388659f5dbfb860205b891))


### Tests 🧪

* **server:** add server lifecycle, /healthz, and export label tests ([b8eaecf](https://github.com/tks18/pfetl-analytics-studio/commit/b8eaecf7efaee1e62a80de4907c0425e09e1abc8))

### [1.0.2](https://github.com/tks18/pfetl-analytics-studio/compare/1.0.1...1.0.2) (2026-11-28)


### Features 🔥

* **ux:** improve Reports consistency and Operations/Explorer hierarchy ([dcb7a23](https://github.com/tks18/pfetl-analytics-studio/commit/dcb7a23083ca1b1715c354253f9a92be18932c2d))


### Tests 🧪

* **studio:** add domain invariants, export matrix, and smoke tests ([b64e2be](https://github.com/tks18/pfetl-analytics-studio/commit/b64e2be39f1fecebafa7fef417a68d604e78b3ff))

### [1.0.1](https://github.com/tks18/pfetl-analytics-studio/compare/1.0.0...1.0.1) (2026-11-28)


### Docs 📃

* add hardening plan ([e5b782b](https://github.com/tks18/pfetl-analytics-studio/commit/e5b782bfa1d095ce15cbf0eec575f7df8e8162d2))


### Performance Improvements 🏎

* **data:** stream CSV exports via DuckDB COPY and temp files ([3a01e41](https://github.com/tks18/pfetl-analytics-studio/commit/3a01e415ae0c8adae21045be67c708d3d0af776f))
* **pages:** offload analytical I/O, make tabs lazy, and guard loads ([74d2d61](https://github.com/tks18/pfetl-analytics-studio/commit/74d2d61ba1da53941f7203abaca6aed535620c94))


### Bug Fixes 🛠

* **downloads:** use multi-request TTL download route for exports ([91da7fc](https://github.com/tks18/pfetl-analytics-studio/commit/91da7fc0df22d6dde11218c189d92fe395088bb7))


### Features 🔥

* **charts:** fix axis collisions and add labels to report exports ([469b238](https://github.com/tks18/pfetl-analytics-studio/commit/469b2389535c171aa3a9fe7b6b7f0d7fbc9fb7de))
* **filters:** propagate global filters across Investments and Tax ([c7c5acd](https://github.com/tks18/pfetl-analytics-studio/commit/c7c5acda14d46fdc64cb60fd946757dd8df61630))
* **reports:** add comparison parity, KPIs, and enrich 15 reports ([22a4b31](https://github.com/tks18/pfetl-analytics-studio/commit/22a4b317dce35b745191b609529ff014c383020f))


### Tests 🧪

* **studio:** add download route, KPI, label, filter, and report tests ([52466b3](https://github.com/tks18/pfetl-analytics-studio/commit/52466b3ced75e3a82c491d6ba0148fee60371fd0))

## [1.0.0](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.35...1.0.0) (2026-11-27)


### Docs 📃

* **readme:** document architecture, workspaces, reports, and CLI ([2c3fe94](https://github.com/tks18/pfetl-analytics-studio/commit/2c3fe941f49b1fac48c91b937d366cb79af1e645))


### Others 🔧

* **plan:** remove completed planning directory ([e67bb82](https://github.com/tks18/pfetl-analytics-studio/commit/e67bb82c4b8bf7975bb42bf2305d6b218c922cd4))


### Code Refactoring 🖌

* **vocab:** replace phase references with domain terminology ([fd731fa](https://github.com/tks18/pfetl-analytics-studio/commit/fd731fa2212e0244cbb96135e725682dab71f95d))


### Tests 🧪

* **vocab:** rename phase-numbered tests to semantic domain names ([9aa7a99](https://github.com/tks18/pfetl-analytics-studio/commit/9aa7a9951eec8e71ee765ef1b2c409613e9bca4e))

### [0.1.35](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.34...0.1.35) (2026-11-27)


### Features 🔥

* **reports:** add render_saved_report and provenance diff helpers ([cf909cd](https://github.com/tks18/pfetl-analytics-studio/commit/cf909cd99aa7c965a313862b54baf541f912f053))
* **ui:** add PFETL run selector, rerun, and diff banner ([396dac8](https://github.com/tks18/pfetl-analytics-studio/commit/396dac83ccb11b749e9f68422385aed5d4dc3d89))


### Tests 🧪

* **reports:** verify report export and rerun across PFETL runs ([a5ec166](https://github.com/tks18/pfetl-analytics-studio/commit/a5ec166784a8edae149edef1d7558c4919fa4bce))

### [0.1.34](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.33...0.1.34) (2026-11-27)


### Features 🔥

* **reports:** add custom report draft, clone, and validation APIs ([e5d956d](https://github.com/tks18/pfetl-analytics-studio/commit/e5d956d9fbab1e4c50db0674de67339244358d4e))
* **state:** add profile-scoped report definition rename helper ([85edcd2](https://github.com/tks18/pfetl-analytics-studio/commit/85edcd27a0fecc4cf8f18ccdcc5f03a9975d70c9))
* **ui:** add Custom Reports CRUD and interactive block editor ([ae4ba89](https://github.com/tks18/pfetl-analytics-studio/commit/ae4ba89b1c05a43d6189de356775f463151332e3))


### Tests 🧪

* **reports:** verify custom report draft, clone, and validation ([8195e96](https://github.com/tks18/pfetl-analytics-studio/commit/8195e96032747c3a830f4de0d4fb932baea5a677))

### [0.1.33](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.32...0.1.33) (2026-11-27)


### Features 🔥

* **analytics:** add batch retained-payload metadata query ([fda023b](https://github.com/tks18/pfetl-analytics-studio/commit/fda023bffd2d8334df1891672fcff9a23ded170a))
* **reports:** add Data Health, Forensic, and Evidence reports ([94efd0d](https://github.com/tks18/pfetl-analytics-studio/commit/94efd0d8ad32a9b1cc4c3f3c6a1607424ce0908b))


### Tests 🧪

* **reports:** verify Phase 30 Operations, Forensic, and Evidence ([32d896c](https://github.com/tks18/pfetl-analytics-studio/commit/32d896c6be06608a6def5eb431ada37d988856d2))

### [0.1.32](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.31...0.1.32) (2026-11-27)


### Features 🔥

* **reports:** add Investment Tax, Tax Position, and FIRE reports ([38b47ef](https://github.com/tks18/pfetl-analytics-studio/commit/38b47ef4a87e3331bea37e4408a94d079c5e6a47))
* **ui:** paginate Built-in Templates and Custom Reports galleries ([930441b](https://github.com/tks18/pfetl-analytics-studio/commit/930441bf2e20f7fa4ccf9cd58bee1d56df48e1e8))


### Tests 🧪

* **reports:** verify Investment Tax, Tax Position, and FIRE reports ([109142d](https://github.com/tks18/pfetl-analytics-studio/commit/109142d5e59ab8101af4f98b33a659f76e5aa8fe))

### [0.1.31](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.30...0.1.31) (2026-11-27)


### Others 🔧

* **hooks:** switch pre-push hook to audit-fast and pylint ([9e14223](https://github.com/tks18/pfetl-analytics-studio/commit/9e14223534e2be8a26e04f3d0bcaedeafa790a40))


### Features 🔥

* **reports:** add Portfolio, Performance, and Currency reports ([debd6be](https://github.com/tks18/pfetl-analytics-studio/commit/debd6bedbdeb1aa89c08259ea6c40363df3218d7))


### Tests 🧪

* **reports:** verify Portfolio, Performance, and Currency reports ([55e0151](https://github.com/tks18/pfetl-analytics-studio/commit/55e01513f5a615cea8126b37afde2272eef7c21d))

### [0.1.30](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.29...0.1.30) (2026-11-27)


### Features 🔥

* **reports:** add Cashflow, Expense, and Income built-in reports ([734074b](https://github.com/tks18/pfetl-analytics-studio/commit/734074b258baf4625a0f101441b2bdb70aa8c458))


### Tests 🧪

* **reports:** verify Cashflow, Expense, and Income reports and exports ([d59d210](https://github.com/tks18/pfetl-analytics-studio/commit/d59d21037a76aaa87f93f02454c8ade0658fd4df))

### [0.1.29](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.28...0.1.29) (2026-11-27)


### Features 🔥

* **reports:** add Monthly, FY, and Wealth built-in report templates ([c1c8c5e](https://github.com/tks18/pfetl-analytics-studio/commit/c1c8c5e0e78de1097eeb1788a8c0537cc11560fd))
* **shell:** enable global filters and async profile-switch spinner ([d73c8fc](https://github.com/tks18/pfetl-analytics-studio/commit/d73c8fc63bb671f73dfe95e5500610e98f7c5bf3))
* **ui:** add 3-col report gallery, period refresh, and export spinner ([b5a9e19](https://github.com/tks18/pfetl-analytics-studio/commit/b5a9e1968eddbab2e73cc7477c511e9b74cf8b5f))


### Tests 🧪

* **reports:** verify built-in report templates and export behavior ([ac62ed0](https://github.com/tks18/pfetl-analytics-studio/commit/ac62ed024202c38659fce5fdc3aa7da14f314c31))

### [0.1.28](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.27...0.1.28) (2026-11-27)


### Build System 🏗

* **deps:** add python-pptx for editable presentation exports ([1b62c84](https://github.com/tks18/pfetl-analytics-studio/commit/1b62c84018e9c34a53a08deb9bf73344293e8815))


### Docs 📃

* **plan:** update Phase 26-32 specs for presentation-deck reports ([76c7035](https://github.com/tks18/pfetl-analytics-studio/commit/76c7035a2fef80c1d5d3d942922f1741fd1589a8))


### Features 🔥

* **reports:** add landscape PDF, chart labels, XLSX, and editable PPTX ([327448c](https://github.com/tks18/pfetl-analytics-studio/commit/327448cf5dfcf6009a0554fbae8bf99a50a22592))
* **ui:** wire browser downloads for PDF, PPTX, XLSX, and chart assets ([bb011b5](https://github.com/tks18/pfetl-analytics-studio/commit/bb011b5503054c9f1ce397652b0027395b072b6c))


### Tests 🧪

* **reports:** verify PDF, XLSX, PPTX, CSV, and chart image exports ([b5c069b](https://github.com/tks18/pfetl-analytics-studio/commit/b5c069b6a8e65a37c5eebc7c058f50129f54ce4d))

### [0.1.27](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.26...0.1.27) (2026-11-27)


### Features 🔥

* **reports:** add report domain models, registry, and runtime ([c5cfd3c](https://github.com/tks18/pfetl-analytics-studio/commit/c5cfd3c8f953b80d3e84d36ec944bd3fce183c34))
* **state:** add saved_reports and report_runs schema v5 tables ([7dce8d3](https://github.com/tks18/pfetl-analytics-studio/commit/7dce8d38f38978c19709cb9964183801252b70fc))
* **ui:** add report preview and run history to Reports page ([f3676a1](https://github.com/tks18/pfetl-analytics-studio/commit/f3676a11e8406b684491c3ec41c192a2c03277e9))


### Tests 🧪

* **reports:** verify block ordering, pinning, and broken blocks ([1ea3dd8](https://github.com/tks18/pfetl-analytics-studio/commit/1ea3dd82da2c5101340079639366ace5271fa876))

### [0.1.26](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.25...0.1.26) (2026-11-27)


### Features 🔥

* **explorer:** add guarded read-only SQL executor and starter packs ([79b9d2c](https://github.com/tks18/pfetl-analytics-studio/commit/79b9d2cc27be9b2e8b8c4060b1026a7ff7fca613))
* **state:** persist saved views and SQL starter packs in sqlite ([a61396e](https://github.com/tks18/pfetl-analytics-studio/commit/a61396ee420d06d19a4af5de925661b56a2e3723))
* **ui:** add Saved Views and Advanced SQL tabs with query editing ([0bb201e](https://github.com/tks18/pfetl-analytics-studio/commit/0bb201e38d1cfda801a231bf056f63c85b8203a7))


### Tests 🧪

* **explorer:** verify saved views, starter packs, and read-only SQL ([ddfe796](https://github.com/tks18/pfetl-analytics-studio/commit/ddfe79686e5aec7bce212ccb71b295b48a1aba56))

### [0.1.25](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.24...0.1.25) (2026-11-27)


### Features 🔥

* **explorer:** add 82-surface catalog browser and query compiler ([8a4db42](https://github.com/tks18/pfetl-analytics-studio/commit/8a4db42047c256be16978a1dc70275fd87f05eeb))
* **semantic:** enrich guided explorer metrics across datasets ([ac6efea](https://github.com/tks18/pfetl-analytics-studio/commit/ac6efeaccaa022520f392dd5604ebc496ba8aaac))
* **shell:** add profile persistence and route-aware filter bar ([29a89f1](https://github.com/tks18/pfetl-analytics-studio/commit/29a89f1bb4656fdc3b3fd2da0f0e0bdb88246a7f))
* **ui:** add Explorer workspace, CSV export, and lot forensics ([131a11b](https://github.com/tks18/pfetl-analytics-studio/commit/131a11ba4d2adab6c72d209be01b37ad0e5cce06))


### Tests 🧪

* **explorer:** verify catalog, query safety, export, and state ([ce7389e](https://github.com/tks18/pfetl-analytics-studio/commit/ce7389ec0a3c70dd31b164d08ca68cac3f89fc31))


### Docs 📃

* **pre-phase-9-pat:** update documentation ([8bcddf0](https://github.com/tks18/pfetl-analytics-studio/commit/8bcddf0588b560a0d25806b72dc7280d8b6e681d))

### [0.1.24](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.23...0.1.24) (2026-11-26)


### Features 🔥

* **operations:** decode archived JSONL traces and retained payloads ([c074984](https://github.com/tks18/pfetl-analytics-studio/commit/c0749846eb9b2ad928ba8580599fb1e94ca416b6))
* **ui:** add Forensics & Evidence tab with stage and ops charts ([3dce243](https://github.com/tks18/pfetl-analytics-studio/commit/3dce243bd4d2af75786c4dc92d1d12fb4af77fcd))


### Tests 🧪

* **operations:** verify JSONL ordering, tree, and payload download ([83894e3](https://github.com/tks18/pfetl-analytics-studio/commit/83894e3ff515fc54d23f71c1b794dd5aad8431f7))

### [0.1.23](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.22...0.1.23) (2026-11-26)


### Features 🔥

* **analytics:** add Phase 20 operations models and queries ([d9aa1c4](https://github.com/tks18/pfetl-analytics-studio/commit/d9aa1c49f5e494ed995125a2a64307adee440ac0))
* **ui:** add Sources, Providers, Failures, and Diff tabs ([cdb0a8b](https://github.com/tks18/pfetl-analytics-studio/commit/cdb0a8bda4412f593e4c7e6e73f0958d34cd6ccc))


### Tests 🧪

* **operations:** add Phase 20 forensic and snapshot diff tests ([9429eef](https://github.com/tks18/pfetl-analytics-studio/commit/9429eef28c82611b570c8f2778e05948ac2a2e8d))

### [0.1.22](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.21...0.1.22) (2026-11-26)


### Features 🔥

* **analytics:** add Phase 19 OperationsAnalytics models and queries ([036e7be](https://github.com/tks18/pfetl-analytics-studio/commit/036e7be38c62228d2e26c522bb992fc54aeeac0e))
* **ui:** add 6 operations charts and 4-tab Operations workspace ([2cf3c95](https://github.com/tks18/pfetl-analytics-studio/commit/2cf3c95f175d38751e459239a4ac389a0d774fad))


### Tests 🧪

* **operations:** add Phase 19 run history and warehouse health tests ([1240ed9](https://github.com/tks18/pfetl-analytics-studio/commit/1240ed9e621bf840e8e0d64c654c7ab4cb511e8c))

### [0.1.21](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.20...0.1.21) (2026-11-26)


### Features 🔥

* **analytics:** add Phase 18 FireAnalytics models and queries ([bd3930e](https://github.com/tks18/pfetl-analytics-studio/commit/bd3930e05b270b605dc7386df34ca9ad325b39b2))
* **semantic:** register non-additive FIRE semantic metrics ([8ba5f6e](https://github.com/tks18/pfetl-analytics-studio/commit/8ba5f6e5ee02a0ff2ff671fb790d936b62ee6371))
* **ui:** add 8 FIRE charts and 3-tab FIRE workspace page ([37cd7d4](https://github.com/tks18/pfetl-analytics-studio/commit/37cd7d4da5e8f5a3372f3181bb1f9d0a6d61100b))


### Tests 🧪

* **analytics:** add Phase 18 FIRE analytics and semantic tests ([e5558f1](https://github.com/tks18/pfetl-analytics-studio/commit/e5558f1ea3a4c83595c4c71dd855c2a79f55b3c7))

### [0.1.20](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.19...0.1.20) (2026-11-26)


### Features 🔥

* **analytics:** add Phase 17 TaxAnalytics models and queries ([da21526](https://github.com/tks18/pfetl-analytics-studio/commit/da21526526e39b28ed6da00ca7da630c301936aa))
* **ui:** add 8 tax charts and Tax workspace page ([f1aa957](https://github.com/tks18/pfetl-analytics-studio/commit/f1aa9575dddc0224ce92532fde75b2e66c62f6b6))


### Tests 🧪

* **analytics:** add unit tests for Phase 17 tax queries ([c254ed8](https://github.com/tks18/pfetl-analytics-studio/commit/c254ed8a1ac40d521b057329560af729e300c8bc))

### [0.1.19](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.18...0.1.19) (2026-11-26)


### Features 🔥

* **analytics:** add market evidence query module for investments ([99d7e69](https://github.com/tks18/pfetl-analytics-studio/commit/99d7e69d59fe7be983b1851d7bf16509d293f437))
* **analytics:** add Phase 16 realized and reconciliation queries ([903a130](https://github.com/tks18/pfetl-analytics-studio/commit/903a130375c3e6be34d68ad91fb4d95b81bc57f3))
* **ui:** add realized, reconciliation, and market evidence views ([1090647](https://github.com/tks18/pfetl-analytics-studio/commit/1090647984d6f81ca235ae75862e3d047b192426))


### Tests 🧪

* **analytics:** add tests for Phase 16 investment queries ([e1c9651](https://github.com/tks18/pfetl-analytics-studio/commit/e1c9651144ab2e4bce2ba5b831d8a3c641477327))

### [0.1.18](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.17...0.1.18) (2026-11-26)


### Features 🔥

* **analytics:** add Phase 14 & 15 queries and lot explorer models ([1039928](https://github.com/tks18/pfetl-analytics-studio/commit/1039928a15e0c84d752721e84023ef73e3860bb4))
* **ui:** add performance, FX, and lot explorer investment views ([885019c](https://github.com/tks18/pfetl-analytics-studio/commit/885019ce0d72e3ee013504b8c207f0bee3381dab))


### Tests 🧪

* **analytics:** add tests for Phase 14 & 15 investment queries ([6fa6f74](https://github.com/tks18/pfetl-analytics-studio/commit/6fa6f74c4aa7df379bdb32a09947d31184aa287b))

### [0.1.17](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.16...0.1.17) (2026-11-26)


### Features 🔥

* **analytics:** implement Phase 14 investment queries and models ([cfa9bcb](https://github.com/tks18/pfetl-analytics-studio/commit/cfa9bcba7ea3a2e0cf257c2e593a4bff3aae05c1))
* **semantic:** add investment performance, benchmark, and FX metrics ([94d409c](https://github.com/tks18/pfetl-analytics-studio/commit/94d409c462d13c7f5028c05f4b4b58e530d33eda))
* **ui:** add performance, benchmark, FX, and concentration views ([8b00428](https://github.com/tks18/pfetl-analytics-studio/commit/8b00428224d0e49a98832ddfa07181014bedef71))


### Tests 🧪

* **analytics:** add unit tests for Phase 14 investment queries ([2d6427b](https://github.com/tks18/pfetl-analytics-studio/commit/2d6427b949dc267884c4f53b392838f6a3dde444))

### [0.1.16](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.15...0.1.16) (2026-11-25)


### Features 🔥

* **investments:** add tax-loss harvest, alpha chart, and table search ([a7ac107](https://github.com/tks18/pfetl-analytics-studio/commit/a7ac107f9498c99aa6b082dc1d8b88485938709d))

### [0.1.15](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.14...0.1.15) (2026-11-25)


### Bug Fixes 🛠

* **investments:** add Benchmark Alpha label, and unique KPIs ([849a271](https://github.com/tks18/pfetl-analytics-studio/commit/849a271c92f410bbeb1f0e80d9ee43877207a525))

### [0.1.14](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.13...0.1.14) (2026-11-25)


### Bug Fixes 🛠

* **wealth,household:** wire global currency filter and savings chart ([55a8ae6](https://github.com/tks18/pfetl-analytics-studio/commit/55a8ae600d0915fb70e9601c91f14829fe04e026))


### Features 🔥

* **investments,ui:** add Overview & Allocation page, charts, and tests ([0941a5b](https://github.com/tks18/pfetl-analytics-studio/commit/0941a5bedebd0e76383453b7876603dbe7c7ac78))
* **investments:** add 9-mart semantic registry and analytics service ([a1abc1b](https://github.com/tks18/pfetl-analytics-studio/commit/a1abc1b2562408b0bb6630c1c4e069c71b230306))

### [0.1.13](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.12...0.1.13) (2026-11-25)


### Features 🔥

* **analytics:** add Household and WealthAnalytics read-only services ([5b3acb6](https://github.com/tks18/pfetl-analytics-studio/commit/5b3acb6bfd056fdd15d1695c41458df893ffab7f))
* **semantic:** register Wealth, budget, cashflow, and Silver datasets ([3c47dd0](https://github.com/tks18/pfetl-analytics-studio/commit/3c47dd0f0a30a49f25b534c9af5c503130b1d772))
* **ui:** add Household tabs, Wealth page, charts, and sticky shell UX ([c1c90c7](https://github.com/tks18/pfetl-analytics-studio/commit/c1c90c7b731bc94d6c90cd0d037a42eb6930afc8))


### Tests 🧪

* **domain:** add Household, Wealth, semantic, and UX regression tests ([6b80641](https://github.com/tks18/pfetl-analytics-studio/commit/6b80641dd49350fa92057032082f7497e62c538d))

### [0.1.12](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.11...0.1.12) (2026-11-25)


### Features 🔥

* **analytics:** add Household budget, cashflow, and tx explorer ([710bb96](https://github.com/tks18/pfetl-analytics-studio/commit/710bb96705e4acb12a34e35c11d0a578b8df2312))
* **household:** add Budget, Cashflow, Tx Explorer, and sticky rail ([621a19e](https://github.com/tks18/pfetl-analytics-studio/commit/621a19e3bd71688d85bed8b2a4006238fcadc9a4))
* **semantic:** register budget, cashflow, and transfer drill datasets ([8c6cad2](https://github.com/tks18/pfetl-analytics-studio/commit/8c6cad27566ca053ebc8e270724290ecb08b4bc9))


### Tests 🧪

* **household:** add budget, cashflow, transfer, and UX regression tests ([2ed61d7](https://github.com/tks18/pfetl-analytics-studio/commit/2ed61d78f0599557eeb818e6413f4f8ba2afbcde))

### [0.1.11](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.10...0.1.11) (2026-11-25)


### Features 🔥

* **analytics:** add HouseholdAnalytics budget, cashflow, and transfers ([15e9cb3](https://github.com/tks18/pfetl-analytics-studio/commit/15e9cb39d825326dfa4eb4eafdb827f680822d1b))
* **household:** add Budget & Cashflow charts, tables, and sticky rail ([24d48ae](https://github.com/tks18/pfetl-analytics-studio/commit/24d48ae14322e11880e2d96ac98dd4be450bbfb3))
* **semantic:** register budget, cashflow, and transfer drill datasets ([007c70b](https://github.com/tks18/pfetl-analytics-studio/commit/007c70b854b8c62a348bc9b958f1252bbe95c686))


### Tests 🧪

* **household:** add budget, cashflow, transfer, and UX regression tests ([ee2f177](https://github.com/tks18/pfetl-analytics-studio/commit/ee2f1774bb45da946aef1dfbfd7ca3f563e774c0))

### [0.1.10](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.9...0.1.10) (2026-11-25)


### Features 🔥

* **analytics:** add HouseholdAnalytics expense summary and Silver drill ([389fd7a](https://github.com/tks18/pfetl-analytics-studio/commit/389fd7ae21c894d735506747f5f6bd611546be87))
* **household:** add Expense charts, numeric sort, and sticky shell UX ([f0030ab](https://github.com/tks18/pfetl-analytics-studio/commit/f0030ab56fb91af5875cb0787fcae52388b2e162))
* **semantic:** register expense drill dataset and core/real metrics ([1034ccb](https://github.com/tks18/pfetl-analytics-studio/commit/1034ccb53ef395fb0913599c92d19bf023fdda1b))


### Tests 🧪

* **household:** add Expense service, semantic, and UX regression tests ([09f668c](https://github.com/tks18/pfetl-analytics-studio/commit/09f668c1ff7bb08d6bf948bb668ff40501507427))

### [0.1.9](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.8...0.1.9) (2026-11-25)


### Docs 📃

* add phase 8 patch fixes plan ([f6f110a](https://github.com/tks18/pfetl-analytics-studio/commit/f6f110ab8296df7a91326db238b32261b9f12216))


### Bug Fixes 🛠

* **analytics:** reuse sessions, CatalogSnapshot, and Income denominators ([b6f269e](https://github.com/tks18/pfetl-analytics-studio/commit/b6f269edac0566960bc3b75bb7f19d66772a9883))
* **session:** separate analytical vs historical runs and check freshness ([5137356](https://github.com/tks18/pfetl-analytics-studio/commit/5137356e8b2b6334f48a76c1e527ebe4bd97da94))


### Features 🔥

* **data:** add DuckDBSession and immutable CatalogSnapshot ([e911bfb](https://github.com/tks18/pfetl-analytics-studio/commit/e911bfb2cfc7d26a1ea439a77ffac02707932808))
* **ui:** add chart primitives, color roles, and non-blocking lazy pages ([f96ad74](https://github.com/tks18/pfetl-analytics-studio/commit/f96ad7499432558630c216126d7ca7ba37972612))


### Tests 🧪

* **foundation:** add session, catalog, denominator, and chart tests ([6e2b87b](https://github.com/tks18/pfetl-analytics-studio/commit/6e2b87b994a1fbd74c699c7a63ba1fd1b1ec89a1))

### [0.1.8](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.7...0.1.8) (2026-11-25)


### Features 🔥

* **analytics:** implement HouseholdAnalytics income service ([e652bea](https://github.com/tks18/pfetl-analytics-studio/commit/e652beab2a4bd9a0a5ca6322109ebd10a5374750))
* **household:** add Income charts and Silver transaction drill ([3d9119c](https://github.com/tks18/pfetl-analytics-studio/commit/3d9119c67b560adef09d48e83d65a4992d649e04))
* **semantic:** register income drill dataset and income metrics ([13a06f1](https://github.com/tks18/pfetl-analytics-studio/commit/13a06f1a33026726d1cfa09042c820689f7aa525))


### Tests 🧪

* **household:** add Household Income service and chart tests ([16ff8c6](https://github.com/tks18/pfetl-analytics-studio/commit/16ff8c6a157e618620b09bac18e4f9adc28df0e9))

### [0.1.7](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.6...0.1.7) (2026-11-25)


### Features 🔥

* **analytics:** implement OverviewService with Gold/Meta queries ([41008cc](https://github.com/tks18/pfetl-analytics-studio/commit/41008cc5b7ae30db6170efb1cdcde15cb9139562))
* **overview:** wire Overview cockpit page, attribution bridge ([a33e24a](https://github.com/tks18/pfetl-analytics-studio/commit/a33e24a852a1a71ca59b51c0d472fb9413447e32))
* **semantic:** add period catalog options and comparison modes ([6336cd1](https://github.com/tks18/pfetl-analytics-studio/commit/6336cd1bd172a7baa7b77cb785e2b90060e085b2))
* **ui:** modernize dark cockpit cards, Plotly charts ([d6d5678](https://github.com/tks18/pfetl-analytics-studio/commit/d6d5678f6641a9c3f543c850e0f1424a254feb6a))


### Tests 🧪

* **overview:** add Overview service integration tests ([350eb9f](https://github.com/tks18/pfetl-analytics-studio/commit/350eb9fc5d897f83cab53291bbd7f9f352488fdb))

### [0.1.6](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.5...0.1.6) (2026-11-24)


### Features 🔥

* **shell:** add local profile picker, 9 routes, and dark shell ([e9563e1](https://github.com/tks18/pfetl-analytics-studio/commit/e9563e1f20630f8824b209f6e07bd95b5fdb5f46))
* **ui:** implement Core-aligned dark theme and reusable UI widgets ([d70b559](https://github.com/tks18/pfetl-analytics-studio/commit/d70b5593541bc86871c4f97e00d390d7f71ae4ee))


### Code Refactoring 🖌

* **tests:** organize domain suites into mirrored test packages ([c1f0a98](https://github.com/tks18/pfetl-analytics-studio/commit/c1f0a989b3e9087401624d1d7432ebf8043ef451))


### Tests 🧪

* **shell:** add UI, page shell, and interactive profile picker tests ([6334b6c](https://github.com/tks18/pfetl-analytics-studio/commit/6334b6c7c6888f8f5205349581ed9e3faa1222d1))

### [0.1.5](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.4...0.1.5) (2026-11-24)


### Features 🔥

* **data:** implement bounded run-keyed in-memory query cache ([43028a8](https://github.com/tks18/pfetl-analytics-studio/commit/43028a8f7c2a05292e80c0e9d548f8a2ea37080d))
* **semantic:** implement periods, filters, datasets, and metrics ([7529aff](https://github.com/tks18/pfetl-analytics-studio/commit/7529aff57327dfa959ae87836ca745edd0af11bb))


### Tests 🧪

* **semantic:** add period, filter, metric, and cache tests ([9afc35d](https://github.com/tks18/pfetl-analytics-studio/commit/9afc35dc1ea03c600a42975b8e34f8914a911604))


### Styling 🎨

* **tests:** format existing test suite with ruff ([44955bd](https://github.com/tks18/pfetl-analytics-studio/commit/44955bd1f275bf6e1850f5aafe373ef8f94e354e))

### [0.1.4](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.3...0.1.4) (2026-11-24)


### Features 🔥

* **app:** add compatibility and provenance summary card ([184ce2d](https://github.com/tks18/pfetl-analytics-studio/commit/184ce2dd30d9c994760eb86bd8362d04f6d6a277))
* **data:** implement 82-surface catalog, provenance, drift, and logs ([cef7d3f](https://github.com/tks18/pfetl-analytics-studio/commit/cef7d3fcf1aeabbd15adc6b7c2d8f3126df9c48e))


### Tests 🧪

* **catalog:** add 82-surface fixtures and compatibility tests ([42805f9](https://github.com/tks18/pfetl-analytics-studio/commit/42805f964cd3e7c65b654dc6aa3bb8731941c3db))

### [0.1.3](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.2...0.1.3) (2026-11-24)


### Features 🔥

* **data:** implement read-only duckdb and control plane gateways ([fd078c0](https://github.com/tks18/pfetl-analytics-studio/commit/fd078c09fa3cca8d521199177996f383950ee703))


### Tests 🧪

* **data:** add read-only gateway and lock isolation tests ([068dfdc](https://github.com/tks18/pfetl-analytics-studio/commit/068dfdc4c8103d24d23dffbc173a9baa81ac1d68))
* **fixtures:** add synthetic test database generation fixture ([99a6044](https://github.com/tks18/pfetl-analytics-studio/commit/99a604476e630c6c4d0b233bab07e9455f4a2fef))

### [0.1.2](https://github.com/tks18/pfetl-analytics-studio/compare/0.1.1...0.1.2) (2026-11-24)


### Features 🔥

* **app:** add profile cli arguments and presentation cards ([6732c4d](https://github.com/tks18/pfetl-analytics-studio/commit/6732c4d76d642953bc13048f505f605f9b2b7c5a))
* **profile:** implement profile resolution and studio state store ([e99901a](https://github.com/tks18/pfetl-analytics-studio/commit/e99901a74b8fcbc66793fb0733808fcb0a223246))


### Tests 🧪

* **fixtures:** mirror package structure and add profile fixtures ([dd3ad12](https://github.com/tks18/pfetl-analytics-studio/commit/dd3ad1230f1d19a8828a7688822cbdbecd013300))
* **profile:** add profile, state persistence, and smoke tests ([428b092](https://github.com/tks18/pfetl-analytics-studio/commit/428b092f59a94b872a3fb3b2e84d6e74c2e3e964))


### Build System 🏗

* **dev:** add tkreload and configure development task ([be85095](https://github.com/tks18/pfetl-analytics-studio/commit/be850950e223e8cb88cb13e6d9f46171e3522c37))


### Styling 🎨

* **versionrc:** format version tracking configuration ([b192e00](https://github.com/tks18/pfetl-analytics-studio/commit/b192e0048dc27756d802b048702eeb14c16f87fc))


### Others 🔧

* fix versionrc script ([3a2edb9](https://github.com/tks18/pfetl-analytics-studio/commit/3a2edb9c87b8eed2433bb59a6a0d1160786f1721))
* update githooks ([0b4c282](https://github.com/tks18/pfetl-analytics-studio/commit/0b4c2828bde09877af20bef5f9aecc881a896ed3))

### [0.1.1](https://github.com/tks18/pfetl-analytics-studio/compare/v0.1.0...v0.1.1) (2026-11-24)


### Bug Fixes 🛠

* **ci:** resolve pforge-cli from PyPI registry for CI environments ([ae9fdc3](https://github.com/tks18/pfetl-analytics-studio/commit/ae9fdc31057180a3ea38cb34ea08b190bfce9221))


### Build System 🏗

* **deps:** bump pforge-cli to 0.1.2 and configure release flow ([017452c](https://github.com/tks18/pfetl-analytics-studio/commit/017452c94a35aeb172bd6111ce19731908cd44f0))
* **package.json:** add git commit script ([ffd4a73](https://github.com/tks18/pfetl-analytics-studio/commit/ffd4a736e4787c4f4a1620fce26d27b13c957bc8))


### Others 🔧

* bring scripts for ci tooling ([f8f54dc](https://github.com/tks18/pfetl-analytics-studio/commit/f8f54dc0ff50c8aea87f5ba9d77920398d73bc0e))
* **ci:** remove ci.yml workflow ([b0d3952](https://github.com/tks18/pfetl-analytics-studio/commit/b0d3952bcd83d027e486db09db29d6c161232910))
* **planning:** add plan docs ([903548f](https://github.com/tks18/pfetl-analytics-studio/commit/903548f3cadeb7ca165d56b5579469d19842886c))

## [0.1.0] - 2026-11-24

### Others 🔧
- initial repository bootstrap and quality baseline ([09789da](commit/09789da))

All notable changes to this project will be documented in this file.


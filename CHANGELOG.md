# Changelog

All notable changes to this project will be documented in this file. See [standard-version](https://github.com/conventional-changelog/standard-version) for commit guidelines.

### [2.1.4](https://github.com/tks18/pfetl-analytics-studio/compare/2.1.3...2.1.4) (2026-12-24)


### Bug Fixes 🛠

* **core-integration:** verify live Core version before pipeline run ([c3e5e15](https://github.com/tks18/pfetl-analytics-studio/commit/c3e5e155e5e004248639ef764c1a41b6fa9661f5))
* **installer:** preserve exact PATH type, tokens, and upgrade safety ([2e50b52](https://github.com/tks18/pfetl-analytics-studio/commit/2e50b52a0f61a84575d38c48c35889b702837b0e))
* **tray:** handle startup errors, overlap, and job handle cleanup ([d928741](https://github.com/tks18/pfetl-analytics-studio/commit/d9287410dbfb945d643abda145b537f2cbf79d4f))


### Tests 🧪

* **distribution:** cover job cleanup, tray errors, and win32 names ([07435d5](https://github.com/tks18/pfetl-analytics-studio/commit/07435d5ed8e44be25aada31a6a2d2e55cbc6b3cb))


### Docs 📃

* **readme:** update studio release documentation ([15b9a31](https://github.com/tks18/pfetl-analytics-studio/commit/15b9a3162ff8db58ebcbd5e2689c348defb5dd9e))

### [2.1.3](https://github.com/tks18/pfetl-analytics-studio/compare/2.1.2...2.1.3) (2026-12-24)


### Build System 🏗

* **windows:** add onedir spec, installer, and portable zip ([f82e54d](https://github.com/tks18/pfetl-analytics-studio/commit/f82e54d204368c86a091114e95ad6ac529f72a4d))


### Performance Improvements 🏎

* **cli:** defer heavy imports and route tray to console exe ([44c5082](https://github.com/tks18/pfetl-analytics-studio/commit/44c508263e50c8c67ed5ef86d2ae841346034670))


### Features 🔥

* **core-integration:** add auto discovery and dual-bundle support ([0af1046](https://github.com/tks18/pfetl-analytics-studio/commit/0af1046dfd670fef86aec9d4f35f017d276eee29))


### Tests 🧪

* **distribution:** cover lazy cli, tray routing, and discovery ([089fe58](https://github.com/tks18/pfetl-analytics-studio/commit/089fe585bcdae5a8cb1bb11164113c522fea3328))


### Docs 📃

* **readme:** document windows installer, portable zip, and cli ([5fdb3f1](https://github.com/tks18/pfetl-analytics-studio/commit/5fdb3f19b3d9001de4ac236a0667b2aaf1f210c1))

### [2.1.2](https://github.com/tks18/pfetl-analytics-studio/compare/2.1.1...2.1.2) (2026-12-23)


### Docs 📃

* update readme for LTS release ([d951de6](https://github.com/tks18/pfetl-analytics-studio/commit/d951de65a4548f834e4cb65c324e456e383dc0fe))

### [2.1.1](https://github.com/tks18/pfetl-analytics-studio/compare/2.1.0...2.1.1) (2026-12-23)


### Bug Fixes 🛠

* **core-integration:** enforce schema check and profile isolation ([9d028ad](https://github.com/tks18/pfetl-analytics-studio/commit/9d028adc2929381db0c8f96713108d59841b0833))
* **ui:** gate diagnostics and guard mutations during refresh ([881dcc8](https://github.com/tks18/pfetl-analytics-studio/commit/881dcc839b0dfa2591cad106b238acd75f4225a1))


### Tests 🧪

* **core-integration:** cover compatibility, isolation, and symlinks ([382645d](https://github.com/tks18/pfetl-analytics-studio/commit/382645d972ac7acac489a5542532633f0794d731))

## [2.1.0](https://github.com/tks18/pfetl-analytics-studio/compare/2.0.3...2.1.0) (2026-12-23)


### Build System 🏗

* change the build name in the spec file ([88582a1](https://github.com/tks18/pfetl-analytics-studio/commit/88582a1a70af5db24c9d0fcaf5e7ffe371a45221))


### Docs 📃

* **readme:** document core execution integration and lifecycle ([fda990d](https://github.com/tks18/pfetl-analytics-studio/commit/fda990d89294a2e7f8a3a6a24f7e2ed4d0642c27))


### Features 🔥

* **core-integration:** add domain models and version parser ([ea4902e](https://github.com/tks18/pfetl-analytics-studio/commit/ea4902e92476a384c1ed189637ac05176174fffd))
* **core-integration:** add process policy, ownership, and prefs ([cf88220](https://github.com/tks18/pfetl-analytics-studio/commit/cf88220b185ad51f9413a3473c68e31ef7612813))
* **core-integration:** add progress tracker and diagnostics ([8f1cffc](https://github.com/tks18/pfetl-analytics-studio/commit/8f1cffccba567c4de79473cb02b86d8d289939b3))
* **core-integration:** add resolver, preflight, and coordinator ([7fe530c](https://github.com/tks18/pfetl-analytics-studio/commit/7fe530c72056b27ac79da790a2c2b3f03ef66b6e))
* **core-integration:** pin hosted refreshes to parent host ([bcd8486](https://github.com/tks18/pfetl-analytics-studio/commit/bcd8486d5f90f77813e65c2208cbc747cb4f75c6))
* **data:** add scoped operation lease gate and profile reload ([a288b3a](https://github.com/tks18/pfetl-analytics-studio/commit/a288b3aae98bfa0543780bb2674ac39bca2fd986))
* **lifecycle:** wire tray ownership, breakaway, and interlock ([59964a8](https://github.com/tks18/pfetl-analytics-studio/commit/59964a8b6d4c5a20b1708ca25b494ca5a74fb99d))
* **ui:** add core controls, setup dialog, and busy log shell ([9d707c6](https://github.com/tks18/pfetl-analytics-studio/commit/9d707c64b90fe815cf4def82c681783f6cddf21b))
* **ui:** add hosted info dialog and switch-to-core button ([2fe13e9](https://github.com/tks18/pfetl-analytics-studio/commit/2fe13e91e335a83b5cb3dba01811e44b3af148ee))
* **ui:** add pipeline console and multi-phase progress view ([04bcc64](https://github.com/tks18/pfetl-analytics-studio/commit/04bcc64007092c4cbdc2b5b1858342852aae9fc4))


### Tests 🧪

* **core-integration:** add unit, fixture, and interlock tests ([e2d78a4](https://github.com/tks18/pfetl-analytics-studio/commit/e2d78a46ad898552e5294250b1a7265f12d2cd55))
* **core-integration:** cover parent host pinning and focus ([277a0c9](https://github.com/tks18/pfetl-analytics-studio/commit/277a0c955272a302326d57fd8641bfd0f3c7ab10))
* **core-integration:** cover progress tracker and diagnostics ([d7cd0a8](https://github.com/tks18/pfetl-analytics-studio/commit/d7cd0a80c93b19d9e0455624b4f7642e18bc3775))

### [2.0.3](https://github.com/tks18/pfetl-analytics-studio/compare/2.0.2...2.0.3) (2026-12-22)


### Bug Fixes 🛠

* **catalog:** align tax summary contract with canonical schema ([4883b98](https://github.com/tks18/pfetl-analytics-studio/commit/4883b9823ee907a5fbc2aad9d2b2bced717dc56b))
* **explorer:** preserve null latest values and incomplete sums ([2529fbc](https://github.com/tks18/pfetl-analytics-studio/commit/2529fbcbf5e9223a6e6bc80914d9bd4b636091e7))
* **investments:** preserve null liquidation-adjusted xirr ([4e748b3](https://github.com/tks18/pfetl-analytics-studio/commit/4e748b30a1a4dc2b94f4f2cb6dce6962d357f978))
* **investments:** qualify liquidation-adjusted xirr labels ([58f23b2](https://github.com/tks18/pfetl-analytics-studio/commit/58f23b2bae357b45f9dcc882ab5bfd80df412e9f))
* **labels:** align return, fire, and harvesting terminology ([9872b83](https://github.com/tks18/pfetl-analytics-studio/commit/9872b83dde2be120a42758e71bcc9e2f48b46043))
* **publication:** enforce minimum published core version ([88f7d5a](https://github.com/tks18/pfetl-analytics-studio/commit/88f7d5a5e622794aa0109e54f1e22b2cd81568b0))
* **reports:** align tax, performance, and fire templates ([33a43d5](https://github.com/tks18/pfetl-analytics-studio/commit/33a43d57c4fda9e6758b2a8a67fd5a3bdbedb9e3))
* **semantic:** replace dropped tax alias metric references ([991d874](https://github.com/tks18/pfetl-analytics-studio/commit/991d8740f317cd4ddd2c048568dff247e556916e))
* **tax-charts:** preserve null liabilities and exclude credits ([7a34842](https://github.com/tks18/pfetl-analytics-studio/commit/7a348422c08d949e59c0a26f91cbdb16421ed361))
* **tax:** normalize fy input and scope historical reports ([6032db3](https://github.com/tks18/pfetl-analytics-studio/commit/6032db3a58c36529474ba1ddbc2c7fb7cd7b81ce))
* **tax:** use canonical tax bridge and dated liquidation tax ([5754d93](https://github.com/tks18/pfetl-analytics-studio/commit/5754d934d6426388d5c37ad7cc04bc8bcebacf92))


### Tests 🧪

* **finance:** cover chart nulls, latest nulls, and fy scope ([d8fc60a](https://github.com/tks18/pfetl-analytics-studio/commit/d8fc60a4bfa5825cd50fe14e18166cde71ce0361))
* **finance:** cover tax bridge, liquidation, and nulls ([943d0be](https://github.com/tks18/pfetl-analytics-studio/commit/943d0bec6c71ce6f5a84e5f09671674ae3d9b417))

### [2.0.2](https://github.com/tks18/pfetl-analytics-studio/compare/2.0.1...2.0.2) (2026-12-21)


### Bug Fixes 🛠

* **publication:** enforce latest commit consistency checks ([8d8bc29](https://github.com/tks18/pfetl-analytics-studio/commit/8d8bc291894418bb8c8b5da3d0781098b8a74bab))
* **reports:** guard render against inconsistent snapshots ([50fb148](https://github.com/tks18/pfetl-analytics-studio/commit/50fb1489133da9b63c72c3e2739450a55e97bfa8))
* **ui:** block warehouse routes on publication mismatch ([7679490](https://github.com/tks18/pfetl-analytics-studio/commit/7679490e5407c41a5fdf9bdd43b31b8f89370a0c))


### Tests 🧪

* **publication:** cover interrupted commits and recovery ([d045b8c](https://github.com/tks18/pfetl-analytics-studio/commit/d045b8cde9f8734794d299db57dd9b74bf14a79f))

### [2.0.1](https://github.com/tks18/pfetl-analytics-studio/compare/2.0.0...2.0.1) (2026-12-21)


### Bug Fixes 🛠

* **catalog:** support optional publication state verification ([98d06d5](https://github.com/tks18/pfetl-analytics-studio/commit/98d06d5612e90d157b1aa18c743c83ea03008c5d))
* **lock:** probe os lock ownership instead of file existence ([4d7cd6c](https://github.com/tks18/pfetl-analytics-studio/commit/4d7cd6cd62c99d78393c1b50b511403d710cb900))
* **overview:** suppress automatic mom delta on multi-month ([5839a61](https://github.com/tks18/pfetl-analytics-studio/commit/5839a6110dd3da854b2a54a32339ae90c85664b4))
* **profile:** anchor relative paths and guard ambiguous dirs ([dcba42e](https://github.com/tks18/pfetl-analytics-studio/commit/dcba42eb7e32a6e6383f01445979609ceb2c7288))
* **reports:** export xlsx strings literally without formulas ([0d68604](https://github.com/tks18/pfetl-analytics-studio/commit/0d68604684e2462c19279771753e8183c0ca5e40))


### Tests 🧪

* **portability:** remove branch and os-mutation assumptions ([cc85cd9](https://github.com/tks18/pfetl-analytics-studio/commit/cc85cd93fae6e1c6d9ec665912d50b652737aa61))

## [2.0.0](https://github.com/tks18/pfetl-analytics-studio/compare/1.5.4...2.0.0) (2026-12-20)


### Bug Fixes 🛠

* **tray:** kill spawned server via Windows Job Object ([fb80e03](https://github.com/tks18/pfetl-analytics-studio/commit/fb80e03f0cea2c921e96fb048c32786a4429df86))


### Tests 🧪

* **fire:** assert milestone bullet values and empty state ([d4df0c6](https://github.com/tks18/pfetl-analytics-studio/commit/d4df0c6902dbaf8e3000c6ffdc960071ff332a30))
* **pages:** add unit tests for narrative summaries ([a10dccd](https://github.com/tks18/pfetl-analytics-studio/commit/a10dccdfa7b494a0c65d5beeb43f528226ca359b))
* **ui:** assert dumbbell endpoints, drift order, and dot plot ([3635bab](https://github.com/tks18/pfetl-analytics-studio/commit/3635bab2fa56a6809b930aa4328031c0b82c7f1c))
* **ui:** cover Pareto, benchmark shading, LTCG, and ops charts ([ada72d3](https://github.com/tks18/pfetl-analytics-studio/commit/ada72d36d06642f501a6138f7bde2c3a69283c6c))


### Others 🔧

* **investments:** allow >1500 lines for pylint check ([10f9382](https://github.com/tks18/pfetl-analytics-studio/commit/10f93821df0f12b016ee8522a84bb0eb11364129))


### Features 🔥

* **fire:** add top summary banners across all 3 tabs ([497a567](https://github.com/tks18/pfetl-analytics-studio/commit/497a56742d23e40f17e6b3b8da777b56957be35a))
* **fire:** convert corpus targets chart to milestone bullet ([a9d0569](https://github.com/tks18/pfetl-analytics-studio/commit/a9d056943010a947be562413e58dc0da9e7b71b4))
* **household:** add Pareto cumulative % line to spending bars ([f66a151](https://github.com/tks18/pfetl-analytics-studio/commit/f66a151f54a28e3ca2e5fcc430e01fc300330e49))
* **household:** add top summary banners for all main tabs ([5fce237](https://github.com/tks18/pfetl-analytics-studio/commit/5fce237091af06e2e411102bba6688b8b99267f3))
* **household:** convert budget target vs actual to dumbbell ([ca0d50b](https://github.com/tks18/pfetl-analytics-studio/commit/ca0d50b72882fd906ae89217306294ac018f9c75))
* **investments:** add top summary banners across 5 tabs ([0914f4f](https://github.com/tks18/pfetl-analytics-studio/commit/0914f4f298b368ad1ce3c8265593822f992e0982))
* **investments:** convert target drift chart to dumbbell ([85772d7](https://github.com/tks18/pfetl-analytics-studio/commit/85772d7c9d6cb6325fe71ca0722f5d0ba38e65d6))
* **investments:** shade XIRR vs BM and add LTCG lollipop ([b91d4d6](https://github.com/tks18/pfetl-analytics-studio/commit/b91d4d6a6d920f6d5ab0a344bc1aed302425fb4f))
* **operations:** add duration median line and sync % hover ([175fc79](https://github.com/tks18/pfetl-analytics-studio/commit/175fc791cc407abcc0c0c8b42ebe3993bc0421f1))
* **operations:** add top summary banners across 4 tabs ([83bced9](https://github.com/tks18/pfetl-analytics-studio/commit/83bced9bf0d6154caccd129636ab1298fe6712a4))
* **overview:** add measurable top summary banner ([868f71a](https://github.com/tks18/pfetl-analytics-studio/commit/868f71acdf49ff79ee68c9f36e959db82df59e9b))
* **overview:** convert asset split chart to dumbbell ([e116c63](https://github.com/tks18/pfetl-analytics-studio/commit/e116c63695c0f32ecf9975b0b5a9d9133eb1b747))
* **shell:** add subtle shan.tk GitHub link in sidebar footer ([aa9ae07](https://github.com/tks18/pfetl-analytics-studio/commit/aa9ae070f8b767a01a98622082c2259de7986fed))
* **tax:** add top summary banners across main tax tabs ([e230a8c](https://github.com/tks18/pfetl-analytics-studio/commit/e230a8ccbeaf9b185fac93e4b3a2a8b4495c7827))
* **tax:** convert effective tax rate chart to dot plot ([e94c9e5](https://github.com/tks18/pfetl-analytics-studio/commit/e94c9e52b72c8d4b48c600c3faffa7fdfa096d0c))
* **ui:** add summary_banner component for top page takeaways ([b42ad56](https://github.com/tks18/pfetl-analytics-studio/commit/b42ad56e1bc9fc7fc19333e78dd7884cb3be9103))
* **wealth:** add measurable top summary banner ([69fb561](https://github.com/tks18/pfetl-analytics-studio/commit/69fb56115dce94bd447b3b39d153da724eeb356a))
* **wealth:** convert savings vs market chart to dumbbell ([0e7681e](https://github.com/tks18/pfetl-analytics-studio/commit/0e7681ef314be1bf2f5378b8926807fcfb22fec9))


### Docs 📃

* **freeze:** add future ideas quarantine and maintenance policy ([21381fb](https://github.com/tks18/pfetl-analytics-studio/commit/21381fbf6d708a4e059b3a37686e60123674e613))
* update readme for final stable release ([9f0ca92](https://github.com/tks18/pfetl-analytics-studio/commit/9f0ca9261dcf89f7b3195ddb94e1766c6b818e48))

### [1.5.4](https://github.com/tks18/pfetl-analytics-studio/compare/1.5.3...1.5.4) (2026-12-18)


### Docs 📃

* add page / kpi reorganization docs ([25aa2fb](https://github.com/tks18/pfetl-analytics-studio/commit/25aa2fbe6b0b7295ba566e2eb8991c9db3b3119e))


### Features 🔥

* **explorer:** rename explorer tabs and reorder catalog charts ([3156459](https://github.com/tks18/pfetl-analytics-studio/commit/31564597069211cf1d3942d13ff25f1d06eb2a23))
* **fire:** reorganize FIRE tabs, KPIs, sandbox, and charts ([b25f8ea](https://github.com/tks18/pfetl-analytics-studio/commit/b25f8ea6e07787aaf68f687460f0d0571a6e7b6e))
* **household:** reorder and relabel household analytics KPIs ([ee5b2ff](https://github.com/tks18/pfetl-analytics-studio/commit/ee5b2ff805c6dd5ba635b9623de0213474911550))
* **household:** reorganize household tabs, charts, and ledger labels ([1e5f0a9](https://github.com/tks18/pfetl-analytics-studio/commit/1e5f0a9091e7b8a0eb5a73069d2ce40f956d236e))
* **investments:** reorder and relabel investment KPIs ([6aa4b67](https://github.com/tks18/pfetl-analytics-studio/commit/6aa4b67a7d0f0fe958e3c6c6588268001782afa4))
* **investments:** reorganize investment tabs and 43 charts ([1a7a3b8](https://github.com/tks18/pfetl-analytics-studio/commit/1a7a3b86618de590f25eea7ab3613c1a2e16e08c))
* **operations:** reorganize operations tabs, KPIs, and 17 charts ([548de78](https://github.com/tks18/pfetl-analytics-studio/commit/548de78436bce2db110cd91fce6ad1413bcdf266))
* **overview:** reorder and relabel overview KPIs and charts ([6295cdc](https://github.com/tks18/pfetl-analytics-studio/commit/6295cdcb846635f587aa1f545588e90ad30238e2))
* **reports:** add display_order sorting and rename gallery tabs ([a687816](https://github.com/tks18/pfetl-analytics-studio/commit/a6878165701a90db7d565134f6d0b780bf7fdcc1))
* **reports:** reorder core, household, and wealth templates ([3088729](https://github.com/tks18/pfetl-analytics-studio/commit/30887295720bd33a6c883e0757f1f1e5dce97547))
* **reports:** reorder investment, tax, fire, and ops templates ([ec89375](https://github.com/tks18/pfetl-analytics-studio/commit/ec89375080553322ef1f313cadfd3f502b23f5be))
* **tax:** reorganize tax tabs, KPIs, and 22 charts ([e37784c](https://github.com/tks18/pfetl-analytics-studio/commit/e37784c8f22f96c4a0ce9326042db146a52e4440))
* **wealth:** reorder and relabel wealth KPIs and charts ([34e129d](https://github.com/tks18/pfetl-analytics-studio/commit/34e129d6612f97f586f1af266e8322fec23ccda5))


### Others 🔧

* **planning:** remove page-reorganization planning docs ([47d871b](https://github.com/tks18/pfetl-analytics-studio/commit/47d871b54ba679fde0a979cf83ca96eca3d1601f))

### [1.5.3](https://github.com/tks18/pfetl-analytics-studio/compare/1.5.2...1.5.3) (2026-12-16)


### Docs 📃

* **planning:** add code-grounded archaeology and migration map ([4df09fe](https://github.com/tks18/pfetl-analytics-studio/commit/4df09fe676569def5084bfc35dcb0eb93387e466))
* **planning:** add code-grounded archaeology and migration map ([ccff550](https://github.com/tks18/pfetl-analytics-studio/commit/ccff550cb75fad28e639faaead700165aa9850ba))
* **planning:** add structural refactor phase specifications ([0502caa](https://github.com/tks18/pfetl-analytics-studio/commit/0502caa478e768947d05afbbd5e799adbe35f7fb))
* **planning:** add structural refactor phase specifications ([abaa403](https://github.com/tks18/pfetl-analytics-studio/commit/abaa403b4385623db39d38c204bba6962e069058))
* **planning:** add structural refactor phase specifications ([6615680](https://github.com/tks18/pfetl-analytics-studio/commit/6615680e4986ffa4e0ccb44fe2b6fdab3b780be0))
* **planning:** add structural refactor phase specifications ([415db1c](https://github.com/tks18/pfetl-analytics-studio/commit/415db1c43aceaaf2028c923add5fe606d36690fb))
* **planning:** add structural refactor phase specifications ([9b8f070](https://github.com/tks18/pfetl-analytics-studio/commit/9b8f070cc7211be08872201a8d55fcd84a56f175))
* **planning:** add structural refactor phase specifications ([64f7f65](https://github.com/tks18/pfetl-analytics-studio/commit/64f7f655ff954fcdf9f85480c7385e97d94eb6e3))
* **planning:** add structural refactor phase specifications ([c2d5a6a](https://github.com/tks18/pfetl-analytics-studio/commit/c2d5a6a7dd8b7703079657abd1e4a750c3439d79))
* **planning:** add structural refactor phase specifications ([5d40adb](https://github.com/tks18/pfetl-analytics-studio/commit/5d40adbd44b891e560fe6f342a57581cbd61bf78))
* **planning:** add structural refactor phase specifications ([85f2ca6](https://github.com/tks18/pfetl-analytics-studio/commit/85f2ca6392b9ac12a1a7b65a1f28d7aa5ea14448))
* **planning:** add structural refactor phase specifications ([ef92c35](https://github.com/tks18/pfetl-analytics-studio/commit/ef92c35697b19de48cdfd9b4c3f8be642ef3ca15))
* **planning:** add structural refactor phase specifications ([21f1905](https://github.com/tks18/pfetl-analytics-studio/commit/21f190517711435728f823f828be0c679cd82173))
* **planning:** add structural refactor phase specifications ([1c513aa](https://github.com/tks18/pfetl-analytics-studio/commit/1c513aa3e089aeb6755180348df3f56d73919744))
* **planning:** certify structural refactor planning QA ([bedb233](https://github.com/tks18/pfetl-analytics-studio/commit/bedb233ea4aef6cf3ae51472cbbe7831bf5af693))
* **planning:** clarify report and persistence dependencies ([0ce7748](https://github.com/tks18/pfetl-analytics-studio/commit/0ce7748db40da65ce5b867255a6b869c3e8f41e5))
* **planning:** complete exhaustive source migration map ([ec265f0](https://github.com/tks18/pfetl-analytics-studio/commit/ec265f02a1708f22bbe3cea597764cb9755b0443))
* **planning:** enforce completion evidence contract ([7dd02d3](https://github.com/tks18/pfetl-analytics-studio/commit/7dd02d339483f85e61ce61d4047d19b7173da08b))
* **planning:** enforce completion evidence contract ([48f90dd](https://github.com/tks18/pfetl-analytics-studio/commit/48f90dd17513732779911a15c849429bffc83e88))
* **planning:** enforce completion evidence contract ([6e962b4](https://github.com/tks18/pfetl-analytics-studio/commit/6e962b4fe5fd69fc7e760a42ccf4e5ddf18f451b))
* **planning:** enforce completion evidence contract ([6290b93](https://github.com/tks18/pfetl-analytics-studio/commit/6290b936b1fe72c5967d62d325578669ac479726))
* **planning:** enforce completion evidence contract ([af913cc](https://github.com/tks18/pfetl-analytics-studio/commit/af913cce443c4fffe4ff04448f4828eca5851481))
* **planning:** enforce completion evidence contract ([a357668](https://github.com/tks18/pfetl-analytics-studio/commit/a3576683307913b85b23b7f9b63eae7c287c7dea))
* **planning:** enforce completion evidence contract ([a6b49f7](https://github.com/tks18/pfetl-analytics-studio/commit/a6b49f7a93a4d37b5232bfb83ebe347ff91c6583))
* **planning:** enforce completion evidence contract ([34590e6](https://github.com/tks18/pfetl-analytics-studio/commit/34590e6f4a6ceb59bdfeeea69a85e0514a6044aa))
* **planning:** enforce completion evidence contract ([51d37b0](https://github.com/tks18/pfetl-analytics-studio/commit/51d37b0bc55b893140431fac1d1fb88915874f83))
* **planning:** establish structural refactor programme ([a8196b2](https://github.com/tks18/pfetl-analytics-studio/commit/a8196b2987fe0b4d15aaf5d9220beb6845cae9bf))
* **planning:** establish structural refactor programme ([462bfd9](https://github.com/tks18/pfetl-analytics-studio/commit/462bfd929b4876df24d629a07e77ba3a6cd0dee9))
* **planning:** establish structural refactor programme ([366854e](https://github.com/tks18/pfetl-analytics-studio/commit/366854ed2590b2c09f7c911236858fe53954a89f))
* **planning:** establish structural refactor programme ([5541b33](https://github.com/tks18/pfetl-analytics-studio/commit/5541b33f730a17b3bbb721f09befc16b3abd7934))
* **planning:** establish structural refactor programme ([83cb869](https://github.com/tks18/pfetl-analytics-studio/commit/83cb8694532be664b7501059263a71f93c7bed4f))
* **planning:** ground phases 01-06 in v1.5.2 code ([9f55cb5](https://github.com/tks18/pfetl-analytics-studio/commit/9f55cb5e3814a69559298026dad460871e6d58a6))
* **planning:** ground phases 01-06 in v1.5.2 code ([8e0e191](https://github.com/tks18/pfetl-analytics-studio/commit/8e0e191a0a8c4f4b94b44c770bf5b27c51a324c7))
* **planning:** ground phases 01-06 in v1.5.2 code ([aaf3b2c](https://github.com/tks18/pfetl-analytics-studio/commit/aaf3b2cccf3c556a16b541c034654770a87bbc26))
* **planning:** ground phases 01-06 in v1.5.2 code ([71d5672](https://github.com/tks18/pfetl-analytics-studio/commit/71d5672c4c5b11ccc77de4f00a4e552ab3c6077b))
* **planning:** ground phases 01-06 in v1.5.2 code ([39699a6](https://github.com/tks18/pfetl-analytics-studio/commit/39699a68a33c288dcc11e9d18500dccd9f60bce9))
* **planning:** ground phases 01-06 in v1.5.2 code ([fe457d4](https://github.com/tks18/pfetl-analytics-studio/commit/fe457d40b42be37eedd71ec1b911c15e0eb6888a))
* **planning:** ground phases 07-12 in v1.5.2 code ([49e6b2e](https://github.com/tks18/pfetl-analytics-studio/commit/49e6b2e0754f1893a5255aea7a6892f282930c5b))
* **planning:** ground phases 07-12 in v1.5.2 code ([bc06c17](https://github.com/tks18/pfetl-analytics-studio/commit/bc06c177464862d32cbfe110fc8f7068e10a641d))
* **planning:** ground phases 07-12 in v1.5.2 code ([e249657](https://github.com/tks18/pfetl-analytics-studio/commit/e2496572d7ceeba44a0813cebe5c2ab82d21c621))
* **planning:** ground phases 07-12 in v1.5.2 code ([7b599e5](https://github.com/tks18/pfetl-analytics-studio/commit/7b599e51efedd679885055918832dc18403777c2))
* **planning:** ground phases 07-12 in v1.5.2 code ([2132f88](https://github.com/tks18/pfetl-analytics-studio/commit/2132f884487dff63599e3107286d31c0c5fadeab))
* **planning:** ground phases 07-12 in v1.5.2 code ([fa8b453](https://github.com/tks18/pfetl-analytics-studio/commit/fa8b453423548b3bc994c4e6c7cf27fb9aa78a45))
* **planning:** make anchor code-grounded and implementation-grade ([9ce77ea](https://github.com/tks18/pfetl-analytics-studio/commit/9ce77ea31d56a2fbda8666607b1afcf804ce152d))
* **planning:** mark programme QA certified ([1c8e7ec](https://github.com/tks18/pfetl-analytics-studio/commit/1c8e7ec184dafaaab5d39047ec6300dc0bfa5f6c))
* **planning:** resolve QA phase-order contradiction ([eb532dd](https://github.com/tks18/pfetl-analytics-studio/commit/eb532dd8d614cd0617132fcea3b6c243a0f3a9e8))
* remove plannin directory ([73abe54](https://github.com/tks18/pfetl-analytics-studio/commit/73abe54a570f6ac788d2e2b25fab96677cc63bd7))

### [1.5.2](https://github.com/tks18/pfetl-analytics-studio/compare/1.5.1...1.5.2) (2026-12-15)


### Others 🔧

* **planning:** remove studio-2.0 planning directory ([5b49633](https://github.com/tks18/pfetl-analytics-studio/commit/5b4963370120b82d2983a7d1049f4c9484cf576f))

### [1.5.1](https://github.com/tks18/pfetl-analytics-studio/compare/1.5.0...1.5.1) (2026-12-15)


### Reverts ◀

* **analytics:** restore 1.2.4 analytics modules ([bfbcea2](https://github.com/tks18/pfetl-analytics-studio/commit/bfbcea2ab056673fd82a3de3707e7f1ad2203a9b))
* **app:** restore 1.2.4 core app, persistence, runtime, and reports ([940bc9c](https://github.com/tks18/pfetl-analytics-studio/commit/940bc9c9f290a58424c91b986fb22312b91e128b))
* **data,semantic:** restore 1.2.4 data, catalog, and semantic layers ([2bc30ba](https://github.com/tks18/pfetl-analytics-studio/commit/2bc30ba2ccfca63316910ce8f04b8f3e39ba8db5))
* **tests:** restore 1.2.4 test suite keeping scripts tests ([623ba3a](https://github.com/tks18/pfetl-analytics-studio/commit/623ba3ac1a6c81e90499dd98a73116a12abacecc))
* **ui,pages:** restore 1.2.4 UI, charts, and page modules ([4ecb96a](https://github.com/tks18/pfetl-analytics-studio/commit/4ecb96af45bb7b5f24aae471a976f78f35379ae7))


### Others 🔧

* **planning:** remove Gate A report from planning ([21c720f](https://github.com/tks18/pfetl-analytics-studio/commit/21c720f911381b43d0e8cc589cf5369d710152b1))
* **scripts:** remove studio-2.0 audit gates from quality_gate ([76d1b34](https://github.com/tks18/pfetl-analytics-studio/commit/76d1b343705928916e90168216b22724ad8dadb2))

## [1.5.0](https://github.com/tks18/pfetl-analytics-studio/compare/1.4.9...1.5.0) (2026-12-15)


### Features 🔥

* **application:** add query coordinator, context identity, and budgets ([1ad64be](https://github.com/tks18/pfetl-analytics-studio/commit/1ad64bef7f953936fad3cb5e6d76d7a1fd4bb29d))
* **data:** add query-count and scan instrumentation port ([5a63390](https://github.com/tks18/pfetl-analytics-studio/commit/5a63390232938c5daa7ab778a66c504aabfb7a20))
* **presentation:** add stale-safe async, lazy-tab, and progressive load ([6456fea](https://github.com/tks18/pfetl-analytics-studio/commit/6456fea6daedcc50acee3c0c2bc06dc92d6b87cf))


### Others 🔧

* **scripts:** promote performance budget quality gate ([006797b](https://github.com/tks18/pfetl-analytics-studio/commit/006797bf9d7eeca9ce7166df34d6d85da1a4d466))


### Tests 🧪

* **orchestration:** add query budget and lazy-loading tests ([8a4eed9](https://github.com/tks18/pfetl-analytics-studio/commit/8a4eed946040ce81165407dd45a2559ad798c8e6))


### Docs 📃

* **planning:** close gate a audit report and phase 18 checklist ([16acc49](https://github.com/tks18/pfetl-analytics-studio/commit/16acc49940d6a9e8eb124a460d24f21b4a1ff065))

### [1.4.9](https://github.com/tks18/pfetl-analytics-studio/compare/1.4.8...1.4.9) (2026-12-15)


### Features 🔥

* **presentation:** add event normalization and interaction state ([d737096](https://github.com/tks18/pfetl-analytics-studio/commit/d7370962c1240936ed101533d8e13e30dc0a7cf6))
* **viz:** finalize typed interaction and tooltip contracts ([3e2102a](https://github.com/tks18/pfetl-analytics-studio/commit/3e2102aea839650d09e7524f7a550d792bb0b744))


### Others 🔧

* **scripts:** enable visual regression gate and format scripts ([18a1a68](https://github.com/tks18/pfetl-analytics-studio/commit/18a1a68902db895bf20004746faa404abcce50a0))


### Tests 🧪

* **presentation:** add interaction and visual regression tests ([652bc8d](https://github.com/tks18/pfetl-analytics-studio/commit/652bc8d9313b0b615dfc5fa69b371762944a9f23))


### Docs 📃

* **planning:** check off phase 17 acceptance criteria ([75d78dc](https://github.com/tks18/pfetl-analytics-studio/commit/75d78dc9b748a3c75cde71d973b751dc65f9f36a))

### [1.4.8](https://github.com/tks18/pfetl-analytics-studio/compare/1.4.7...1.4.8) (2026-12-15)


### Features 🔥

* **presentation:** add authoritative design_system tokens and layout ([26f5545](https://github.com/tks18/pfetl-analytics-studio/commit/26f5545e916114210fed6fcfe53004e1070667bc))


### Code Refactoring 🖌

* **presentation,ui:** delegate theme and chart grid tokens ([545a160](https://github.com/tks18/pfetl-analytics-studio/commit/545a16061c320f3453baeee56bd88be31b9e7083))


### Tests 🧪

* **presentation:** add design system and visual-regression baseline ([ad6e7e4](https://github.com/tks18/pfetl-analytics-studio/commit/ad6e7e448eed31fbb0a65f664c3cd6528a69f21f))


### Docs 📃

* **planning:** mark phase 16 design system complete ([5b344a8](https://github.com/tks18/pfetl-analytics-studio/commit/5b344a881791c0625e1a70eadde572e8898409fb))

### [1.4.7](https://github.com/tks18/pfetl-analytics-studio/compare/1.4.6...1.4.7) (2026-12-15)


### Features 🔥

* **presentation:** add chart grid methodology table filter and dialog ([ea116ea](https://github.com/tks18/pfetl-analytics-studio/commit/ea116eab31a96088cce4de40c29078309e32439a))
* **presentation:** add KPI comparison insight and card components ([73b7456](https://github.com/tks18/pfetl-analytics-studio/commit/73b74565fbfb7c19a2450b28f07b6708e00bee60))
* **presentation:** add typed analytical component view models ([94d4f4c](https://github.com/tks18/pfetl-analytics-studio/commit/94d4f4c653752c7258b734e9df95eb8d470a7819))


### Code Refactoring 🖌

* **presentation:** adopt KpiViewModel strip in overview page ([91071c1](https://github.com/tks18/pfetl-analytics-studio/commit/91071c1263f61d9005a87b0c976ec3378101e7f2))

### [1.4.6](https://github.com/tks18/pfetl-analytics-studio/compare/1.4.5...1.4.6) (2026-12-15)


### Features 🔥

* **visualization:** add attribution risk density target reconciliation ([2761010](https://github.com/tks18/pfetl-analytics-studio/commit/2761010efb38d8f5e40b174e89d072e0bccdc8eb))
* **visualization:** add trend comparison composition hierarchy flow ([f89e2a9](https://github.com/tks18/pfetl-analytics-studio/commit/f89e2a93a04b57fea0d77a0165357a8b1d5af4f8))


### Code Refactoring 🖌

* **ui:** delegate generic sankey diagram builder to primitives ([851b39b](https://github.com/tks18/pfetl-analytics-studio/commit/851b39b51c85eabf6544e5a99e031f0c75bcbebc))


### Tests 🧪

* **visualization:** add primitive and visual-regression seed tests ([9692110](https://github.com/tks18/pfetl-analytics-studio/commit/96921101873359ce3cf45a964cff7ade434b8cde))


### Docs 📃

* **planning:** mark phase 14 visualization primitives complete ([9f4d9b1](https://github.com/tks18/pfetl-analytics-studio/commit/9f4d9b154ef24f63e596de5daa312fb4d2260eb1))

### [1.4.5](https://github.com/tks18/pfetl-analytics-studio/compare/1.4.4...1.4.5) (2026-12-15)


### Features 🔥

* **visualization:** add plotly tokens formatting and layout defaults ([dc7cb0d](https://github.com/tks18/pfetl-analytics-studio/commit/dc7cb0ddeeccca24200e4ffcfbb53d2920aa94ed))
* **visualization:** add typed traces PlotlyFigure adapter and exporter ([27791c8](https://github.com/tks18/pfetl-analytics-studio/commit/27791c8b14fdaeb6c8c3763d114362def8f3d6d4))


### Code Refactoring 🖌

* **presentation:** compile FigureSpec via typed plotly adapter ([85326bc](https://github.com/tks18/pfetl-analytics-studio/commit/85326bc2423f87b3542e8aed1e7813f5ba30475d))


### Tests 🧪

* **visualization:** add plotly adapter traces and static export tests ([6a8e469](https://github.com/tks18/pfetl-analytics-studio/commit/6a8e469d5eb0150935d0c0e141cda464a28a740f))


### Docs 📃

* **planning:** mark phase 13 plotly adapter complete ([b197f04](https://github.com/tks18/pfetl-analytics-studio/commit/b197f042342f34510e4c9ab8c80a5ea76d8ece09))

### [1.4.4](https://github.com/tks18/pfetl-analytics-studio/compare/1.4.3...1.4.4) (2026-12-15)


### Features 🔥

* **contracts:** add VisualId semantic identifier ([53f718e](https://github.com/tks18/pfetl-analytics-studio/commit/53f718e113dc110cd87603d04be8baf05af6b12f))
* **presentation,reports:** wire FigureSpec dual consumers ([68ea3b0](https://github.com/tks18/pfetl-analytics-studio/commit/68ea3b000f704ad88c69ff5b2bcc71f908833d51))
* **visualization:** add framework-neutral FigureSpec contracts ([81353ac](https://github.com/tks18/pfetl-analytics-studio/commit/81353ac08f73d8e7bde3af1f40f89e695548deac))


### Tests 🧪

* **visualization:** add contract and dual-consumer tests ([aa6b542](https://github.com/tks18/pfetl-analytics-studio/commit/aa6b5421d459bc73021ccac75d4be6f8e62f87b9))


### Docs 📃

* **planning:** mark phase 12 visualization contracts complete ([8404556](https://github.com/tks18/pfetl-analytics-studio/commit/8404556914506912e725191eb1f93f9ab7fb1713))

### [1.4.3](https://github.com/tks18/pfetl-analytics-studio/compare/1.4.2...1.4.3) (2026-12-15)


### Features 🔥

* **presentation:** add reusable components and async loader ([f69834c](https://github.com/tks18/pfetl-analytics-studio/commit/f69834c78288c266ee74d1eaa7b94d05cc747c89))


### Code Refactoring 🖌

* **presentation:** migrate overview reference page and registry ([5c161ee](https://github.com/tks18/pfetl-analytics-studio/commit/5c161eeb7ba252de11a5616ffb419d08b39eb751))


### Tests 🧪

* **presentation:** add component and overview reference page tests ([622f262](https://github.com/tks18/pfetl-analytics-studio/commit/622f2622b43edbd058a74875216ab8842e183206))


### Docs 📃

* **planning:** mark phase 11 presentation architecture complete ([5cc7647](https://github.com/tks18/pfetl-analytics-studio/commit/5cc7647ccea5f45e2f9686e2bc51d99ae8caa1b8))

### [1.4.2](https://github.com/tks18/pfetl-analytics-studio/compare/1.4.1...1.4.2) (2026-12-15)


### Code Refactoring 🖌

* **analytics:** decompose household into domain subpackages ([dd04d85](https://github.com/tks18/pfetl-analytics-studio/commit/dd04d85ad479a9323c79c47df36bde0e66e17133))
* **analytics:** decompose investments into domain subpackages ([305e63a](https://github.com/tks18/pfetl-analytics-studio/commit/305e63af7b8aa9f55bd60caa4249407c0e230666))
* **analytics:** decompose tax and operations subpackages ([c1a5776](https://github.com/tks18/pfetl-analytics-studio/commit/c1a57768c4c787a48e64b3d3acebc9cfd0bc2e79))
* **analytics:** extract shared coercion and capability probes ([97ad155](https://github.com/tks18/pfetl-analytics-studio/commit/97ad155cfe5d41393c27c28a5aca5e38c3de55d4))
* **analytics:** migrate overview wealth fire explorer packages ([b251ec3](https://github.com/tks18/pfetl-analytics-studio/commit/b251ec34fc7d9235801021df36b909cbd7c8996d))
* **analytics:** update exports callers and remove legacy files ([f57b84f](https://github.com/tks18/pfetl-analytics-studio/commit/f57b84f9d839da8dbb1c4396959766a0ff677b98))


### Tests 🧪

* **analytics:** mirror domain package hierarchy and update imports ([33b40cd](https://github.com/tks18/pfetl-analytics-studio/commit/33b40cd16067a2ee79aaddf71a5c0ade0e733646))


### Docs 📃

* **planning:** mark phase 10 complete and refresh typing baseline ([26d89e2](https://github.com/tks18/pfetl-analytics-studio/commit/26d89e26655b6d6739e089f245def6163ad772de))

### [1.4.1](https://github.com/tks18/pfetl-analytics-studio/compare/1.4.0...1.4.1) (2026-12-15)


### Bug Fixes 🛠

* **scripts:** prefer non-current release base branch in repo discovery ([9d16430](https://github.com/tks18/pfetl-analytics-studio/commit/9d164303404e2ccbed1117930026e24fd84f5abd))


### Tests 🧪

* **scripts:** verify dev-to-master base branch fallback ([8ddc753](https://github.com/tks18/pfetl-analytics-studio/commit/8ddc7534c0c0b8284a6eabd3e1c341a5f54b2bae))

## [1.4.0](https://github.com/tks18/pfetl-analytics-studio/compare/1.3.7...1.4.0) (2026-12-15)


### Bug Fixes 🛠

* **scripts:** emit dynamic test metrics and inactive gate status ([16c6b21](https://github.com/tks18/pfetl-analytics-studio/commit/16c6b21b7bd2318a73a93836b5cea8f731f8ba2c))


### Features 🔥

* **releases:** add alpha/beta/rc prerelease and promote workflows ([e74fbf1](https://github.com/tks18/pfetl-analytics-studio/commit/e74fbf1fc2240fc2b206bde97698f61d5503cbac))
* **scripts:** add project-agnostic repo discovery configuration ([c945c58](https://github.com/tks18/pfetl-analytics-studio/commit/c945c58caded0bd5edc650c81922c4990db7ad1e))


### CI 🛠

* **hooks:** update git hooks and pypi workflow to audit:fast/full ([4aa4f7d](https://github.com/tks18/pfetl-analytics-studio/commit/4aa4f7d3003e3805ec32b7c4072735cfb14dc594))


### Tests 🧪

* **scripts:** add portability, metrics, and prerelease tests ([315a990](https://github.com/tks18/pfetl-analytics-studio/commit/315a990704a3447dfb10029f2d427b8d9a242241))

### [1.3.7](https://github.com/tks18/pfetl-analytics-studio/compare/1.3.6...1.3.7) (2026-12-15)


### Code Refactoring 🖌

* **callers:** migrate application/runtime and audit boundaries ([0ef2e42](https://github.com/tks18/pfetl-analytics-studio/commit/0ef2e42756bb10231c8af32ad001ed761d97f6ae))
* **persistence:** add facade, package exports, and state shim ([6400573](https://github.com/tks18/pfetl-analytics-studio/commit/64005737f670eab8576d9f804736f8712b756fb3))
* **persistence:** extract database, migrations, errors, models ([0d4c38f](https://github.com/tks18/pfetl-analytics-studio/commit/0d4c38fe736370341d79fcdbeb4f264c543b8ae8))
* **persistence:** extract five typed sqlite repositories ([14f419a](https://github.com/tks18/pfetl-analytics-studio/commit/14f419a3da1f63ae3c3c63021f2db7d04da44880))


### Tests 🧪

* **persistence:** add migration, repository, and boundary tests ([935915a](https://github.com/tks18/pfetl-analytics-studio/commit/935915aa1711d39d9ec6f523d1a6fb8061457a3f))


### Others 🔧

* **planning:** update typing baseline and phase 09 checklist ([39bc437](https://github.com/tks18/pfetl-analytics-studio/commit/39bc43725b8a093470f51ca064c427e323589d6c))

### [1.3.6](https://github.com/tks18/pfetl-analytics-studio/compare/1.3.5...1.3.6) (2026-12-14)


### Code Refactoring 🖌

* **application:** extract context, session, routing, commands ([f7acc23](https://github.com/tks18/pfetl-analytics-studio/commit/f7acc23b66491b3d6db5cb668402e22d3033bc33))
* **presentation:** extract shell components and page registry ([05f0bf6](https://github.com/tks18/pfetl-analytics-studio/commit/05f0bf680f15ef5288c4b9657dcfea6ef56ea7b6))
* **runtime:** extract cli, server, tray, resources package ([5212470](https://github.com/tks18/pfetl-analytics-studio/commit/5212470c2a91832e3ac25115591edd869ae07f5f))


### Tests 🧪

* **shell:** add application, presentation, and boundary tests ([1271ccb](https://github.com/tks18/pfetl-analytics-studio/commit/1271ccb260a43d7bbfaa1432f2166862be64e581))
* **structure:** organize root test modules into subpackages ([c86fefc](https://github.com/tks18/pfetl-analytics-studio/commit/c86fefc07f24037259c083af5b9c98624c8d68fa))


### Others 🔧

* **planning:** update typing baseline and phase 08 checklist ([e4850e8](https://github.com/tks18/pfetl-analytics-studio/commit/e4850e8825571bbe5d372954fc38eee396b88a46))
* **quality:** enforce application boundary rule in audit ([de9400a](https://github.com/tks18/pfetl-analytics-studio/commit/de9400a059a21607e9e0dda7abf1ce3291935ad9))

### [1.3.5](https://github.com/tks18/pfetl-analytics-studio/compare/1.3.4...1.3.5) (2026-12-14)


### Code Refactoring 🖌

* **semantic:** decompose datasets into domain subpackage ([fc9be5a](https://github.com/tks18/pfetl-analytics-studio/commit/fc9be5add22db4aceead822e5b1ac1ffa5c7946b))
* **semantic:** decompose filters and update package exports ([5c99d6a](https://github.com/tks18/pfetl-analytics-studio/commit/5c99d6afd4b68afb7b3e1bac089f7b4458d5dc55))
* **semantic:** decompose metrics and absorb guided metrics ([202a6df](https://github.com/tks18/pfetl-analytics-studio/commit/202a6df9aa286d5c422da241efe1dfc0d384fb69))
* **semantic:** decompose periods into modular subpackage ([dc993f5](https://github.com/tks18/pfetl-analytics-studio/commit/dc993f5727f951c03ef9a100c95704b910ae9761))


### Tests 🧪

* **semantic:** add golden snapshot and subpackage unit tests ([a83709b](https://github.com/tks18/pfetl-analytics-studio/commit/a83709bdffe1146d1d769396c11956ac749c4f29))


### Others 🔧

* **planning:** update typing baseline and phase 07 checklist ([9496c71](https://github.com/tks18/pfetl-analytics-studio/commit/9496c71e2de7ea968f95338a7956216f99d0592b))

### [1.3.4](https://github.com/tks18/pfetl-analytics-studio/compare/1.3.3...1.3.4) (2026-12-14)


### Code Refactoring 🖌

* **catalog:** add facade, package api, and remove catalog.py ([73a3fce](https://github.com/tks18/pfetl-analytics-studio/commit/73a3fcebd5bf48ee7dfe2ee79681694eaf22f013))
* **catalog:** extract discovery, compatibility, and provenance ([9031256](https://github.com/tks18/pfetl-analytics-studio/commit/903125665b1713762ec772d58da869fd3cac90d2))
* **catalog:** extract models, atlas, and drift modules ([0ac2548](https://github.com/tks18/pfetl-analytics-studio/commit/0ac2548894e39345497330c69aa21fe84305e602))


### Others 🔧

* **quality:** refresh typing-debt baseline after catalog split ([b664cc4](https://github.com/tks18/pfetl-analytics-studio/commit/b664cc41664f7d2e67bcfee30128f110bc24a237))


### Tests 🧪

* **catalog:** add responsibility-split tests for catalog modules ([d6cb2f6](https://github.com/tks18/pfetl-analytics-studio/commit/d6cb2f62343fc9a35214491e278edb97fdac1e23))


### Docs 📃

* **studio-2.0:** check off phase 06 acceptance criteria ([2e4a932](https://github.com/tks18/pfetl-analytics-studio/commit/2e4a93217ee320af51f4a7013ff1f433c810d020))

### [1.3.3](https://github.com/tks18/pfetl-analytics-studio/compare/1.3.2...1.3.3) (2026-12-14)


### Others 🔧

* **git:** unignore src/**/logs for data logs package ([6cbfe91](https://github.com/tks18/pfetl-analytics-studio/commit/6cbfe918c44bc803474ce15baa6deb134d0bdd13))


### Code Refactoring 🖌

* **data:** wire barrel, catalog, and compatibility shims ([0fe8645](https://github.com/tks18/pfetl-analytics-studio/commit/0fe864573eda15d7490bad9c4db226f60ed09326))


### Features 🔥

* **data:** add coercion helpers and duckdb query ports/adapters ([4b370f3](https://github.com/tks18/pfetl-analytics-studio/commit/4b370f3a48bcac5debb6c8542e5cac0df24a2165))
* **data:** add control_plane, logs, exports, and cache subpackages ([794731d](https://github.com/tks18/pfetl-analytics-studio/commit/794731d3f29f860251929c255d13a4e492a19568))
* **quality:** enforce data !-> semantic and refresh baseline ([a0b5bb6](https://github.com/tks18/pfetl-analytics-studio/commit/a0b5bb6d7178dcc897bb0a8c9cd383092a70e887))


### Tests 🧪

* **data:** add data contract, coercion, and boundary tests ([6a90bd0](https://github.com/tks18/pfetl-analytics-studio/commit/6a90bd09223166c700ad136f91fedac6bad98ad6))


### Docs 📃

* **contracts:** remove programme labels from docstrings and tests ([88b41d5](https://github.com/tks18/pfetl-analytics-studio/commit/88b41d5d19eeaec04bb00b7d032793fc1746bcb1))
* **studio-2.0:** codify semantic-wording rule and check off phase 05 ([03969b8](https://github.com/tks18/pfetl-analytics-studio/commit/03969b89ec0b48df76fd5ef6c3dff69644a93cdb))

### [1.3.2](https://github.com/tks18/pfetl-analytics-studio/compare/1.3.1...1.3.2) (2026-12-14)


### Features 🔥

* **contracts:** add identifiers, narrowing, and allowlist schema ([a960052](https://github.com/tks18/pfetl-analytics-studio/commit/a960052f4ba14b9e5101ef53d9e3ee408e97e9c7))
* **contracts:** add shared json, tabular, query, and callback types ([852df2f](https://github.com/tks18/pfetl-analytics-studio/commit/852df2fb632b4452765bb420fbc88ab90485b987))
* **quality:** support suppression allowlist in typing-debt auditor ([7343ef8](https://github.com/tks18/pfetl-analytics-studio/commit/7343ef8f67de430b2034dec35a740c3292797cdf))


### CI 🛠

* **github:** run expanded audit-fast gate in publish workflow ([ea87f61](https://github.com/tks18/pfetl-analytics-studio/commit/ea87f61fbf68c8f64bbb365dbc9d1bd8856149e3))


### Docs 📃

* **studio-2.0:** document contracts pkg and check off phase 04 ([f93ecb7](https://github.com/tks18/pfetl-analytics-studio/commit/f93ecb73816db9fc18cbcf5e47dd92b37c779a15))


### Tests 🧪

* **contracts:** add runtime and allowlist tests for foundation ([1b694b2](https://github.com/tks18/pfetl-analytics-studio/commit/1b694b2373eedefa71087b058b4ceb012c07fa60))

### [1.3.1](https://github.com/tks18/pfetl-analytics-studio/compare/1.3.0...1.3.1) (2026-12-14)


### Others 🔧

* **git:** merge master into dev keeping studio-2.0 docs ([9b9631c](https://github.com/tks18/pfetl-analytics-studio/commit/9b9631c4137d4a203530e6f6e962b00a02ff47e5))


### Bug Fixes 🛠

* **quality:** point doc auditor to studio src and add pkg contracts ([3149f5b](https://github.com/tks18/pfetl-analytics-studio/commit/3149f5b634380fa0ad29c68b6d284fa9c20110f8))


### Features 🔥

* **quality:** add ast architecture import boundary auditor ([6111342](https://github.com/tks18/pfetl-analytics-studio/commit/6111342007dec9f89b5baf9027a1c4f7c52acd76))
* **quality:** add typing-debt auditor and baseline manifest ([0a3bfef](https://github.com/tks18/pfetl-analytics-studio/commit/0a3bfefcf4210a797f3ac65fa6a9bcd343818096))
* **quality:** integrate doc, arch, and typing audits into gate ([603056c](https://github.com/tks18/pfetl-analytics-studio/commit/603056c8e8fc1bd3004033bc79f5da8156d81991))


### CI 🛠

* **github:** align quality_gate workflow with audit-full ([bb248ef](https://github.com/tks18/pfetl-analytics-studio/commit/bb248ef637d4413463b4f084e53dae9ed389721b))


### Tests 🧪

* **quality:** add unit tests for doc, arch, typing, and gate ([7adb5d7](https://github.com/tks18/pfetl-analytics-studio/commit/7adb5d7971637e963104714452522a3f04b2b682))


### Docs 📃

* **studio-2.0:** check off phase 01-03 acceptance criteria ([113fb37](https://github.com/tks18/pfetl-analytics-studio/commit/113fb37942a875c10ebc31cb78a8e9413f309afc))

## [1.3.0](https://github.com/tks18/pfetl-analytics-studio/compare/1.2.4...1.3.0) (2026-12-14)


### Docs 📃

* add final Studio 2.0 programme QA through phase 48 ([821b9ea](https://github.com/tks18/pfetl-analytics-studio/commit/821b9eaa3e10f77d6df4f847c821dcbb74fb4717))
* add Studio 2.0 Batch 5 QA review ([f5d32e0](https://github.com/tks18/pfetl-analytics-studio/commit/f5d32e0513cd7c88027515245b874deb327b76e2))
* add Studio 2.0 implementation effort estimates ([dbcb508](https://github.com/tks18/pfetl-analytics-studio/commit/dbcb50843ce7635afcd8cb76732b485067a967e3))
* add Studio 2.0 phase 01 ([c14a985](https://github.com/tks18/pfetl-analytics-studio/commit/c14a98507a05e55495bf5d1f6e57d39cb3e1f5c8))
* add Studio 2.0 phase 02 ([01521e6](https://github.com/tks18/pfetl-analytics-studio/commit/01521e69cb666444179c21cdfd319b6d440cd5f9))
* add Studio 2.0 phase 03 ([539c9aa](https://github.com/tks18/pfetl-analytics-studio/commit/539c9aa429d62adee0a93ce51bc512b43f1d99d7))
* add Studio 2.0 phase 04 ([126e0e6](https://github.com/tks18/pfetl-analytics-studio/commit/126e0e6387d179af2b0e7fac69452721560beceb))
* add Studio 2.0 phase 05 ([0c1b6f2](https://github.com/tks18/pfetl-analytics-studio/commit/0c1b6f2fc70b33116adc150a7df26993192e6a32))
* add Studio 2.0 phase 06 ([55e0c03](https://github.com/tks18/pfetl-analytics-studio/commit/55e0c03a95ad178bb458650da7dcebc34d5e525d))
* add Studio 2.0 phase 07 ([8de894f](https://github.com/tks18/pfetl-analytics-studio/commit/8de894f521aaaa8fc751c57a7bc53e677653abae))
* add Studio 2.0 phase 08 ([c1a5df7](https://github.com/tks18/pfetl-analytics-studio/commit/c1a5df750dfbfdf0f9451a04ec4215e21b88f0a2))
* add Studio 2.0 phase 09 implementation spec ([ef9f05f](https://github.com/tks18/pfetl-analytics-studio/commit/ef9f05f5e20f3a9041f132fec4dadf7c905748f7))
* add Studio 2.0 phase 10 implementation spec ([4885522](https://github.com/tks18/pfetl-analytics-studio/commit/488552235b54f4f909a6ddc1be22843d52979240))
* add Studio 2.0 phase 11 implementation spec ([b447fb6](https://github.com/tks18/pfetl-analytics-studio/commit/b447fb68f14c879eb7bf71f48a630e9015291b21))
* add Studio 2.0 phase 12 implementation spec ([8f5a654](https://github.com/tks18/pfetl-analytics-studio/commit/8f5a65401f02c2b41d50243dbb65c605ff4ba254))
* add Studio 2.0 phase 13 implementation spec ([ef70fe1](https://github.com/tks18/pfetl-analytics-studio/commit/ef70fe18b4ea4f406c464f49645fabb88068c0ac))
* add Studio 2.0 phase 14 implementation spec ([6ea9b5c](https://github.com/tks18/pfetl-analytics-studio/commit/6ea9b5c6c2ddd2f170182de4d24f31c464aec082))
* add Studio 2.0 phase 15 implementation spec ([bb66967](https://github.com/tks18/pfetl-analytics-studio/commit/bb66967640aaa9bc6804824f39326747e74e92a3))
* add Studio 2.0 phase 16 implementation spec ([5c8b6e6](https://github.com/tks18/pfetl-analytics-studio/commit/5c8b6e67c82074b4b47de2f770ecf7f49f2da9a3))
* add Studio 2.0 phase 17 implementation spec ([2d1d6b6](https://github.com/tks18/pfetl-analytics-studio/commit/2d1d6b62514abbfe3456304320e368492e64d2f2))
* add Studio 2.0 phase 18 implementation spec ([5bf9a65](https://github.com/tks18/pfetl-analytics-studio/commit/5bf9a65a0c594088f495273eb4f18e8ea0f8771a))
* add Studio 2.0 phase 19 implementation spec ([0a6dfe7](https://github.com/tks18/pfetl-analytics-studio/commit/0a6dfe759ad6d75028cee3430c733aff9224147e))
* add Studio 2.0 phase 20 implementation spec ([ccbf51a](https://github.com/tks18/pfetl-analytics-studio/commit/ccbf51a5ffe5a318b165301dc79142eafb66e52e))
* add Studio 2.0 phase 21 implementation spec ([ca7b408](https://github.com/tks18/pfetl-analytics-studio/commit/ca7b408c350cdb85d05436d0fa9ffbfa60b0cd54))
* add Studio 2.0 phase 22 implementation spec ([88341b3](https://github.com/tks18/pfetl-analytics-studio/commit/88341b383077a2fbff5ed3cbbcbefcc7dedb659b))
* add Studio 2.0 phase 23 implementation spec ([b957fd5](https://github.com/tks18/pfetl-analytics-studio/commit/b957fd596ec48b8cf25dae07ac647df819e971d4))
* add Studio 2.0 phase 24 implementation spec ([f9e2cff](https://github.com/tks18/pfetl-analytics-studio/commit/f9e2cff681e54276eac925c9d0c9ba8e6f4855d0))
* add Studio 2.0 phase 25 implementation spec ([a1365bd](https://github.com/tks18/pfetl-analytics-studio/commit/a1365bd779e5d75175f73c046968846a245e4074))
* add Studio 2.0 phase 26 implementation spec ([afbc109](https://github.com/tks18/pfetl-analytics-studio/commit/afbc1097582e7535610646bf7e432c21bc89cf8f))
* add Studio 2.0 phase 27 implementation spec ([7da3236](https://github.com/tks18/pfetl-analytics-studio/commit/7da3236190c951db939445dddb05c5b116690bb3))
* add Studio 2.0 phase 28 implementation spec ([7551c28](https://github.com/tks18/pfetl-analytics-studio/commit/7551c28c628afc0da59c63fbf041a7464d007380))
* add Studio 2.0 phase 29 implementation spec ([89feb68](https://github.com/tks18/pfetl-analytics-studio/commit/89feb68a9c0b7ebdcb904569a0eca6e054acdfad))
* add Studio 2.0 phase 30 implementation spec ([a58b0db](https://github.com/tks18/pfetl-analytics-studio/commit/a58b0db9141079997c284e8c4c6317201944d1ca))
* add Studio 2.0 phase 31 implementation spec ([9fc4211](https://github.com/tks18/pfetl-analytics-studio/commit/9fc4211520c1ffdf7146a15976e97709af3c715a))
* add Studio 2.0 phase 32 implementation spec ([81c4ec3](https://github.com/tks18/pfetl-analytics-studio/commit/81c4ec329b86ac3f82182c47885c15066b650618))
* add Studio 2.0 phase 33 implementation spec ([2158019](https://github.com/tks18/pfetl-analytics-studio/commit/2158019e27cc30c5701f14a391165411ab993525))
* add Studio 2.0 phase 34 implementation spec ([7b34066](https://github.com/tks18/pfetl-analytics-studio/commit/7b340662c771264d11c1a3dcf8fd19dea9c1bffc))
* add Studio 2.0 phase 35 implementation spec ([c895fa1](https://github.com/tks18/pfetl-analytics-studio/commit/c895fa1f89d9b200b2139375b964e9d7d59702a6))
* add Studio 2.0 phase 36 implementation spec ([d641314](https://github.com/tks18/pfetl-analytics-studio/commit/d6413143bc3cc76c76dae0001638d037a65f3ed1))
* add Studio 2.0 phase 37 implementation spec ([7bdeca6](https://github.com/tks18/pfetl-analytics-studio/commit/7bdeca6bb20ea9f4fd33f3eb3e40633a6e27685f))
* add Studio 2.0 phase 38 implementation spec ([0289de8](https://github.com/tks18/pfetl-analytics-studio/commit/0289de8c8f2cbb79022aff5e9cff20c4ffb8b4e9))
* add Studio 2.0 phase 39 implementation spec ([cd83fbd](https://github.com/tks18/pfetl-analytics-studio/commit/cd83fbd9ab8d701874e96f5a8ba9d291c05da432))
* add Studio 2.0 phase 40 implementation spec ([ac3294f](https://github.com/tks18/pfetl-analytics-studio/commit/ac3294f260b51c7e15cb294176fcf32a7c698d79))
* add Studio 2.0 phase 41 implementation spec ([ffd286b](https://github.com/tks18/pfetl-analytics-studio/commit/ffd286b8c8bffc24f5d04f962b5176551b441331))
* add Studio 2.0 phase 42 implementation spec ([29ccaca](https://github.com/tks18/pfetl-analytics-studio/commit/29ccacaa83a3bd2bd0ed02936ae28bd2e82a765d))
* add Studio 2.0 phase 43 implementation spec ([5056137](https://github.com/tks18/pfetl-analytics-studio/commit/50561375624cdbc8e652eac5a55abddd93d3f396))
* add Studio 2.0 phase 44 implementation spec ([3c68434](https://github.com/tks18/pfetl-analytics-studio/commit/3c684341db4b0462e31070b9c87af754422ff68b))
* add Studio 2.0 phase 45 implementation spec ([93dcf78](https://github.com/tks18/pfetl-analytics-studio/commit/93dcf78c39dc097ea2875a35729ff1bc00956cc8))
* add Studio 2.0 phase 46 implementation spec ([f3d7e85](https://github.com/tks18/pfetl-analytics-studio/commit/f3d7e85186a1669f22bba816559c786b5e7d6ef1))
* add Studio 2.0 phase 47 implementation spec ([ffbccb1](https://github.com/tks18/pfetl-analytics-studio/commit/ffbccb1e989113d46dded87ee79231f62068431f))
* add Studio 2.0 phase 48 enterprise certification spec ([412de14](https://github.com/tks18/pfetl-analytics-studio/commit/412de14b3276b4c9cfaf98fa91ceed4565b7e88e))
* add Studio 2.0 programme constitution ([0b41f00](https://github.com/tks18/pfetl-analytics-studio/commit/0b41f005193ded54cde7d9ad6d6246c7a3447a75))
* add Studio 2.0 programme QA checkpoint through phase 38 ([87da24b](https://github.com/tks18/pfetl-analytics-studio/commit/87da24b02f009ca2d5154e2ae6717253d81d1284))
* align 01-engineering-constitution.md with Core docstring standard ([12231cf](https://github.com/tks18/pfetl-analytics-studio/commit/12231cf039d3497c7876c07a332cbd2f8f971350))
* align 03-quality-gate-repair-expansion.md with Core docstring standard ([3d9d921](https://github.com/tks18/pfetl-analytics-studio/commit/3d9d9219e8206bcdd2d37210bd0a5d707ed2a2a8))
* align foundation phase headers to sequential execution spine ([26455c9](https://github.com/tks18/pfetl-analytics-studio/commit/26455c9685e97a20428d9da3c0d85f4768a6049a))
* align foundation phase headers to sequential execution spine ([e9d2287](https://github.com/tks18/pfetl-analytics-studio/commit/e9d2287ba3ebab9d68f2bf541538a487c62c33dc))
* align foundation phase headers to sequential execution spine ([ef3319f](https://github.com/tks18/pfetl-analytics-studio/commit/ef3319ffc230196c0f116f831972d6854b321915))
* align foundation phase headers to sequential execution spine ([acb6aee](https://github.com/tks18/pfetl-analytics-studio/commit/acb6aeed08246656c1d7e42a87b6d02a56b92094))
* align foundation phase headers to sequential execution spine ([09a0bd3](https://github.com/tks18/pfetl-analytics-studio/commit/09a0bd3e4fc072024c0a770cf558e94d746abb0d))
* align foundation phase headers to sequential execution spine ([30993ca](https://github.com/tks18/pfetl-analytics-studio/commit/30993ca3d3ab46fb49132b00298a72b7c174a956))
* align foundation phase headers to sequential execution spine ([07f80a0](https://github.com/tks18/pfetl-analytics-studio/commit/07f80a0e8fc20add10ff3713e8420e1d3ffbf40d))
* align foundation phase headers to sequential execution spine ([8f375a3](https://github.com/tks18/pfetl-analytics-studio/commit/8f375a3fe5f40f65382aaa1a18bba7f17751a337))
* align foundation phase headers to sequential execution spine ([d1695a6](https://github.com/tks18/pfetl-analytics-studio/commit/d1695a61613ef196f8955f7f28d668cc101df521))
* align foundation phase headers to sequential execution spine ([02a0898](https://github.com/tks18/pfetl-analytics-studio/commit/02a0898cf95506e911a9eaaea94f6b21392773d6))
* align foundation phase headers to sequential execution spine ([f6bbf32](https://github.com/tks18/pfetl-analytics-studio/commit/f6bbf329670c8377faf0a1c36a48807bafef3450))
* align foundation phase headers to sequential execution spine ([b09586d](https://github.com/tks18/pfetl-analytics-studio/commit/b09586d023fa1c6f6c43e2e0e11527fd30f3d5a0))
* align foundation phase headers to sequential execution spine ([c467f5a](https://github.com/tks18/pfetl-analytics-studio/commit/c467f5a9857845c9d7dbb4e7a1f8f542d7aaf7bd))
* align foundation phase headers to sequential execution spine ([a50ca07](https://github.com/tks18/pfetl-analytics-studio/commit/a50ca0747c2abb53719af7e2f9c9394e1a9c7f12))
* align foundation phase headers to sequential execution spine ([d769413](https://github.com/tks18/pfetl-analytics-studio/commit/d769413b7a3f08f2ec2d6c84217db1f4147d661f))
* align foundation phase headers to sequential execution spine ([6cb84c2](https://github.com/tks18/pfetl-analytics-studio/commit/6cb84c24d2991873095144edf62747b5774a3f41))
* align phase dependency with sequential execution ([fbef43d](https://github.com/tks18/pfetl-analytics-studio/commit/fbef43d654eebf73fc86de8797257ea097e20e39))
* align phase dependency with sequential execution ([787bfe3](https://github.com/tks18/pfetl-analytics-studio/commit/787bfe3af8ad9e9817b71650db681393f073a147))
* align phase dependency with sequential execution ([a1e1dd9](https://github.com/tks18/pfetl-analytics-studio/commit/a1e1dd95dbc78748ce5cc3cc9e732b7ca7cd5490))
* align phase dependency with sequential execution ([57ff603](https://github.com/tks18/pfetl-analytics-studio/commit/57ff603977d31d89d86a72f3fbfcf2e15817eb45))
* align phase dependency with sequential execution ([d6d84a0](https://github.com/tks18/pfetl-analytics-studio/commit/d6d84a0f4db67bb7ad54b215fa8c409b9b315ee5))
* align phase dependency with sequential execution ([e466134](https://github.com/tks18/pfetl-analytics-studio/commit/e466134f4c1100bae8e9f06abe2c72e45b019458))
* align phase dependency with sequential execution ([d9d1be6](https://github.com/tks18/pfetl-analytics-studio/commit/d9d1be60d349ac14864776e01c5fb093f83fa915))
* align phase dependency with sequential execution ([872722a](https://github.com/tks18/pfetl-analytics-studio/commit/872722a15a3d58211ae8a9aa54adc5059f3d7ffa))
* align phase dependency with sequential execution ([bc0f9ff](https://github.com/tks18/pfetl-analytics-studio/commit/bc0f9fff708291213b93dbf38885bd86d8f9a1a8))
* align phase dependency with sequential execution ([758f145](https://github.com/tks18/pfetl-analytics-studio/commit/758f1454cd464c81af6c5aa16df2f32f0d47935a))
* align phase dependency with sequential execution ([2ad3c41](https://github.com/tks18/pfetl-analytics-studio/commit/2ad3c41fc7a2eb28e57cb5d496c0568df1b1254d))
* align phase dependency with sequential execution ([48f4f86](https://github.com/tks18/pfetl-analytics-studio/commit/48f4f86fbba0d794f1250434496e47ee2a8d1127))
* align phase dependency with sequential execution ([c4b1a40](https://github.com/tks18/pfetl-analytics-studio/commit/c4b1a40c964532b635766d5995d49b48f32c48df))
* align phase dependency with sequential execution ([282818a](https://github.com/tks18/pfetl-analytics-studio/commit/282818aa5d5613890b617f3634d38255ca5002d9))
* align phase dependency with sequential execution ([070cbd4](https://github.com/tks18/pfetl-analytics-studio/commit/070cbd421ef9f842d1c88b2df8f90f3dc73aed3d))
* align phase dependency with sequential execution ([2f46653](https://github.com/tks18/pfetl-analytics-studio/commit/2f46653b30ee83ecf64bc01f3b1e2ff0094406e1))
* align README.md with Core docstring standard ([8dfdb36](https://github.com/tks18/pfetl-analytics-studio/commit/8dfdb3606361227538c8d87e7d9faae9888c7b0b))
* align visualization primitives with YAGNI and real consumers ([1984725](https://github.com/tks18/pfetl-analytics-studio/commit/198472539f496fc29768c36b92c0b68f4052f026))
* clarify sequential execution and visual grammar QA rules ([d31829a](https://github.com/tks18/pfetl-analytics-studio/commit/d31829adcb9f2c73a3947af31050fcc3295e2f33))
* deepen 10-analytics-domain-package-migration.md implementation detail ([0d068bb](https://github.com/tks18/pfetl-analytics-studio/commit/0d068bb2d391fd9ad314682d724937ede525c8ef))
* deepen 11-presentation-architecture.md implementation detail ([f48461e](https://github.com/tks18/pfetl-analytics-studio/commit/f48461e0a0f5b17e3bf65d6bb8cc76c38caa0dc8))
* deepen 12-visualization-contract-architecture.md implementation detail ([2920322](https://github.com/tks18/pfetl-analytics-studio/commit/2920322379ac0e671b225edad2d4ee9338a3ee93))
* deepen 13-plotly-adapter-typed-figure-model.md implementation detail ([c1c44aa](https://github.com/tks18/pfetl-analytics-studio/commit/c1c44aa25ef6f60ff14e425194223ca052bc5a56))
* deepen 14-visualization-primitive-library.md implementation detail ([1c123cc](https://github.com/tks18/pfetl-analytics-studio/commit/1c123ccdf912199d94e2b63258f31ee2c2858c0a))
* deepen 15-analytical-component-system.md implementation detail ([25fc9a0](https://github.com/tks18/pfetl-analytics-studio/commit/25fc9a05428b4fd61705e325184b81479ebf7f58))
* deepen 16-design-system-responsive-layout.md implementation detail ([89765b4](https://github.com/tks18/pfetl-analytics-studio/commit/89765b47578cda3fe03d4edbe8403dec8ca98523))
* deepen 30-wealth-allocation-liquidity-intelligence.md implementation detail ([1c87c67](https://github.com/tks18/pfetl-analytics-studio/commit/1c87c67097c75aa1a8892f4fd3b3389a446f73eb))
* deepen 31-wealth-risk-growth-intelligence.md implementation detail ([c4064da](https://github.com/tks18/pfetl-analytics-studio/commit/c4064da11e73c6a7d1c4d27f68487ed9703e3a0c))
* deepen 32-investments-structural-migration.md implementation detail ([d4cd26a](https://github.com/tks18/pfetl-analytics-studio/commit/d4cd26ab767443aa38183dc49503b9d637c630f6))
* deepen 35-investment-risk-intelligence.md implementation detail ([413f019](https://github.com/tks18/pfetl-analytics-studio/commit/413f019a216fa4a160c8c34485364877fd0f50f4))
* eliminate residual programme-spec ambiguity wording ([0a10e3b](https://github.com/tks18/pfetl-analytics-studio/commit/0a10e3bef90e21d5ec0af2725fb78caee54f6c7a))
* eliminate residual programme-spec ambiguity wording ([d0c53e1](https://github.com/tks18/pfetl-analytics-studio/commit/d0c53e1690d247f9b4c6d8dbba79e729a6bc7285))
* eliminate residual programme-spec ambiguity wording ([1adfd33](https://github.com/tks18/pfetl-analytics-studio/commit/1adfd33ddb25264672c296234708f12fd86b0cc6))
* expand Studio 2.0 phase 01 implementation spec ([21212ed](https://github.com/tks18/pfetl-analytics-studio/commit/21212edb1431292c9db7fb1dccf6eedd891b3ecd))
* expand Studio 2.0 phase 02 implementation spec ([c353da2](https://github.com/tks18/pfetl-analytics-studio/commit/c353da29b71875832b698a9747d9e5b2d3a26217))
* expand Studio 2.0 phase 03 implementation spec ([918fe39](https://github.com/tks18/pfetl-analytics-studio/commit/918fe398451197e1e5c9bb9771200b0dc0a8fb28))
* expand Studio 2.0 phase 04 implementation spec ([6817fa8](https://github.com/tks18/pfetl-analytics-studio/commit/6817fa865f957caa0e6a22db491e8787c0ca70f1))
* expand Studio 2.0 phase 05 implementation spec ([7e858a8](https://github.com/tks18/pfetl-analytics-studio/commit/7e858a843b3c794cc0ca7481564154ff8a4f6601))
* expand Studio 2.0 phase 06 implementation spec ([b53d646](https://github.com/tks18/pfetl-analytics-studio/commit/b53d6466678363e44b06f6dabd1f83917556a323))
* expand Studio 2.0 phase 07 implementation spec ([3e2272a](https://github.com/tks18/pfetl-analytics-studio/commit/3e2272ad652a69b9f68e7b5fb31cebf7145d97d0))
* expand Studio 2.0 phase 08 implementation spec ([ff1a079](https://github.com/tks18/pfetl-analytics-studio/commit/ff1a079da459bc18248855ec579fd81af367c9cb))
* finalize Core-aligned documentation convention ([f0cfcbf](https://github.com/tks18/pfetl-analytics-studio/commit/f0cfcbf3efb96b9caf5f43508f61884c6a708836))
* finalize Core-aligned documentation convention ([f990101](https://github.com/tks18/pfetl-analytics-studio/commit/f990101a0284a274e6ca8e539f3e930a5391fd07))
* finalize Core-aligned documentation convention ([df31dbc](https://github.com/tks18/pfetl-analytics-studio/commit/df31dbc3ad2bb2d211506512a8a94ce3650af0be))
* make responsive interaction and performance contracts explicit ([2b29c45](https://github.com/tks18/pfetl-analytics-studio/commit/2b29c45664983d9f650964bc1985f56ebfeff14e))
* make responsive interaction and performance contracts explicit ([ea5c0c5](https://github.com/tks18/pfetl-analytics-studio/commit/ea5c0c519453478739bc87c74b53c432a12d53bd))
* make responsive interaction and performance contracts explicit ([1dc06fa](https://github.com/tks18/pfetl-analytics-studio/commit/1dc06fa9028abac3c1253fa03ed3c724331b9b51))
* make responsive interaction and performance contracts explicit ([c79f397](https://github.com/tks18/pfetl-analytics-studio/commit/c79f397589b70c4e2ada5b7046f1c9d4d97f2abb))
* make responsive interaction and performance contracts explicit ([b1afc6a](https://github.com/tks18/pfetl-analytics-studio/commit/b1afc6a30810aeeccdf0d6bd9eb0b50fbe03ab93))
* make responsive interaction and performance contracts explicit ([399af46](https://github.com/tks18/pfetl-analytics-studio/commit/399af46a36535557524a1bd987326c968a3f5787))
* normalize phase section numbering after QA reorder ([f0f2fc1](https://github.com/tks18/pfetl-analytics-studio/commit/f0f2fc1f4a3b12a814d47fa48e1bf44b83a2651a))
* normalize phase section numbering after QA reorder ([b831aa8](https://github.com/tks18/pfetl-analytics-studio/commit/b831aa8b6ea15c447376c6289c73a66dce13811f))
* normalize phase section numbering after QA reorder ([8523a49](https://github.com/tks18/pfetl-analytics-studio/commit/8523a4924306d51db586ca4e60f13fd3b3e98292))
* normalize phase section numbering after QA reorder ([90eeefa](https://github.com/tks18/pfetl-analytics-studio/commit/90eeefa38c4169e5e5a9b87e54907c9136fce2f3))
* register final Studio 2.0 programme QA ([6c1169f](https://github.com/tks18/pfetl-analytics-studio/commit/6c1169f46009dae28bdfcd49cdd77fb28ef992e5))
* register programme QA checkpoints ([824dc40](https://github.com/tks18/pfetl-analytics-studio/commit/824dc408a95cae10a87b828e9d8ff4e2414de649))
* restore coherent phase specification flow ([260ab8d](https://github.com/tks18/pfetl-analytics-studio/commit/260ab8df568dbadd8bda41f6723ed71a4f9d9ad5))
* restore coherent phase specification flow ([d993212](https://github.com/tks18/pfetl-analytics-studio/commit/d993212dd1bd5cd05870ddd198221711869446ae))
* restore coherent phase specification flow ([8a8fbf9](https://github.com/tks18/pfetl-analytics-studio/commit/8a8fbf9199fb54b3bdb0916427984130dddc2951))
* restore coherent phase specification flow ([50d5480](https://github.com/tks18/pfetl-analytics-studio/commit/50d5480773985a0c9effe54ca5b0f5a7feb1ea1e))
* strengthen Studio 2.0 programme operating model ([83fa75c](https://github.com/tks18/pfetl-analytics-studio/commit/83fa75cd93f58a7dbe8deeb8f0cec163d9fff9e5))
* **studio-2.0:** establish phase 01 engineering constitution ([9a9f86e](https://github.com/tks18/pfetl-analytics-studio/commit/9a9f86eef0fb000956c08e9205aefc40a76e8616))
* **studio-2.0:** link engineering constitution in programme readme ([8a9809b](https://github.com/tks18/pfetl-analytics-studio/commit/8a9809b03ccb6b575c972f0d1e13ac351e3f11f5))
* **studio-2.0:** link locked package architecture in readme ([d9728d1](https://github.com/tks18/pfetl-analytics-studio/commit/d9728d153e982d57b06ff956c023fa188348502b))
* **studio-2.0:** lock phase 02 target package architecture ([6ae2984](https://github.com/tks18/pfetl-analytics-studio/commit/6ae29849f18de2ca911346462804a6df8e2e6e98))
* tighten Batch 3 implementation language ([17c9d58](https://github.com/tks18/pfetl-analytics-studio/commit/17c9d58587a6842212085d8066d64db370125e8b))
* tighten Batch 3 implementation language ([940529c](https://github.com/tks18/pfetl-analytics-studio/commit/940529cd917504fed592fe7fe8fe8be5063edf61))
* tighten Batch 3 implementation language ([72ed5f4](https://github.com/tks18/pfetl-analytics-studio/commit/72ed5f4d891f521645ee22f6ed2254deb2184360))
* tighten Batch 5 interaction and null contracts ([fb93b34](https://github.com/tks18/pfetl-analytics-studio/commit/fb93b34feba50ab9dea66299ddcde745b2dab7cf))
* tighten Batch 5 interaction and null contracts ([9fc79b5](https://github.com/tks18/pfetl-analytics-studio/commit/9fc79b5422b30504a212568b4ce6fc9a02cd5eff))
* tighten Batch 5 interaction and null contracts ([040cb3f](https://github.com/tks18/pfetl-analytics-studio/commit/040cb3fef0c9db7d81c87a895481569e6748c6bc))
* tighten FIRE diagnostic specification wording ([b26c758](https://github.com/tks18/pfetl-analytics-studio/commit/b26c758b7dd33bdf0307562711a6c04f0838c592))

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


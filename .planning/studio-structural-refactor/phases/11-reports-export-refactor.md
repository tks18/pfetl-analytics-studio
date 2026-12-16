# Phase 11 — Reports & Export Structural Refactor

**Programme baseline:** v1.5.2  
**Allowed intentional product change:** **NONE**  
**Depends on:** Phase 10

## 1. Objective

Reorganize report execution and exporters so format-specific responsibilities are explicit while preserving all report templates, block semantics, provenance behaviour, and output formats.

Reports are already relatively modular. This phase should therefore be conservative.

## 2. Current report topology

Current modules include:

- `reports/models.py`
- `reports/registry.py`
- `reports/registry_core.py`
- `reports/service.py`
- `reports/editor.py`
- `reports/comparison.py`
- `reports/exporters.py`
- `reports/pptx_exporter.py`
- `reports/templates/*`

Presentation currently lives primarily in `pages/reports.py`, already handled in Phase 09.

## 3. `reports/exporters.py` archaeology

Current ~1,212-line module includes:

- `ExportPrerequisiteError`
- `ExportResult`
- `ReportExporter`
- `sanitize_filename`
- `sanitize_excel_sheet_name`
- output-path preparation;
- chart image rendering;
- PDF font setup;
- PDF styles;
- PDF cell formatting;
- compact chart formatting;
- static-export capability checks;
- axis/category formatting;
- INR tick computation;
- export-trace preparation;
- PDF chart preparation;
- provenance rows;
- PDF table blocks;
- export-run recording.

This is the primary report decomposition target.

## 4. PPTX boundary

`pptx_exporter.py` is ~552 lines and already format-specific.

Functions include:

- slide footer/header;
- cell formatting;
- table styling;
- native chart inference;
- provenance slide;
- KPI slide;
- chart slide;
- table slides;
- broken-block slide;
- `build_pptx_deck`.

Relocate if desired, but do not redesign.

## 5. Report service archaeology

`service.py` ~632 lines owns:

- `ReportResolutionError`;
- `RequiredReportBlockError`;
- `ReportContextOverrides`;
- `ProvenanceChange`;
- `ReportService`;
- provenance comparison;
- filter merging;
- period resolution;
- provenance resolution.

This module may remain intact if cohesive.

## 6. Registry archaeology

`registry.py` ~246 lines includes:

- Overview report snapshot loader;
- Overview KPI block executor;
- Overview net-worth chart executor;
- Overview monthly table executor;
- `build_default_report_registry`.

Do not split small cohesive registry files just for architecture symmetry.

## 7. Candidate exporter target

```text
reports/
├── exporters/
│   ├── common.py
│   ├── pdf.py
│   ├── pptx.py
│   ├── spreadsheet.py
│   └── image.py
├── service.py
├── registry.py
├── models.py
└── templates/
```

This is illustrative.

CSV/XLSX may remain together if current implementation shares one responsibility cleanly.

## 8. Report invariants

Preserve:

- all built-in report IDs;
- report names/descriptions;
- report block order;
- required/optional block behaviour;
- period/filter overrides;
- historical run selection;
- provenance-change comparison;
- broken-block handling;
- custom report definitions;
- report execution history.

## 9. Export invariants

Preserve supported formats:

- PDF;
- PPTX;
- XLSX;
- CSV;
- PNG;
- SVG.

Preserve:

- filename rules;
- sheet-name sanitization;
- page/slide/table ordering;
- chart images;
- number/currency formatting;
- report provenance;
- export-run recording;
- prerequisite errors.

## 10. Byte equivalence policy

Exact byte equality is preferred where deterministic.

Where libraries emit nondeterministic metadata/timestamps/IDs:

### PDF
Compare:
- page count;
- text content;
- table values;
- chart images where extractable;
- section order.

### PPTX
Compare:
- slide count/order;
- titles;
- text;
- tables;
- chart/image presence;
- provenance slide content.

### XLSX
Compare:
- sheet names/order;
- cell values/formulas;
- number formats;
- key dimensions/structure.

### CSV
Exact byte/text equality should normally be possible.

### PNG/SVG
Use binary or normalized image/vector comparison as appropriate.

## 11. Visualization boundary

Reports must continue using the existing product chart builders/figures as currently intended.

Do not introduce a report-only chart specification or duplicate chart architecture.

That would recreate the same split-brain problem the previous programme risked.

## 12. Persistence boundary

Report definitions/runs may use the Phase 10 persistence owners, but output/history semantics must remain unchanged.

## 13. Migration sequence

1. Snapshot registry/template inventory.
2. Capture representative outputs for each format.
3. Extract common export utilities.
4. Separate PDF responsibilities.
5. Relocate PPTX exporter.
6. Separate spreadsheet/CSV/image responsibilities only where existing code warrants.
7. Keep `ReportExporter` façade if useful for caller compatibility.
8. Migrate service/pages callers.
9. Run export structural comparisons.
10. Remove transitional aliases where safe.

## 14. Tests

Required:

- default registry inventory;
- representative built-in report execution;
- custom report execution;
- provenance comparison;
- period/filter override merge;
- required block failure;
- broken block handling;
- export per format;
- report-run persistence;
- sanitization helpers.

## 15. Acceptance criteria

- [ ] Report registry/template semantics match baseline.
- [ ] Exporter responsibilities are clearer.
- [ ] All six formats remain supported.
- [ ] Representative exported artifacts are equivalent.
- [ ] Report provenance/history remains equivalent.
- [ ] No report redesign.
- [ ] No second visualization architecture.
- [ ] Full regression suite passes.
## 16. Completion evidence

Record:

- final report/export package tree;
- report registry/template inventory comparison;
- representative export comparison for PDF, PPTX, XLSX, CSV, PNG, and SVG;
- report-service/provenance parity result;
- report-history persistence parity result;
- compatibility façades retained/removed;
- focused and full test results;
- implementation commit SHA.


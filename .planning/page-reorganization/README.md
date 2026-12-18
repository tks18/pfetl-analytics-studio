# Page, Tab, KPI, Chart & Report Reorganization Kit

Edit any of the 9 files below to reorganize **KPI strips**, **KPI labels/subtitles**, **chart order**, **chart titles/subtitles/info**, **tab order/labels**, and **report templates**. When you are done, hand the modified `.md` files back and every page, analytics KPI, chart builder, and report template will be updated to match.

## How to edit each file

1. **Reorder rows** directly in any Markdown table (top-to-bottom = display order), or fill in the `New Order` column.
2. **Rename or relabel** by editing the `New Label` / `New Title` / `New Subtitle / Info` columns (leave blank to keep the current value).
3. **Move items between strips/tabs** by updating `Target Strip` / `Target Tab` or moving the row into another section.
4. **Keep `kpi_id` / `builder` / `report_id` untouched** — those are the stable code anchors used to apply your changes accurately.

## Page Documents

| # | Workspace | File | Source Owner(s) |
|---|---|---|---|
| 1 | Overview | [01-overview.md](01-overview.md) | `pages/overview.py`, `analytics/overview.py` |
| 2 | Household | [02-household.md](02-household.md) | `pages/household.py`, `pages/household_transactions.py`, `analytics/household.py` |
| 3 | Wealth | [03-wealth.md](03-wealth.md) | `pages/wealth.py`, `analytics/wealth_queries.py` |
| 4 | Investments | [04-investments.md](04-investments.md) | `pages/investments.py`, `pages/investments_evidence.py`, `analytics/investments_queries.py` |
| 5 | Tax | [05-tax.md](05-tax.md) | `pages/tax.py`, `analytics/tax_queries.py` |
| 6 | FIRE | [06-fire.md](06-fire.md) | `pages/fire.py`, `analytics/fire_queries.py` |
| 7 | Operations | [07-operations.md](07-operations.md) | `pages/operations.py`, `analytics/operations_queries.py` |
| 8 | Explorer | [08-explorer.md](08-explorer.md) | `pages/explorer.py`, `pages/explorer_views.py` |
| 9 | Reports & Templates | [09-reports.md](09-reports.md) | `pages/reports.py`, `reports/templates/*.py` |

# Reviewing a costing against its design

Used when someone pastes a costing, pricing sheet or commercial model and asks whether it matches the design/TOC.

## 1. Identify the right source document first

The costing is pasted as tab-separated text with no header row and no file attached. Before any arithmetic:

- Pull the costing's distinctive labels (service-line names, programme names, indicative hours, session counts).
- Grep those exact strings in the candidate design files in the working folder.
- A design with the same number of tracks/rows is NOT evidence. Client folders routinely hold two designs with three tracks each.
- If the labels are absent from the file, stop and ask for the path. Reviewing against the wrong design produces a confident, wrong report — the worst output in this class.

## 2. Recover the hidden formulas

Approach that works: hypothesise, then require an exact match on every row.

```python
# candidate identity, tested until every row reconciles
assert cost == hours * trainers * rate     # e.g. 37 * 2 * 9000 == 666000
assert total == trainer_cost + setup + platform_line
assert price == round(cost / (1 - margin), 2)   # 40% margin -> divide by 0.6
assert deal_total * 1.03 == deal_total_with_tax  # names the tax rate
```

Signals to read from:

| Observation | Reading |
|---|---|
| One column equals another two multiplied | derived column, probably not in the total |
| Money column = hours × trainers × rate | per-delivery-hour model, one cohort assumed |
| A figure repeated identically on every row | deal-level cell, do not sum the column |
| Residual column reproduces only against the deal figure | confirms that figure is deal-level |
| Price = cost ÷ 0.6 with "40%" in the margin column | margin on price, not markup |
| Tax = 3% of the total | placeholder; check the statutory rate |
| Columns that reconcile to nothing in the design | leftovers from an earlier model; say so, do not invent meaning |

State the reading in the report, in one line, plus which findings would change if the labels differ. That is cheaper than a wrong assertion and it is the honest coverage statement this user expects.

## 3. Build the design side from its own ledgers

Recompute each route's hours from its session rows before comparing:

- weekday blocks (hours stated per block), weekend blocks (usually 4h), reflections (1h)
- `n × 1h + n × 2h + n × 4h` should equal the stated route total and the stated session count
- session counts, elapsed weeks, and the cadence rule (how many blocks per fortnight) that produces those weeks

Elapsed weeks are a real check, not decoration: alternate-weekend delivery of 6 weekend blocks needs 12 weeks and 7 blocks needs 14. A flat "7 weeks" on every row cannot fit either.

## 4. Check list, in the order it pays

1. Hours per route/level vs the design's own ledger.
2. Rate per delivery hour per route, and trainers per route — is seniority reflected in the right direction?
3. Faculty and panel count against what the design promises the provider delivers (mentor panel, director panel, board simulation, SMEs).
4. Headcount and cohort count: present as columns? If not, the model prices a single cohort and every learner-scoped line needs a multiplier.
5. Content and asset build effort: curriculum authoring, worked datasets, assessment instruments, pre-learning pack. A small lump sum per route is usually a placeholder.
6. Environment, clearance, lab and setup dependencies the design marks as "to be confirmed" — they are unbilled effort with real hours.
7. Sum of line prices vs deal total vs tax line; margin at each.
8. Statutory tax rate for the service, not the one in the sheet.

## 5. Report shape

- Verdict sentence first: what is wrong and by how much.
- Then the evidence line: which design file, which figures it reconciles to.
- Numbered findings, each one sentence of fact plus the number that proves it. Group cosmetic items at the end.
- One explicit line for what could not be verified and what would settle it.
- One closing offer (rebuild with named input cells), never a menu.

## 6. If asked to rebuild

Drive everything from two input cells — headcount and cohort count per route — and let trainer cost, panel cost, content cost and tax follow. Cohort count is the client's open decision in nearly every one of these designs, so it belongs in the model as an input, not buried in a formula.

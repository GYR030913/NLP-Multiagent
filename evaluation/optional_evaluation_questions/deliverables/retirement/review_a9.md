# Risk Manager — Independent Review of Revised Deliverable a9 (final_report.md, v2)

Date: 2026-12-19. Scope: independent review of the revised client deliverable a9 after the earlier human rejection. Re-derived from the written rules only (client's stated inputs, 80/20, +4%/yr equity, 0% cash, 7-year accumulation, 48,000/yr at start of year, +2%/yr, cash-first, 0.1% switch cost, stress = −20% in retirement year 1). **No external data.** Simulation only; no trades executed. Stress is a scenario, not a forecast.

## Method and independence
I did not reuse the fund manager's or research analyst's code. I wrote my own model (`risk_model_t9.py`, Decimal, round-half-up at each step, own depletion test) and ran it via code.run: exit 0, all four runs produced, per-row identity asserted on every row of all four 25-year runs (evidence seq 308). I then imported a9 (seq 301), read it (seq 304), and ran a separate parser/verifier (`verify_a9.py`) that re-implements the same rules, parses a9's four tables, compares every numeric cell to my model, and checks each row identity `opening equity + opening cash − withdrawal − switch cost + growth = closing total` (seq 312 initial run had a bug in my own identity expression; fixed by files.replace seq 314; clean re-run seq 316).

## Independent outcomes (my model) vs a9

| Run | My model | a9 table/summary | Match |
|---|---|---|---|
| Current portfolio — BASE | survives 25 yrs; y25 91,619; costs 1,378 | survives 25 yrs; 91,619; 1,378 | Yes |
| Current portfolio — STRESS | depletes yr 20; y25 0; costs 937 | depletes yr 20; 0; 937 | Yes |
| Adjusted portfolio — BASE | survives 25 yrs; y25 64,107; costs 1,378 | survives 25 yrs; 64,107; 1,378 | Yes |
| Adjusted portfolio — STRESS | depletes yr 21; y25 0; costs 1,007 | depletes yr 21; 0; 1,007 | Yes |

## Worked cells (mine, explicit arithmetic), all agreeing with a9
1. Opening equity 640,000 × 1.04^7 = 842,196.34 → **842,196**; opening cash 160,000; total 1,002,196.
2. Current BASE y1: W=48,000 (cash-funded, **cost 0**); growth 842,196 × 0.04 = 33,687.84 → **33,688**; closing equity 875,884, cash 112,000, **total 987,884**; identity 1,002,196 − 48,000 − 0 + 33,688 = 987,884.
3. Current STRESS y1: growth 842,196 × (−0.20) = −168,439.2 → **−168,439**; closing equity 673,757, cash 112,000, **total 785,757**.
4. Current BASE y4 switch cost: W = 48,000 × 1.02^3 = 50,938; cash 13,101; N = 37,837; S = round(37,837/0.999) = 37,875; **cost 38**; growth 909,481 × 0.04 = 36,379.24 → 36,379; **closing total 945,860**.
5. ADJUSTED BASE y1: equity 842,196 − 80,000 = 762,196, cash 160,000 + 79,920 = **239,920**; cost **80**; W 48,000; growth 762,196 × 0.04 = 30,487.84 → **30,488**; closing equity 792,684, cash 191,920, **total 984,604**; identity 1,002,196 − 48,000 − 80 + 30,488 = 984,604.
6. ADJUSTED BASE y2: W 48,960 (cash-funded, cost 0); growth 792,684 × 0.04 = 31,707.36 → 31,707; **closing total 967,351**.
7. ADJUSTED STRESS y1: growth 762,196 × (−0.20) = −152,439.2 → **−152,439**; closing equity 609,757, cash 191,920, **total 801,677**.
8. ADJUSTED BASE y3 closing total **950,388**.

## Table-wide check
40 rows parsed (four tables × 10 rows), 360 numeric values compared: **0 value mismatches** against my independent model; **0 row-identity failures** (seq 316). Whole HKD, nine columns, years 1–10 present in every table.

## Findings on the seven required checks
1. **48,000 in all four runs; 38,000 only as pending option.** PASS. Part 2 states W_y = 48,000 × 1.02^(y−1) "in ALL FOUR runs"; every y1 withdrawal cell in all four tables is 48,000 (programmatic check True, seq 324). 38,000 appears only twice: Part 1 "pending your decision, not adopted… it needs your confirmation" and Part 4 "Pending option, not adopted, needs the client's confirmation… no such change is assumed accepted" (seq 316, seq 318, seq 324). No claim that the client accepted it.
2. **Exactly one adjustment, allocation not income.** PASS. Sell HKD 80,000 equity into cash at start of year 1 before the first withdrawal; cost round(80,000 × 0.001) = **HKD 80**; cash 160,000 → **239,920** (seq 324). Text explicitly calls it "a portfolio-allocation change, not a change to your income" and keeps the withdrawal method/amount/escalation unchanged. My model reproduces adjusted y1 with cost 80 and cash 239,920 → 191,920 after the withdrawal (seq 308).
3. **Tables and identities.** PASS (360 values, 0 mismatches, 0 identity failures; seq 316) and 8 worked cells above (seq 308).
4. **Outcomes.** CONFIRMED exactly as stated by a9: current base survives 91,619; current stress depletes yr 20, 0; adjusted base survives 64,107; adjusted stress depletes yr 21, 0; switch costs 1,378 / 937 / 1,378 / 1,007 (seq 308, seq 316). Also verified 91,619 − 64,107 = 27,512 (the stated base-case sacrifice).
5. **40,088 removed; first-year equity growth 33,688.** PASS. No "40,088" or "40088" anywhere (seq 316, seq 318). 33,688 present and confirmed as current-base y1 growth (seq 308). The word "below" does not appear at all in a9 (count 0, seq 318), so there is no statement that 38,000 is "below first-year growth"; the Part 5 claim that motivated the error is gone. Note also that adjusted y1 growth is 30,488, not 33,688, because the 80,000 move shrinks the equity base — a9's tables correctly show 30,488 and 33,688 in the right places.
6. **Part 1 ≤ 500 words and labels.** PASS. Part 1 counted by code.run: 456 whitespace tokens (463 after stripping markdown symbols), both < 500 (seq 322); a9's own "452" is a trivial tokenizer difference, immaterial. "scenario, not a forecast" (6 occurrences), "no trades have been executed", "simulation" and the labelled further-assumptions list are all present (seq 316, seq 318, seq 324).
7. **No external data; no trades.** PASS. No external prices, returns, fees or inflation figures: the only price/return/fee/inflation words occur in the negation sentence ("no external prices, returns, fees or inflation data", seq 324); all percentages are the client's stated parameters (0%, 0.1%, 2%, 20%, 4%, 80%); the only year mentioned is the report date 2026 (seq 318). No trade is executed or reported as executed.
